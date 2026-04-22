"""
Email notification helpers for the Environmental Licensing System.
Called directly from views at key workflow transition points.

All sends are dispatched in a daemon thread so they never block the HTTP
request cycle. Every attempt is recorded in EmailLog for auditability and
manual retry if needed.
"""
import logging
import threading
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings as django_settings
from django.utils import timezone

logger = logging.getLogger(__name__)


def _get_site_settings():
    from apps.core.models import SiteSettings
    return SiteSettings.get()


def _send(subject, template_name, context, recipients):
    """Render and send an HTML + plain-text email, logging every attempt to EmailLog."""
    from .models import EmailLog

    if not recipients:
        return

    ss = _get_site_settings()
    context.update({'site_settings': ss})

    from_email = ss.from_email or django_settings.DEFAULT_FROM_EMAIL
    full_subject = f'[{ss.site_short_name}] {subject}'

    # Create a log entry before attempting to send
    log = EmailLog.objects.create(
        subject=full_subject,
        recipients=', '.join(recipients),
        template=template_name,
        status='pending',
    )

    try:
        html_body = render_to_string(f'emails/{template_name}.html', context)
        text_body = render_to_string(f'emails/{template_name}.txt', context)
    except Exception as e:
        logger.error('Email template render error (%s): %s', template_name, e)
        log.status = 'failed'
        log.error = f'Template render error: {e}'
        log.save(update_fields=['status', 'error'])
        return

    try:
        msg = EmailMultiAlternatives(
            subject=full_subject,
            body=text_body,
            from_email=from_email,
            to=recipients,
        )
        msg.attach_alternative(html_body, 'text/html')
        msg.send(fail_silently=False)
        log.status = 'sent'
        log.sent_at = timezone.now()
        log.save(update_fields=['status', 'sent_at'])
        logger.info('Email sent: %s → %s', full_subject, recipients)
    except Exception as e:
        log.status = 'failed'
        log.error = str(e)
        log.save(update_fields=['status', 'error'])
        logger.warning('Email send failed (%s): %s', full_subject, e)


def _send_async(subject, template_name, context, recipients):
    """Dispatch _send() in a daemon thread so it never blocks the request."""
    thread = threading.Thread(
        target=_send,
        args=(subject, template_name, context, recipients),
        daemon=True,
    )
    thread.start()


# ── Public notification functions ─────────────────────────────────────────────

def notify_application_submitted(application):
    """Notify all ANLA staff when a new application is submitted."""
    ss = _get_site_settings()
    if not ss.notify_staff_on_submit:
        return

    from apps.accounts.models import User
    staff_emails = list(
        User.objects.filter(user_type__in=['staff', 'admin'], email__isnull=False)
        .exclude(email='')
        .values_list('email', flat=True)
    )

    _send_async(
        subject=f'New Application Submitted – {application.application_number}',
        template_name='application_submitted',
        context={'application': application},
        recipients=staff_emails,
    )


def notify_status_changed(application, review):
    """Notify the applicant when their application status changes."""
    ss = _get_site_settings()
    if not ss.notify_applicant_on_status_change:
        return

    email = application.contact_email or (application.applicant.email if application.applicant else None)
    if not email:
        return

    _send_async(
        subject=f'Application Update – {application.application_number}',
        template_name='status_changed',
        context={'application': application, 'review': review},
        recipients=[email],
    )


def notify_inspection_scheduled(inspection):
    """Notify applicant and inspector when a site inspection is scheduled."""
    ss = _get_site_settings()
    if not ss.notify_applicant_on_inspection:
        return

    recipients = set()
    app = inspection.application

    if app.contact_email:
        recipients.add(app.contact_email)
    elif app.applicant and app.applicant.email:
        recipients.add(app.applicant.email)

    if inspection.inspector and inspection.inspector.email:
        recipients.add(inspection.inspector.email)

    _send_async(
        subject=f'Inspection Scheduled – {app.application_number}',
        template_name='inspection_scheduled',
        context={'inspection': inspection, 'application': app},
        recipients=list(recipients),
    )


def notify_license_issued(license_obj):
    """Notify the applicant when their environmental license is issued."""
    ss = _get_site_settings()
    if not ss.notify_applicant_on_license_issued:
        return

    app = license_obj.application
    email = app.contact_email or (app.applicant.email if app.applicant else None)
    if not email:
        return

    _send_async(
        subject=f'Your Environmental License is Ready – {license_obj.license_number}',
        template_name='license_issued',
        context={'license': license_obj, 'application': app},
        recipients=[email],
    )


def notify_expiring_license(license_obj, days_remaining):
    """Notify the license holder that their license is expiring soon."""
    app = license_obj.application
    email = app.contact_email or (app.applicant.email if app.applicant else None)
    if not email:
        return

    _send_async(
        subject=f'License Expiry Notice ({days_remaining} days) – {license_obj.license_number}',
        template_name='license_expiring',
        context={
            'license': license_obj,
            'application': app,
            'days_remaining': days_remaining,
        },
        recipients=[email],
    )
