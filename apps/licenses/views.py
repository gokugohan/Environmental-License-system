from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.db.models import Q, Count, Case, When, IntegerField
from django.http import HttpResponse, JsonResponse
from django.core.paginator import Paginator
from .models import (
    LicenseApplication, ApplicationDocument, ApplicationReview,
    Inspection, IssuedLicense, LicenseType, LicenseCategory,
)
from .forms import (
    LicenseApplicationForm, ApplicationDocumentForm, ApplicationReviewForm,
    InspectionForm, InspectionReportForm, IssuedLicenseForm, ApplicationSearchForm,
)
from .notifications import (
    notify_application_submitted, notify_status_changed,
    notify_inspection_scheduled, notify_license_issued,
)
from .pdf import generate_license_pdf, generate_application_pdf
from .workflow import can_transition, get_blocked_message


def is_staff_member(user):
    """Return True if the user has any staff-level role.

    NOTE: Named is_staff_member (not is_staff) to avoid shadowing Django's
    built-in AbstractUser.is_staff boolean field.
    """
    return user.user_type in ['staff', 'inspector', 'admin']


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
    applications = LicenseApplication.objects.select_related(
        'applicant', 'license_type', 'license_type__category'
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

    reviews = application.reviews.select_related('reviewer').filter(is_visible_to_applicant=True)
    if is_staff_member(request.user):
        reviews = application.reviews.select_related('reviewer').all()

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
                messages.success(request, _('Document uploaded successfully.'))
                return redirect('licenses:application_detail', pk=pk)
        else:
            doc_form = ApplicationDocumentForm()

    context = {
        'application': application,
        'reviews': reviews,
        'inspections': inspections,
        'issued_license': issued_license,
        'doc_form': doc_form,
        'is_staff': is_staff_member(request.user),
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
            form.save()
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

    application.status = 'submitted'
    application.submitted_at = timezone.now()
    application.save()
    notify_application_submitted(application)
    messages.success(request, _(
        'Application %(num)s submitted successfully. ANLA will review your application.'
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

    doc.file.delete(save=False)
    doc.delete()
    messages.success(request, _('Document deleted.'))
    return redirect('licenses:application_detail', pk=pk)


# ===== STAFF VIEWS =====

@login_required
def staff_review(request, pk):
    if not is_staff_member(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    application = get_object_or_404(LicenseApplication, pk=pk)

    if request.method == 'POST':
        form = ApplicationReviewForm(request.POST)
        if form.is_valid():
            decision = form.cleaned_data['decision']

            # ── Workflow guard: block illegal transitions ──────────────────────
            if not can_transition(application.status, decision):
                messages.error(
                    request,
                    _('Action not allowed: %(reason)s') % {
                        'reason': get_blocked_message(application.status)
                    },
                )
                return redirect('licenses:application_detail', pk=pk)

            review = form.save(commit=False)
            review.application = application
            review.reviewer = request.user
            review.save()

            # Update application status based on decision
            new_status = ApplicationReview.STATUS_AFTER_DECISION.get(review.decision)
            if new_status:
                application.status = new_status
                if new_status == 'under_review':
                    application.assigned_reviewer = request.user
                application.save()
                notify_status_changed(application, review)

            messages.success(request, _('Review submitted and application status updated.'))
            return redirect('licenses:application_detail', pk=pk)
    else:
        form = ApplicationReviewForm()

    # Assign reviewer if just submitted
    if application.status == 'submitted':
        application.status = 'under_review'
        application.assigned_reviewer = request.user
        application.save()

    context = {
        'application': application,
        'form': form,
    }
    return render(request, 'licenses/staff_review.html', context)


@login_required
def schedule_inspection(request, pk):
    if not is_staff_member(request.user):
        messages.error(request, _('Permission denied.'))
        return redirect('licenses:dashboard')

    application = get_object_or_404(LicenseApplication, pk=pk)

    if request.method == 'POST':
        form = InspectionForm(request.POST)
        if form.is_valid():
            inspection = form.save(commit=False)
            inspection.application = application
            inspection.save()
            application.status = 'inspection_scheduled'
            application.save()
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
    if not is_staff_member(request.user):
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
            application.status = 'inspection_completed'
            application.save()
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
    if not is_staff_member(request.user):
        messages.error(request, _('Permission denied.'))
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

    if request.method == 'POST':
        form = IssuedLicenseForm(request.POST)
        if form.is_valid():
            license_obj = form.save(commit=False)
            license_obj.application = application
            license_obj.issued_by = request.user
            license_obj.save()
            application.status = 'license_issued'
            application.save()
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
            'license_type', 'license_type__category', 'applicant',
        ).exclude(latitude=None).exclude(longitude=None)
    else:
        applications = LicenseApplication.objects.filter(
            applicant=request.user
        ).select_related('license_type').exclude(latitude=None).exclude(longitude=None)

    # Build GeoJSON-style feature list for the map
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
        'under_review': '#0dcaf0',
        'additional_info_required': '#ffc107',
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

    if is_staff(request.user):
        qs = LicenseApplication.objects.select_related('license_type', 'applicant')
    else:
        qs = LicenseApplication.objects.filter(applicant=request.user).select_related('license_type')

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
