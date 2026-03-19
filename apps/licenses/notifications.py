"""
Email notification helpers for the Environmental Licensing System.
Called directly from views at key workflow transition points.
"""
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings as django_settings
import logging

logger = logging.getLogger(__name__)


def _get_site_settings():
    from apps.core.models import SiteSettings
    return SiteSettings.get()


def _send(subject, template_name, context, recipients):
    """Render and send an HTML + plain-text email."""
    if not recipients:
        return

    ss = _get_site_settings()
    context.update({'site_settings': ss})

    from_email = ss.from_email or django_settings.DEFAULT_FROM_EMAIL
    full_subject = f'[{ss.site_short_name}] {subject}'

    try:
        html_body = render_to_string(f'emails/{template_name}.html', context)
        text_body = render_to_string(f'emails/{template_name}.txt', context)
    except Exception as e:
        logger.error('Email template render error (%s): %s', template_name, e)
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
        logger.info('Email sent: %s → %s', full_subject, recipients)
    except Exception as e:
        logger.warning('Email send failed (%s): %s', full_subject, e)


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

    _send(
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

    _send(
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

    _send(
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

    _send(
        subject=f'Your Environmental License is Ready – {license_obj.license_number}',
        template_name='license_issued',
        context={'license': license_obj, 'application': app},
        recipients=[email],
    )
