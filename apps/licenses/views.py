from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.db.models import Q, Count, Case, When, IntegerField
from django.http import HttpResponse, JsonResponse
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from .models import (
    LicenseApplication, ApplicationDocument, ApplicationReview,
    Inspection, IssuedLicense, LicenseType, LicenseCategory,
    ApplicantResponse, ApplicationAuditLog, LicenseNumberTemplate, Payment,
)
from .forms import (
    LicenseApplicationForm, ApplicationDocumentForm, ApplicationReviewForm,
    InspectionForm, InspectionReportForm, IssuedLicenseForm, ApplicationSearchForm,
    ApplicantResponseForm, RevokeLicenseForm, RenewLicenseForm,
    LicenseNumberTemplateForm, PaymentForm,
)
from .notifications import (
    notify_application_submitted, notify_status_changed,
    notify_inspection_scheduled, notify_license_issued,
)
from .pdf import generate_license_pdf, generate_application_pdf
from .workflow import can_transition, get_blocked_message


def is_staff_member(user):
    """Return True if the user can access internal staff areas and take workflow actions.

    Includes director (approver) and admin (view-only on workflow, full settings access).
    NOTE: Named is_staff_member (not is_staff) to avoid shadowing Django's is_staff boolean.
    """
    return user.is_superuser or user.user_type in ['staff', 'inspector', 'director', 'admin']


def is_workflow_user(user):
    """Return True if the user can take operational workflow actions (screen, consult, inspect, etc.).

    Admin is intentionally excluded — admin manages the system, not the workflow.
    """
    return user.is_superuser or user.user_type in ['staff', 'inspector', 'director']


def can_approve(user):
    """Return True if the user holds approval authority (Director / Competent Authority).

    Only directors (and superusers) can formally approve, reject, or issue licenses
    per Decree-Law 5/2011 — the competent authority must be a designated officer,
    not a system administrator.
    """
    return user.is_superuser or user.user_type == 'director'


@login_required
def dashboard(request):
    user = request.user
    if is_staff_member(user):
        return redirect('licenses:staff_dashboard')

    # Applicant dashboard
    applications = LicenseApplication.objects.filter(applicant=user).select_related('license_type')
    issued = IssuedLicense.objects.filter(
        application__applicant=user, is_active=True
    ).select_related('application__license_type')

    stats = applications.aggregate(
        total=Count('id'),
        draft=Count(Case(When(status='draft', then=1), output_field=IntegerField())),
        submitted=Count(Case(When(status='submitted', then=1), output_field=IntegerField())),
        under_review=Count(Case(When(status='under_review', then=1), output_field=IntegerField())),
        approved=Count(Case(When(status__in=['approved', 'license_issued'], then=1), output_field=IntegerField())),
        rejected=Count(Case(When(status='rejected', then=1), output_field=IntegerField())),
    )
    stats['issued_licenses'] = issued.count()
    context = {
        'applications': applications[:10],
        'issued_licenses': issued[:5],
        'stats': stats,
    }
    return render(request, 'licenses/dashboard.html', context)


@login_required
def staff_dashboard(request):
    if not is_staff_member(request.user):
        return redirect('licenses:dashboard')

    search_form = ApplicationSearchForm(request.GET)
    from django.db.models import Sum, Q
    applications = LicenseApplication.objects.select_related(
        'applicant', 'license_type', 'municipality'
    ).annotate(
        total_paid=Sum('payments__amount'),
        verified_paid=Sum('payments__amount', filter=Q(payments__status='verified'))
    ).order_by('-created_at')

    if search_form.is_valid():
        q = search_form.cleaned_data.get('query')
        status = search_form.cleaned_data.get('status')
        municipality = search_form.cleaned_data.get('municipality')
        license_type = search_form.cleaned_data.get('license_type')

        if q:
            applications = applications.filter(
                Q(application_number__icontains=q) |
                Q(project_name__icontains=q) |
                Q(applicant__first_name__icontains=q) |
                Q(applicant__last_name__icontains=q) |
                Q(company_name__icontains=q)
            )
        if status:
            applications = applications.filter(status=status)
        if municipality:
            applications = applications.filter(municipality=municipality)
        if license_type:
            applications = applications.filter(license_type=license_type)

    # Stats for staff dashboard — single aggregation query
    today = timezone.now().date()
    stats = LicenseApplication.objects.aggregate(
        total=Count('id'),
        pending_review=Count(Case(When(status__in=['submitted', 'under_review'], then=1), output_field=IntegerField())),
        inspection_scheduled=Count(Case(When(status='inspection_scheduled', then=1), output_field=IntegerField())),
        approved_today=Count(Case(When(status='approved', updated_at__date=today, then=1), output_field=IntegerField())),
        issued=Count(Case(When(status='license_issued', then=1), output_field=IntegerField())),
        rejected=Count(Case(When(status='rejected', then=1), output_field=IntegerField())),
    )

    today_inspections = Inspection.objects.filter(
        scheduled_date=timezone.now().date(),
        status='scheduled'
    ).select_related('application', 'inspector')

    # Paginate results – 25 per page
    paginator = Paginator(applications, 25)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    # SLA Overdue tracking
    active_apps = LicenseApplication.objects.filter(
        status__in=['submitted', 'screening', 'under_review', 'inspection_scheduled'],
        submitted_at__isnull=False
    ).select_related('license_type')
    overdue_count = 0
    for app in active_apps:
        if app.sla_status == 'overdue':
            overdue_count += 1
    stats['overdue_sla'] = overdue_count

    context = {
        'applications': page_obj,
        'page_obj': page_obj,
        'is_paginated': paginator.num_pages > 1,
        'search_form': search_form,
        'stats': stats,
        'today_inspections': today_inspections,
    }
    return render(request, 'licenses/staff_dashboard.html', context)


@login_required
def apply(request):
    if request.method == 'POST':
        form = LicenseApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.applicant = request.user
            # Pre-fill contact from user profile
            if not application.contact_person:
                application.contact_person = request.user.get_full_name_or_username()
            if not application.contact_email:
                application.contact_email = request.user.email
            if not application.contact_phone:
                application.contact_phone = request.user.phone
            application.save()
            ApplicationAuditLog.log(
                application, 'created', request.user,
                details=_('Application created with license type: %(type)s') % {'type': application.license_type.name},
                new_status='draft',
            )
            messages.success(request, _(
                'Application %(num)s created. Please upload required documents and submit.'
            ) % {'num': application.application_number})
            return redirect('licenses:application_detail', pk=application.pk)
    else:
        initial = {
            'contact_person': request.user.get_full_name_or_username(),
            'contact_email': request.user.email,
            'contact_phone': request.user.phone,
        }
        
        # Pre-select License Type if provided via URL pattern from Triage List
        license_type_id = request.GET.get('license_type')
        if license_type_id:
            try:
                # Add to initial so the dropdown renders with the correct option pre-selected
                initial['license_type'] = int(license_type_id)
            except ValueError:
                pass
                
        form = LicenseApplicationForm(initial=initial)

    categories = LicenseCategory.objects.filter(is_active=True).prefetch_related('types')
    return render(request, 'licenses/application_form.html', {
        'form': form,
        'categories': categories,
    })


@login_required
def application_detail(request, pk):
    application = get_object_or_404(
        LicenseApplication.objects.select_related('applicant', 'license_type', 'license_type__category'),
        pk=pk,
    )

    # Access control
    if not is_staff_member(request.user) and application.applicant != request.user:
        messages.error(request, _('You do not have permission to view this application.'))
        return redirect('licenses:dashboard')

    reviews = application.reviews.select_related('reviewer').prefetch_related('responses__author').filter(is_visible_to_applicant=True)
    if is_staff_member(request.user):
        reviews = application.reviews.select_related('reviewer').prefetch_related('responses__author').all()

    inspections = application.inspections.select_related('inspector').all()
    issued_license = getattr(application, 'issued_license', None)

    # Document upload for applicant and staff when editable
    doc_form = None
    if application.can_be_edited():
        if request.method == 'POST' and 'upload_document' in request.POST:
            doc_form = ApplicationDocumentForm(request.POST, request.FILES)
            if doc_form.is_valid():
                doc = doc_form.save(commit=False)
                doc.application = application
                doc.uploaded_by = request.user
                doc.save()
                ApplicationAuditLog.log(
                    application, 'document_uploaded', request.user,
                    details=_('Document uploaded: %(title)s') % {'title': doc.title},
                )
                messages.success(request, _('Document uploaded successfully.'))
                return redirect('licenses:application_detail', pk=pk)
        else:
            doc_form = ApplicationDocumentForm()

    # Audit trail
    audit_logs = application.audit_logs.select_related('actor').all()

    # Response form for applicant and staff
    response_form = None
    if application.status == 'additional_info_required' or is_staff_member(request.user):
        response_form = ApplicantResponseForm()

    # Phase 1 & 2 context data
    from .models import ProjectScreening, PublicConsultation, EIATermsOfReference, Payment
    from django.db.models import Sum
    screening = ProjectScreening.objects.filter(application=application).first()
    consultations = PublicConsultation.objects.filter(application=application).order_by('-consultation_start_date')
    eia_tor = EIATermsOfReference.objects.filter(application=application).first()
    payments = Payment.objects.filter(application=application).order_by('-payment_date')
    from django.db.models import Case, When, DecimalField as _Dec
    _payment_totals = payments.aggregate(
        total=Sum('amount'),
        verified=Sum(Case(When(status='verified', then='amount'), output_field=_Dec())),
        active=Sum(Case(When(status='rejected', then=None), default='amount', output_field=_Dec())),
    )
    total_paid = _payment_totals['total'] or 0
    verified_paid = _payment_totals['verified'] or 0
    active_paid = _payment_totals['active'] or 0

    context = {
        'application': application,
        'reviews': reviews,
        'global_latest_review': reviews.first(),
        'inspections': inspections,
        'issued_license': issued_license,
        'doc_form': doc_form,
        'is_staff': is_workflow_user(request.user),
        'can_approve': can_approve(request.user),
        'audit_logs': audit_logs,
        'response_form': response_form,
        # Phase 1 & 2
        'screening': screening,
        'consultations': consultations,
        'eia_tor': eia_tor,
        'payments': payments,
        'total_paid': total_paid,
        'verified_paid': verified_paid,
        'active_paid': active_paid,
    }
    return render(request, 'licenses/application_detail.html', context)


@login_required
def application_edit(request, pk):
    application = get_object_or_404(LicenseApplication, pk=pk)

    if application.applicant != request.user and not is_staff_member(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    if not application.can_be_edited():
        messages.warning(request, _('This application cannot be edited in its current status.'))
        return redirect('licenses:application_detail', pk=pk)

    if request.method == 'POST':
        form = LicenseApplicationForm(request.POST, instance=application)
        if form.is_valid():
            # Track which fields changed for audit
            changed = form.changed_data
            form.save()
            if changed:
                ApplicationAuditLog.log(
                    application, 'edited', request.user,
                    details=_('Fields updated: %(fields)s') % {'fields': ', '.join(changed)},
                )
            messages.success(request, _('Application updated successfully.'))
            return redirect('licenses:application_detail', pk=pk)
    else:
        form = LicenseApplicationForm(instance=application)

    return render(request, 'licenses/application_form.html', {
        'form': form,
        'application': application,
        'editing': True,
    })


@login_required
def submit_application(request, pk):
    application = get_object_or_404(LicenseApplication, pk=pk)

    if application.applicant != request.user and not is_staff_member(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    if application.status != 'draft':
        messages.warning(request, _('Application has already been submitted.'))
        return redirect('licenses:application_detail', pk=pk)

    if not application.documents.exists():
        messages.error(request, _('Please upload at least one document before submitting.'))
        return redirect('licenses:application_detail', pk=pk)

    old_status = application.status
    application.status = 'submitted'
    application.submitted_at = timezone.now()
    application.save()
    ApplicationAuditLog.log(
        application, 'submitted', request.user,
        old_status=old_status, new_status='submitted',
    )
    notify_application_submitted(application)
    messages.success(request, _(
        'Application %(num)s submitted successfully. staff will review your application.'
    ) % {'num': application.application_number})
    return redirect('licenses:application_detail', pk=pk)


@login_required
def delete_document(request, pk, doc_pk):
    application = get_object_or_404(LicenseApplication, pk=pk)
    doc = get_object_or_404(ApplicationDocument, pk=doc_pk, application=application)

    if application.applicant != request.user and not is_staff_member(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:application_detail', pk=pk)

    if not application.can_be_edited() and not is_staff_member(request.user):
        messages.warning(request, _('Cannot delete documents from submitted applications.'))
        return redirect('licenses:application_detail', pk=pk)

    doc_title = doc.title
    doc.file.delete(save=False)
    doc.delete()
    ApplicationAuditLog.log(
        application, 'document_deleted', request.user,
        details=_('Document deleted: %(title)s') % {'title': doc_title},
    )
    messages.success(request, _('Document deleted.'))
    return redirect('licenses:application_detail', pk=pk)


# ===== STAFF VIEWS =====

@login_required
def staff_review(request, pk):
    if not is_workflow_user(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    application = get_object_or_404(LicenseApplication, pk=pk)

    # ── LEGAL GATE: Enforce Decree-Law 5/2011 Payment Verification ──────────────────
    is_payment_blocked = False
    if application.license_type.fee_amount > 0 and application.status not in ['draft', 'approved', 'license_issued', 'rejected']:
        from django.db.models import Sum
        verified_paid = application.payments.filter(status='verified').aggregate(total=Sum('amount'))['total'] or 0
        if verified_paid < application.license_type.fee_amount:
            is_payment_blocked = True
            if request.method == 'POST':
                messages.error(
                    request,
                    _('Regulatory Block: This application requires an administrative fee. Technical review cannot be accessed until the payment is verified.')
                )
                return redirect('licenses:application_detail', pk=pk)

    if request.method == 'POST':
        form = ApplicationReviewForm(request.POST, application=application, user=request.user)
        if form.is_valid():
            decision = form.cleaned_data['decision']

            # ── Authority gate: approve/reject/issue_license require Director role ──
            APPROVAL_DECISIONS = {'approve', 'reject', 'issue_license'}
            if decision in APPROVAL_DECISIONS and not can_approve(request.user):
                messages.error(
                    request,
                    _('Authority required: Only a Director / Competent Authority can formally approve, reject, or issue licenses (Decree-Law 5/2011).')
                )
                return redirect('licenses:application_detail', pk=pk)

            # ── Workflow guard: block illegal transitions ──────────────────────
            if not can_transition(application, decision):
                messages.error(
                    request,
                    _('Action not allowed: %(reason)s') % {
                        'reason': get_blocked_message(application)
                    },
                )
                return redirect('licenses:application_detail', pk=pk)

            review = form.save(commit=False)
            review.application = application
            review.reviewer = request.user
            review.save()

            # Update application status based on decision
            old_status = application.status
            new_status = ApplicationReview.STATUS_AFTER_DECISION.get(review.decision)
            if new_status:
                application.status = new_status
                if new_status == 'under_review':
                    application.assigned_reviewer = request.user
                application.save()
                notify_status_changed(application, review)

            ApplicationAuditLog.log(
                application, 'review_added', request.user,
                details=_('Review decision: %(decision)s') % {'decision': review.get_decision_display()},
                old_status=old_status,
                new_status=new_status or old_status,
            )

            messages.success(request, _('Review submitted and status updated.'))

            # UX Improvement: If staff chose "Begin Screening", take them directly to the Screening Form
            if decision == 'begin_screening':
                return redirect('licenses:project_screening', pk=pk)

            return redirect('licenses:application_detail', pk=pk)
    else:
        # Pre-select decision if provided in URL (e.g. ?decision=conclude_consultation)
        initial = {}
        pre_decision = request.GET.get('decision')
        if pre_decision:
            initial['decision'] = pre_decision

        form = ApplicationReviewForm(application=application, initial=initial, user=request.user)

    context = {
        'application': application,
        'form': form,
        'is_payment_blocked': is_payment_blocked,
        'can_approve': can_approve(request.user),
    }
    return render(request, 'licenses/staff_review.html', context)


@login_required
def schedule_inspection(request, pk):
    if not is_workflow_user(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    application = get_object_or_404(LicenseApplication, pk=pk)

    if request.method == 'POST':
        form = InspectionForm(request.POST)
        if form.is_valid():
            inspection = form.save(commit=False)
            inspection.application = application
            inspection.save()
            old_status = application.status
            application.status = 'inspection_scheduled'
            application.save()
            ApplicationAuditLog.log(
                application, 'inspection_scheduled', request.user,
                details=_('Inspection scheduled for %(date)s') % {'date': inspection.scheduled_date},
                old_status=old_status, new_status='inspection_scheduled',
            )
            notify_inspection_scheduled(inspection)
            messages.success(request, _('Inspection scheduled successfully.'))
            return redirect('licenses:application_detail', pk=pk)
    else:
        form = InspectionForm()

    return render(request, 'licenses/schedule_inspection.html', {
        'form': form,
        'application': application,
    })


@login_required
def reschedule_inspection(request, inspection_pk):
    if not is_workflow_user(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    inspection = get_object_or_404(Inspection.objects.select_related('application'), pk=inspection_pk)
    application = inspection.application

    if inspection.status != 'scheduled':
        messages.error(request, _('Only scheduled inspections can be rescheduled.'))
        return redirect('licenses:application_detail', pk=application.pk)

    if request.method == 'POST':
        form = InspectionForm(request.POST, instance=inspection)
        if form.is_valid():
            form.save()
            messages.success(request, _('Inspection rescheduled successfully.'))
            return redirect('licenses:application_detail', pk=application.pk)
    else:
        form = InspectionForm(instance=inspection)

    return render(request, 'licenses/schedule_inspection.html', {
        'form': form,
        'application': application,
        'is_reschedule': True,
    })


@login_required
def submit_inspection_report(request, inspection_pk):
    inspection = get_object_or_404(
        Inspection.objects.select_related('application', 'inspector'),
        pk=inspection_pk,
    )

    if not is_staff_member(request.user) and request.user != inspection.inspector:
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    if not inspection.can_submit_report:
        messages.error(request, _('Inspection report cannot be submitted before the scheduled date.'))
        return redirect('licenses:application_detail', pk=inspection.application.pk)

    if request.method == 'POST':
        form = InspectionReportForm(request.POST, instance=inspection)
        if form.is_valid():
            inspection = form.save(commit=False)
            inspection.status = 'completed'
            inspection.completed_at = timezone.now()
            inspection.save()

            application = inspection.application
            old_status = application.status
            application.status = 'inspection_completed'
            application.save()
            ApplicationAuditLog.log(
                application, 'inspection_completed', request.user,
                details=_('Inspection outcome: %(outcome)s') % {'outcome': inspection.get_outcome_display()},
                old_status=old_status, new_status='inspection_completed',
            )
            messages.success(request, _('Inspection report submitted.'))
            return redirect('licenses:application_detail', pk=application.pk)
    else:
        form = InspectionReportForm(instance=inspection)

    return render(request, 'licenses/inspection_report.html', {
        'form': form,
        'inspection': inspection,
    })


@login_required
def issue_license(request, pk):
    if not can_approve(request.user):
        messages.error(request, _('Authority required: Only a Director / Competent Authority can issue licenses (Decree-Law 5/2011).'))
        return redirect('licenses:dashboard')

    application = get_object_or_404(
        LicenseApplication.objects.select_related('license_type'),
        pk=pk,
    )

    if application.status not in ['approved']:
        messages.warning(request, _('Application must be approved before issuing a license.'))
        return redirect('licenses:application_detail', pk=pk)

    if hasattr(application, 'issued_license'):
        messages.warning(request, _('A license has already been issued for this application.'))
        return redirect('licenses:application_detail', pk=pk)

    # Enforce payment verification before issuance
    from django.db.models import Sum
    from .models import Payment
    verified_paid = Payment.objects.filter(
        application=application, status='verified'
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    fee_required = application.license_type.fee_amount
    if fee_required > 0 and verified_paid < fee_required:
        messages.error(
            request, 
            _('Legal Block: License cannot be issued. Verified payments (USD %(paid)s) do not cover the required fee (USD %(fee)s).') % {
                'paid': verified_paid,
                'fee': fee_required
            }
        )
        return redirect('licenses:application_detail', pk=pk)

    if request.method == 'POST':
        form = IssuedLicenseForm(request.POST)
        if form.is_valid():
            license_obj = form.save(commit=False)
            license_obj.application = application
            license_obj.issued_by = request.user
            license_obj.save()
            old_status = application.status
            application.status = 'license_issued'
            application.save()
            ApplicationAuditLog.log(
                application, 'license_issued', request.user,
                details=_('License %(num)s issued, valid until %(exp)s') % {
                    'num': license_obj.license_number,
                    'exp': license_obj.expiry_date,
                },
                old_status=old_status, new_status='license_issued',
            )
            notify_license_issued(license_obj)
            messages.success(request, _(
                'License %(num)s issued successfully.'
            ) % {'num': license_obj.license_number})
            return redirect('licenses:view_license', pk=license_obj.pk)
    else:
        from datetime import date
        validity = application.license_type.validity_years
        issued_date = date.today()
        try:
            expiry_date = issued_date.replace(year=issued_date.year + validity)
        except ValueError:
            # Handle Feb 29 edge case
            expiry_date = issued_date.replace(year=issued_date.year + validity, day=28)
        form = IssuedLicenseForm(initial={
            'issued_date': issued_date,
            'expiry_date': expiry_date,
        })

    return render(request, 'licenses/issue_license.html', {
        'form': form,
        'application': application,
    })


# ===== REVIEW THREAD RESPONSES =====

@login_required
@require_POST
def respond_to_review(request, pk, review_pk):
    """Applicant, staff, or inspector responds to a review thread."""
    application = get_object_or_404(LicenseApplication, pk=pk)

    # Allow applicant or staff
    if application.applicant != request.user and not is_staff_member(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    # Staff can see all reviews; applicant only visible ones
    if is_staff_member(request.user):
        review = get_object_or_404(ApplicationReview, pk=review_pk, application=application)
    else:
        review = get_object_or_404(
            ApplicationReview, pk=review_pk, application=application, is_visible_to_applicant=True,
        )

    if application.status != 'additional_info_required' and review.decision != 'comment':
        messages.warning(request, _('Review threads are closed because the application is no longer awaiting additional information.'))
        return redirect('licenses:application_detail', pk=pk)

    latest_review = application.reviews.first()
    if review != latest_review:
        messages.warning(request, _('You can only reply to the most recent review. Previous threads are closed.'))
        return redirect('licenses:application_detail', pk=pk)

    form = ApplicantResponseForm(request.POST)
    if form.is_valid():
        response = form.save(commit=False)
        response.review = review
        response.application = application
        response.author = request.user
        response.save()
        ApplicationAuditLog.log(
            application, 'response_added', request.user,
            details=_('%(user)s replied to review thread') % {
                'user': request.user.get_full_name_or_username(),
            },
        )
        messages.success(request, _('Your response has been submitted.'))
    else:
        messages.error(request, _('Please provide a valid response.'))

    return redirect('licenses:application_detail', pk=pk)


@login_required
@require_POST
def resubmit_application(request, pk):
    """Applicant resubmits application after addressing feedback."""
    application = get_object_or_404(LicenseApplication, pk=pk)

    if application.applicant != request.user:
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    if application.status != 'additional_info_required':
        messages.warning(request, _('This application is not awaiting additional information.'))
        return redirect('licenses:application_detail', pk=pk)

    old_status = application.status
    application.status = 'submitted'
    application.submitted_at = timezone.now()
    application.save()
    ApplicationAuditLog.log(
        application, 'resubmitted', request.user,
        details=_('Application resubmitted after addressing reviewer feedback.'),
        old_status=old_status, new_status='submitted',
    )
    notify_application_submitted(application)
    messages.success(request, _(
        'Application %(num)s has been resubmitted for review.'
    ) % {'num': application.application_number})
    return redirect('licenses:application_detail', pk=pk)


@login_required
def view_license(request, pk):
    license_obj = get_object_or_404(
        IssuedLicense.objects.select_related('application__applicant', 'application__license_type', 'issued_by'),
        pk=pk,
    )
    application = license_obj.application

    if not is_staff_member(request.user) and application.applicant != request.user:
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    return render(request, 'licenses/view_license.html', {
        'license': license_obj,
        'application': application,
    })


@login_required
def my_licenses(request):
    licenses = IssuedLicense.objects.filter(
        application__applicant=request.user
    ).select_related('application__license_type')
    return render(request, 'licenses/my_licenses.html', {'licenses': licenses})


@login_required
def application_list(request):
    if is_staff_member(request.user):
        return redirect('licenses:staff_dashboard')
    applications = LicenseApplication.objects.filter(
        applicant=request.user
    ).select_related('license_type', 'license_type__category')
    search_form = ApplicationSearchForm(request.GET)
    if search_form.is_valid():
        q = search_form.cleaned_data.get('query')
        status = search_form.cleaned_data.get('status')
        if q:
            applications = applications.filter(
                Q(application_number__icontains=q) | Q(project_name__icontains=q)
            )
        if status:
            applications = applications.filter(status=status)

    return render(request, 'licenses/application_list.html', {
        'applications': applications,
        'search_form': search_form,
    })


# ===== PDF EXPORT VIEWS =====

@login_required
def download_license_pdf(request, pk):
    """Download the license certificate as a PDF."""
    license_obj = get_object_or_404(
        IssuedLicense.objects.select_related('application__applicant', 'application__license_type', 'issued_by'),
        pk=pk,
    )
    application = license_obj.application

    if not is_staff_member(request.user) and application.applicant != request.user:
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    buffer = generate_license_pdf(license_obj)
    filename = f'license-{license_obj.license_number}.pdf'
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@login_required
def download_application_pdf(request, pk):
    """Download the application summary as a PDF."""
    application = get_object_or_404(
        LicenseApplication.objects.select_related('applicant', 'license_type').prefetch_related('documents'),
        pk=pk,
    )

    if not is_staff_member(request.user) and application.applicant != request.user:
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    buffer = generate_application_pdf(application)
    filename = f'application-{application.application_number}.pdf'
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


# ===== GIS MAP VIEWS =====

@login_required
def map_view(request):
    """GIS map view showing all application locations."""
    from apps.core.models import SiteSettings
    ss = SiteSettings.get()

    if is_staff_member(request.user):
        applications = LicenseApplication.objects.select_related(
            'license_type', 'license_type__category', 'applicant', 'municipality',
        ).exclude(latitude=None).exclude(longitude=None)
    else:
        applications = LicenseApplication.objects.filter(
            applicant=request.user
        ).select_related('license_type', 'municipality').exclude(latitude=None).exclude(longitude=None)

    import json
    features = []
    for app in applications:
        features.append({
            'lat': float(app.latitude),
            'lng': float(app.longitude),
            'number': app.application_number,
            'name': app.project_name,
            'status': app.status,
            'status_label': app.get_status_display(),
            'status_color': _status_to_color(app.status),
            'type': app.license_type.name,
            'district': app.municipality.name if app.municipality else '',
            'url': f'/licenses/applications/{app.pk}/',
        })

    context = {
        'applications_json': json.dumps(features),
        'total': len(features),
        'map_lat': float(ss.default_map_lat),
        'map_lng': float(ss.default_map_lng),
        'map_zoom': ss.default_map_zoom,
        'status_choices': LicenseApplication.STATUS_CHOICES,
    }
    return render(request, 'licenses/map.html', context)


def _status_to_color(status):
    colors = {
        'draft': '#6c757d',
        'submitted': '#0d6efd',
        'screening': '#17a2b8',
        'under_review': '#0dcaf0',
        'additional_info_required': '#ffc107',
        'public_consultation': '#fd7e14',
        'inspection_scheduled': '#0dcaf0',
        'inspection_completed': '#0dcaf0',
        'approved': '#198754',
        'rejected': '#dc3545',
        'license_issued': '#198754',
    }
    return colors.get(status, '#6c757d')


def applications_geojson(request):
    """Return applications with location as JSON for the map."""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'unauthorized'}, status=401)

    if is_staff_member(request.user):
        qs = LicenseApplication.objects.select_related('license_type', 'applicant', 'municipality')
    else:
        qs = LicenseApplication.objects.filter(applicant=request.user).select_related('license_type', 'municipality')

    qs = qs.exclude(latitude=None).exclude(longitude=None)

    features = [{
        'lat': float(app.latitude),
        'lng': float(app.longitude),
        'number': app.application_number,
        'name': app.project_name,
        'status': app.status,
        'status_label': app.get_status_display(),
        'color': _status_to_color(app.status),
        'type': app.license_type.name,
        'district': app.municipality.name if app.municipality else '',
        'pk': app.pk,
    } for app in qs]

    return JsonResponse({'features': features})


@login_required
def revoke_license(request, pk):
    if not can_approve(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    license = get_object_or_404(IssuedLicense, pk=pk)
    if not license.is_active:
        messages.warning(request, _('License is already revoked.'))
        return redirect('licenses:view_license', pk=pk)

    if request.method == 'POST':
        form = RevokeLicenseForm(request.POST, instance=license)
        if form.is_valid():
            license = form.save(commit=False)
            license.is_active = False
            license.revoked_at = timezone.now()
            license.save()
            ApplicationAuditLog.log(
                license.application, 'license_revoked', request.user,
                details=_('License revoked. Reason: %(reason)s') % {'reason': license.revocation_reason},
            )
            messages.success(request, _('License has been revoked.'))
            return redirect('licenses:view_license', pk=pk)
    else:
        form = RevokeLicenseForm(instance=license)

    return render(request, 'licenses/revoke_license.html', {
        'form': form,
        'license': license,
    })


@login_required
def renew_license(request, pk):
    if not can_approve(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    license = get_object_or_404(IssuedLicense, pk=pk)
    if not license.is_active:
        messages.warning(request, _('Cannot renew a revoked license.'))
        return redirect('licenses:view_license', pk=pk)

    if request.method == 'POST':
        form = RenewLicenseForm(request.POST, instance=license)
        if form.is_valid():
            notes = form.cleaned_data.get('renewal_notes', '')
            license = form.save()
            ApplicationAuditLog.log(
                license.application, 'license_renewed', request.user,
                details=_('License renewed until %(date)s. Notes: %(notes)s') % {
                    'date': license.expiry_date,
                    'notes': notes
                },
            )
            messages.success(request, _('License has been renewed.'))
            return redirect('licenses:view_license', pk=pk)
    else:
        import datetime
        from django.utils.timezone import timedelta
        default_expiry = license.expiry_date + timedelta(days=365)
        form = RenewLicenseForm(initial={'expiry_date': default_expiry}, instance=license)

    return render(request, 'licenses/renew_license.html', {
        'form': form,
        'license': license,
    })
@login_required
def my_documents(request):
    """View all documents submitted by the applicant."""
    if is_staff_member(request.user):
        documents = ApplicationDocument.objects.all().order_by('-uploaded_at')
    else:
        documents = ApplicationDocument.objects.filter(
            application__applicant=request.user
        ).order_by('-uploaded_at')

    return render(request, 'licenses/my_documents.html', {
        'documents': documents,
    })


# ===== LICENSE NUMBER FORMAT MANAGEMENT =====

@login_required
def license_number_formats(request):
    if not is_staff_member(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')
    templates = LicenseNumberTemplate.objects.select_related('license_type', 'license_type__category').all()
    license_types_without_template = LicenseType.objects.filter(is_active=True).exclude(pk__in=templates.values_list('license_type_id', flat=True))
    return render(request, 'licenses/license_number_formats.html', {'templates': templates, 'license_types_without_template': license_types_without_template})


@login_required
def save_license_number_format(request, pk=None):
    if not is_staff_member(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')
    instance = get_object_or_404(LicenseNumberTemplate, pk=pk) if pk else None
    if request.method == 'POST':
        form = LicenseNumberTemplateForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            action = _('updated') if instance else _('created')
            messages.success(request, _('Template %(action)s successfully.') % {'action': action})
            return redirect('licenses:license_number_formats')
    else:
        form = LicenseNumberTemplateForm(instance=instance)
    return render(request, 'licenses/license_number_format_form.html', {'form': form, 'instance': instance})


@login_required
def preview_license_number_format(request):
    if not is_staff_member(request.user):
        return JsonResponse({'error': 'forbidden'}, status=403)
    from apps.licenses.numbering import render_template
    class _FakeTemplate: pass
    fake = _FakeTemplate()
    fake.template = request.GET.get('template', '')
    fake.prefix = request.GET.get('prefix', 'ELS')
    fake.seq_padding = int(request.GET.get('seq_padding', 4))
    try:
        preview = render_template(fake, seq=1, type_code=request.GET.get('type_code','TYPE'), category_code=request.GET.get('category_code','CAT'), mun_code=request.GET.get('mun_code','DIL'))
        return JsonResponse({'preview': preview})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 1 — Screening, EIA ToR, Public Consultation
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def project_screening(request, pk):
    """Staff performs environmental category screening (A/B/C)."""
    if not is_workflow_user(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    application = get_object_or_404(LicenseApplication, pk=pk)

    # Check if screening already exists
    from .models import ProjectScreening
    existing = ProjectScreening.objects.filter(application=application).first()
    if existing:
        messages.info(request, _('Screening already completed for this application (Category %(cat)s).') % {'cat': existing.category})
        return redirect('licenses:application_detail', pk=pk)

    from .forms import ProjectScreeningForm
    if request.method == 'POST':
        form = ProjectScreeningForm(request.POST)
        if form.is_valid():
            screening = form.save(commit=False)
            screening.application = application
            screening.determined_by = request.user
            screening.save()

            # Transition to screening status if currently submitted
            if application.status == 'submitted':
                old_status = application.status
                application.status = 'screening'
                application.save(update_fields=['status'])
                ApplicationAuditLog.log(
                    application, 'status_change', request.user,
                    old_status=old_status, new_status='screening',
                    details=_('Environmental screening completed: Category %(cat)s. %(just)s') % {
                        'cat': screening.category,
                        'just': screening.justification[:200],
                    },
                )

            messages.success(request, _('Project categorized as Category %(cat)s.') % {'cat': screening.category})
            return redirect('licenses:application_detail', pk=pk)
    else:
        form = ProjectScreeningForm()

    return render(request, 'licenses/project_screening.html', {
        'form': form,
        'application': application,
    })


@login_required
def issue_eia_tor(request, pk):
    """Staff issues EIA Terms of Reference."""
    if not is_workflow_user(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    application = get_object_or_404(LicenseApplication, pk=pk)
    from .models import EIATermsOfReference
    if EIATermsOfReference.objects.filter(application=application).exists():
        messages.info(request, _('Terms of Reference already issued for this application.'))
        return redirect('licenses:application_detail', pk=pk)

    from .forms import EIATermsOfReferenceForm
    if request.method == 'POST':
        form = EIATermsOfReferenceForm(request.POST)
        if form.is_valid():
            tor = form.save(commit=False)
            tor.application = application
            tor.issued_by = request.user
            tor.save()
            ApplicationAuditLog.log(
                application, 'eia_tor_issued', request.user,
                details=_('EIA Terms of Reference issued. Deadline: %(deadline)s') % {
                    'deadline': tor.submission_deadline,
                },
            )
            messages.success(request, _('EIA Terms of Reference issued successfully.'))
            return redirect('licenses:application_detail', pk=pk)
    else:
        form = EIATermsOfReferenceForm()

    return render(request, 'licenses/issue_eia_tor.html', {
        'form': form,
        'application': application,
    })


@login_required
def create_consultation(request, pk):
    """Staff creates a public consultation for an application."""
    if not is_workflow_user(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    application = get_object_or_404(LicenseApplication, pk=pk)
    from .forms import PublicConsultationForm
    if request.method == 'POST':
        form = PublicConsultationForm(request.POST)
        if form.is_valid():
            consultation = form.save(commit=False)
            consultation.application = application
            consultation.created_by = request.user
            consultation.save()

            # Transition status if appropriate
            if application.status in ['screening', 'under_review']:
                old_status = application.status
                application.status = 'public_consultation'
                application.save(update_fields=['status'])
                ApplicationAuditLog.log(
                    application, 'status_change', request.user,
                    old_status=old_status, new_status='public_consultation',
                    details=_('Public consultation opened: %(title)s') % {'title': consultation.notice_title},
                )

            messages.success(request, _('Public consultation created.'))
            return redirect('licenses:application_detail', pk=pk)
    else:
        form = PublicConsultationForm(initial={
            'notice_title': _('Public Consultation: %(name)s') % {'name': application.project_name},
            'notice_description': application.project_description or '',
        })

    return render(request, 'licenses/create_consultation.html', {
        'form': form,
        'application': application,
    })


def public_consultation_list(request):
    """Public page listing all open consultations — no login required."""
    from .models import PublicConsultation
    consultations = PublicConsultation.objects.filter(
        status__in=['open', 'planned']
    ).select_related('application').order_by('-consultation_start_date')

    return render(request, 'licenses/public_consultation_list.html', {
        'consultations': consultations,
    })


def public_consultation_detail(request, pk):
    """Public page to view a consultation and submit comments — no login required."""
    from .models import PublicConsultation
    consultation = get_object_or_404(
        PublicConsultation.objects.select_related('application'),
        pk=pk,
    )

    from .forms import PublicCommentForm
    if request.method == 'POST' and consultation.is_open:
        form = PublicCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.consultation = consultation
            comment.save()
            messages.success(request, _('Your comment has been submitted. Thank you for your participation.'))
            return redirect('licenses:public_consultation_detail', pk=pk)
    else:
        form = PublicCommentForm()

    comments = consultation.comments.all().order_by('-submitted_at')

    return render(request, 'licenses/public_consultation_detail.html', {
        'consultation': consultation,
        'form': form,
        'comments': comments,
    })


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 2 — Payment Recording
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def record_payment(request, pk):
    """Staff records a payment against an application."""
    if not is_workflow_user(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    application = get_object_or_404(LicenseApplication, pk=pk)
    
    # Prevent payments on draft applications
    if application.status == 'draft':
        messages.error(request, _('Payments cannot be recorded for applications in Draft status.'))
        return redirect('licenses:application_detail', pk=pk)
    from .forms import PaymentForm
    if request.method == 'POST':
        form = PaymentForm(request.POST, application=application)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.application = application
            payment.save()
            ApplicationAuditLog.log(
                application, 'payment_recorded', request.user,
                details=_('Payment of USD %(amount)s recorded. Receipt: %(receipt)s') % {
                    'amount': payment.amount,
                    'receipt': payment.receipt_number,
                },
            )
            messages.success(request, _('Payment recorded. Receipt: %(receipt)s') % {'receipt': payment.receipt_number})
            return redirect('licenses:application_detail', pk=pk)
    else:
        # Pre-fill with current date for convenience
        form = PaymentForm(application=application, initial={'payment_date': timezone.now().date()})

    return render(request, 'licenses/record_payment.html', {
        'form': form,
        'application': application,
        'payments': application.payments.all(),
    })


@login_required
def verify_payment(request, pk):
    """Admin/Finance verifies a payment record."""
    # Only admins or special finance roles (simulated by admin for now) can verify
    if not request.user.is_superuser and request.user.user_type != 'admin':
        messages.error(request, _('Permission denied: Only administrative staff can verify payments.'))
        return redirect('licenses:dashboard')

    payment = get_object_or_404(Payment.objects.select_related('application'), pk=pk)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'verify':
            payment.status = 'verified'
            payment.verified_by = request.user
            payment.verified_at = timezone.now()
            payment.save()
            
            ApplicationAuditLog.log(
                payment.application, 'payment_verified', request.user,
                details=_('Payment receipt %(receipt)s verified.') % {'receipt': payment.receipt_number}
            )
            messages.success(request, _('Payment verified successfully.'))
        elif action == 'reject':
            payment.status = 'rejected'
            payment.save()
            ApplicationAuditLog.log(
                payment.application, 'payment_rejected', request.user,
                details=_('Payment receipt %(receipt)s rejected.') % {'receipt': payment.receipt_number}
            )
            messages.warning(request, _('Payment rejected.'))
            
    return redirect('licenses:application_detail', pk=payment.application.pk)


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 3 — Public License Verification
# ═══════════════════════════════════════════════════════════════════════════════

def verify_license(request):
    """Public page to verify a license's authenticity — no login required."""
    license_obj = None
    query = request.GET.get('q', '').strip()

    if query:
        license_obj = IssuedLicense.objects.filter(
            Q(license_number__iexact=query) | Q(verification_code__iexact=query)
        ).select_related('application', 'application__license_type', 'issued_by').first()

    return render(request, 'licenses/verify_license.html', {
        'query': query,
        'license': license_obj,
    })


@login_required
def analytics_dashboard(request):
    """Management reporting and analytics dashboard."""
    if not request.user.is_superuser and request.user.user_type != 'admin':
        messages.error(request, _('Permission denied: Only administrative staff can access analytics.'))
        return redirect('licenses:staff_dashboard')

    from django.db.models import Sum, Avg, Count, F
    from .models import Payment, LicenseApplication, StatusTransitionLog, Municipality

    # 1. Financial Overview
    financials = Payment.objects.filter(status='verified').aggregate(
        total_revenue=Sum('amount'),
        avg_payment=Avg('amount'),
        count=Count('id')
    )

    # 2. Status Distribution
    status_dist = list(LicenseApplication.objects.values('status').annotate(
        count=Count('id')
    ).order_by('-count'))

    # 3. Geographic Distribution
    geo_dist = list(Municipality.objects.annotate(
        app_count=Count('applications')
    ).filter(app_count__gt=0).values('name', 'app_count').order_by('-app_count'))

    # 4. Processing Performance (SLA)
    # Average duration per status (from transition logs)
    sla_stats = list(StatusTransitionLog.objects.filter(exited_at__isnull=False).values('status').annotate(
        avg_hours=Avg('duration_hours'),
        count=Count('id')
    ).order_by('-avg_hours'))

    # 5. Active SLA Tracking
    active_apps = LicenseApplication.objects.filter(
        status__in=['submitted', 'screening', 'under_review', 'inspection_scheduled'],
        submitted_at__isnull=False
    ).select_related('license_type', 'assigned_reviewer')
    
    overdue_apps = []
    approaching_apps = []
    for a in active_apps:
        sla = a.sla_status
        if sla == 'overdue':
            overdue_apps.append(a)
        elif sla == 'approaching':
            approaching_apps.append(a)

    return render(request, 'licenses/reports.html', {
        'financials': financials,
        'status_dist': status_dist,
        'geo_dist': geo_dist,
        'sla_stats': sla_stats,
        'overdue_apps': overdue_apps,
        'approaching_apps': approaching_apps,
    })
