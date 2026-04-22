from django.db import models, transaction
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from apps.core.models import Municipality, AdministrativePost, Suku



# DISTRICT_CHOICES removed in favor of Municipality/AdministrativePost/Suku models


class LicenseCategory(models.Model):
    name = models.CharField(max_length=200, verbose_name=_('Name (English)'))
    name_pt = models.CharField(max_length=200, verbose_name=_('Name (Portuguese)'), blank=True)
    name_tet = models.CharField(max_length=200, verbose_name=_('Name (Tetum)'), blank=True)
    description = models.TextField(verbose_name=_('Description'), blank=True)
    description_pt = models.TextField(verbose_name=_('Description (Portuguese)'), blank=True)
    description_tet = models.TextField(verbose_name=_('Description (Tetum)'), blank=True)
    code = models.CharField(max_length=20, unique=True, verbose_name=_('Code'))
    icon = models.CharField(max_length=50, default='bi-file-earmark-check', verbose_name=_('Bootstrap Icon Class'))
    is_active = models.BooleanField(default=True, verbose_name=_('Active'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Display Order'))

    class Meta:
        verbose_name = _('License Category')
        verbose_name_plural = _('License Categories')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def get_name(self, lang='en'):
        if lang == 'pt' and self.name_pt:
            return self.name_pt
        if lang == 'tet' and self.name_tet:
            return self.name_tet
        return self.name

    @property
    def localized_name(self):
        from django.utils.translation import get_language
        lang = get_language()
        if lang == 'pt' and self.name_pt:
            return self.name_pt
        if lang == 'tet' and self.name_tet:
            return self.name_tet
        return self.name

    @property
    def localized_description(self):
        from django.utils.translation import get_language
        lang = get_language()
        if lang == 'pt' and self.description_pt:
            return self.description_pt
        if lang == 'tet' and self.description_tet:
            return self.description_tet
        return self.description


class LicenseType(models.Model):
    RISK_LEVELS = [
        ('low', _('Low Risk')),
        ('medium', _('Medium Risk')),
        ('high', _('High Risk')),
        ('very_high', _('Very High Risk')),
    ]

    category = models.ForeignKey(
        LicenseCategory, on_delete=models.CASCADE,
        related_name='types', verbose_name=_('Category'),
    )
    name = models.CharField(max_length=200, verbose_name=_('Name (English)'))
    name_pt = models.CharField(max_length=200, verbose_name=_('Name (Portuguese)'), blank=True)
    name_tet = models.CharField(max_length=200, verbose_name=_('Name (Tetum)'), blank=True)
    description = models.TextField(verbose_name=_('Description'), blank=True)
    description_pt = models.TextField(verbose_name=_('Description (Portuguese)'), blank=True)
    description_tet = models.TextField(verbose_name=_('Description (Tetum)'), blank=True)
    code = models.CharField(max_length=20, unique=True, verbose_name=_('Code'))
    risk_level = models.CharField(max_length=20, choices=RISK_LEVELS, default='medium', verbose_name=_('Risk Level'))
    fee_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name=_('Application Fee (USD)'),
    )
    processing_days = models.IntegerField(default=30, verbose_name=_('Processing Days'))
    validity_years = models.IntegerField(default=1, verbose_name=_('License Validity (Years)'))
    required_documents = models.TextField(blank=True, verbose_name=_('Required Documents (one per line)'))
    is_active = models.BooleanField(default=True, verbose_name=_('Active'))

    class Meta:
        verbose_name = _('License Type')
        verbose_name_plural = _('License Types')
        ordering = ['category', 'name']

    def __str__(self):
        return f'{self.code} – {self.name}'

    def get_required_documents_list(self):
        return [d.strip() for d in self.required_documents.split('\n') if d.strip()]

    @property
    def localized_name(self):
        from django.utils.translation import get_language
        lang = get_language()
        if lang == 'pt' and self.name_pt:
            return self.name_pt
        if lang == 'tet' and self.name_tet:
            return self.name_tet
        return self.name

    @property
    def localized_description(self):
        from django.utils.translation import get_language
        lang = get_language()
        if lang == 'pt' and self.description_pt:
            return self.description_pt
        if lang == 'tet' and self.description_tet:
            return self.description_tet
        return self.description

    @property
    def localized_risk(self):
        return self.get_risk_level_display()

    @property
    def adaptive_description(self):
        """Returns the license type description or falls back to category description."""
        desc = self.localized_description
        if not desc or len(desc.strip()) < 5:
            return self.category.localized_description
        return desc

    def get_risk_badge(self):
        colors = {
            'low': 'success',
            'medium': 'warning',
            'high': 'danger',
            'very_high': 'dark',
        }
        return colors.get(self.risk_level, 'secondary')


class LicenseApplication(models.Model):
    STATUS_CHOICES = [
        ('draft', _('Draft')),
        ('submitted', _('Submitted')),
        ('under_review', _('Under Review')),
        ('additional_info_required', _('Additional Information Required')),
        ('inspection_scheduled', _('Inspection Scheduled')),
        ('inspection_completed', _('Inspection Completed')),
        ('approved', _('Approved')),
        ('rejected', _('Rejected')),
        ('license_issued', _('License Issued')),
    ]

    # Identification
    application_number = models.CharField(
        max_length=50, unique=True,
        verbose_name=_('Application Number'), blank=True,
    )
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='applications', verbose_name=_('Applicant'),
    )
    license_type = models.ForeignKey(
        LicenseType, on_delete=models.CASCADE,
        related_name='applications', verbose_name=_('License Type'),
    )

    # Project Information
    project_name = models.CharField(max_length=300, verbose_name=_('Project Name'))
    project_description = models.TextField(verbose_name=_('Project Description'))
    project_location = models.CharField(max_length=500, verbose_name=_('Project Location / Address Detail'))
    municipality = models.ForeignKey(
        Municipality, on_delete=models.PROTECT,
        related_name='applications', verbose_name=_('Municipality'),
        null=True, blank=True
    )
    administrative_post = models.ForeignKey(
        AdministrativePost, on_delete=models.PROTECT,
        related_name='applications', verbose_name=_('Administrative Post'),
        null=True, blank=True
    )
    suku = models.ForeignKey(
        Suku, on_delete=models.PROTECT,
        related_name='applications', verbose_name=_('Suku / Village'),
        null=True, blank=True
    )
    project_area_hectares = models.DecimalField(
        max_digits=12, decimal_places=4,
        null=True, blank=True, verbose_name=_('Project Area (Hectares)'),
    )
    estimated_investment_usd = models.DecimalField(
        max_digits=15, decimal_places=2,
        null=True, blank=True, verbose_name=_('Estimated Investment (USD)'),
    )
    expected_workers = models.IntegerField(null=True, blank=True, verbose_name=_('Expected Number of Workers'))
    project_start_date = models.DateField(null=True, blank=True, verbose_name=_('Expected Project Start Date'))
    project_end_date = models.DateField(null=True, blank=True, verbose_name=_('Expected Project End Date'))

    # Applicant / Company Info
    company_name = models.CharField(max_length=300, blank=True, verbose_name=_('Company / Organization Name'))
    company_registration_no = models.CharField(max_length=100, blank=True, verbose_name=_('Company Registration Number'))
    contact_person = models.CharField(max_length=200, verbose_name=_('Contact Person'))
    contact_email = models.EmailField(verbose_name=_('Contact Email'))
    contact_phone = models.CharField(max_length=20, verbose_name=_('Contact Phone'))

    # Environmental
    environmental_impact_summary = models.TextField(
        blank=True, verbose_name=_('Environmental Impact Summary'),
    )
    mitigation_measures = models.TextField(
        blank=True, verbose_name=_('Proposed Mitigation Measures'),
    )

    # Status & Workflow
    status = models.CharField(
        max_length=30, choices=STATUS_CHOICES, default='draft',
        verbose_name=_('Status'), db_index=True,
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Created At'))
    submitted_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Submitted At'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Updated At'))

    # Assignment
    assigned_reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='assigned_applications',
        verbose_name=_('Assigned Reviewer'),
    )

    # Notes
    applicant_notes = models.TextField(blank=True, verbose_name=_('Applicant Notes'))

    # ── GIS / Location ────────────────────────────────────────────────────────
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6,
        null=True, blank=True, verbose_name=_('Latitude'),
        help_text=_('GPS latitude of the project site'),
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6,
        null=True, blank=True, verbose_name=_('Longitude'),
        help_text=_('GPS longitude of the project site'),
    )

    class Meta:
        verbose_name = _('License Application')
        verbose_name_plural = _('License Applications')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.application_number} – {self.project_name}'

    def save(self, *args, **kwargs):
        if not self.application_number:
            with transaction.atomic():
                year = timezone.now().year
                prefix = f'ELS-{year}-'
                last = (
                    LicenseApplication.objects
                    .select_for_update()
                    .filter(application_number__startswith=prefix)
                    .order_by('application_number')
                    .last()
                )
                if last:
                    try:
                        seq = int(last.application_number.split('-')[-1]) + 1
                    except (ValueError, IndexError):
                        seq = LicenseApplication.objects.filter(
                            application_number__startswith=prefix
                        ).count() + 1
                else:
                    seq = 1
                self.application_number = f'{prefix}{str(seq).zfill(4)}'
        super().save(*args, **kwargs)

    def get_status_badge_color(self):
        colors = {
            'draft': 'secondary',
            'submitted': 'primary',
            'under_review': 'info',
            'additional_info_required': 'warning',
            'inspection_scheduled': 'info',
            'inspection_completed': 'info',
            'approved': 'success',
            'rejected': 'danger',
            'license_issued': 'success',
        }
        return colors.get(self.status, 'secondary')

    def can_be_submitted(self):
        return self.status == 'draft' and self.documents.exists()

    def can_be_edited(self):
        return self.status in ['draft', 'under_review', 'additional_info_required']


class ApplicationDocument(models.Model):
    DOCUMENT_TYPES = [
        ('project_proposal', _('Project Proposal')),
        ('eia_report', _('Environmental Impact Assessment Report')),
        ('land_ownership', _('Land Ownership Certificate')),
        ('company_registration', _('Company Registration Certificate')),
        ('technical_drawings', _('Technical Drawings / Plans')),
        ('financial_proof', _('Proof of Financial Capacity')),
        ('permit_other_agency', _('Permit from Other Agency')),
        ('map_location', _('Location Map / GPS Coordinates')),
        ('photos', _('Site Photos')),
        ('other', _('Other Supporting Document')),
    ]

    application = models.ForeignKey(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='documents', verbose_name=_('Application'),
    )
    document_type = models.CharField(
        max_length=50, choices=DOCUMENT_TYPES,
        verbose_name=_('Document Type'),
    )
    title = models.CharField(max_length=300, verbose_name=_('Document Title'))
    file = models.FileField(upload_to='application_documents/%Y/%m/', verbose_name=_('File'))
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name=_('Uploaded By'),
    )
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Uploaded At'))
    notes = models.TextField(blank=True, verbose_name=_('Notes'))

    class Meta:
        verbose_name = _('Application Document')
        verbose_name_plural = _('Application Documents')
        ordering = ['document_type', 'uploaded_at']

    def __str__(self):
        return f'{self.application.application_number} – {self.title}'

    def filename(self):
        import os
        return os.path.basename(self.file.name)

    def file_extension(self):
        import os
        _, ext = os.path.splitext(self.file.name)
        return ext.lower()

    def file_icon(self):
        ext = self.file_extension()
        icons = {
            '.pdf': 'bi-file-earmark-pdf text-danger',
            '.doc': 'bi-file-earmark-word text-primary',
            '.docx': 'bi-file-earmark-word text-primary',
            '.xls': 'bi-file-earmark-excel text-success',
            '.xlsx': 'bi-file-earmark-excel text-success',
            '.jpg': 'bi-file-earmark-image text-info',
            '.jpeg': 'bi-file-earmark-image text-info',
            '.png': 'bi-file-earmark-image text-info',
        }
        return icons.get(ext, 'bi-file-earmark')


class ApplicationReview(models.Model):
    DECISION_CHOICES = [
        ('request_info', _('Request Additional Information')),
        ('schedule_inspection', _('Schedule Inspection')),
        ('approve', _('Approve Application')),
        ('reject', _('Reject Application')),
        ('issue_license', _('Issue License')),
        ('comment', _('Internal Comment')),
    ]

    STATUS_AFTER_DECISION = {
        'request_info': 'additional_info_required',
        'schedule_inspection': 'inspection_scheduled',
        'approve': 'approved',
        'reject': 'rejected',
        'issue_license': 'license_issued',
        'comment': None,
    }

    application = models.ForeignKey(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='reviews', verbose_name=_('Application'),
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        verbose_name=_('Reviewer'),
    )
    decision = models.CharField(
        max_length=30, choices=DECISION_CHOICES,
        verbose_name=_('Decision / Action'),
    )
    comments = models.TextField(verbose_name=_('Comments / Remarks'))
    reviewed_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Reviewed At'))
    is_visible_to_applicant = models.BooleanField(default=True, verbose_name=_('Visible to Applicant'), db_index=True)

    class Meta:
        verbose_name = _('Application Review')
        verbose_name_plural = _('Application Reviews')
        ordering = ['-reviewed_at']

    def __str__(self):
        return f'Review of {self.application.application_number} by {self.reviewer}'


class ApplicantResponse(models.Model):
    """Allows an applicant to reply to a specific staff review/feedback."""

    review = models.ForeignKey(
        ApplicationReview, on_delete=models.CASCADE,
        related_name='responses', verbose_name=_('Review'),
    )
    application = models.ForeignKey(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='applicant_responses', verbose_name=_('Application'),
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        verbose_name=_('Author'),
    )
    message = models.TextField(verbose_name=_('Response Message'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Created At'))

    class Meta:
        verbose_name = _('Applicant Response')
        verbose_name_plural = _('Applicant Responses')
        ordering = ['created_at']

    def __str__(self):
        return f'Response by {self.author} on {self.application.application_number}'


class ApplicationAuditLog(models.Model):
    """Immutable audit trail for every significant action on an application."""

    ACTION_CHOICES = [
        ('created', _('Application Created')),
        ('edited', _('Application Edited')),
        ('submitted', _('Application Submitted')),
        ('status_changed', _('Status Changed')),
        ('review_added', _('Review Added')),
        ('document_uploaded', _('Document Uploaded')),
        ('document_deleted', _('Document Deleted')),
        ('response_added', _('Applicant Response Added')),
        ('inspection_scheduled', _('Inspection Scheduled')),
        ('inspection_completed', _('Inspection Completed')),
        ('license_issued', _('License Issued')),
        ('resubmitted', _('Application Resubmitted')),
    ]

    application = models.ForeignKey(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='audit_logs', verbose_name=_('Application'),
    )
    action = models.CharField(
        max_length=30, choices=ACTION_CHOICES,
        verbose_name=_('Action'),
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, verbose_name=_('Actor'),
    )
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name=_('Timestamp'), db_index=True)
    details = models.TextField(blank=True, verbose_name=_('Details'))
    old_status = models.CharField(max_length=30, blank=True, verbose_name=_('Previous Status'))
    new_status = models.CharField(max_length=30, blank=True, verbose_name=_('New Status'))

    class Meta:
        verbose_name = _('Application Audit Log')
        verbose_name_plural = _('Application Audit Logs')
        ordering = ['-timestamp']

    def __str__(self):
        return f'[{self.get_action_display()}] {self.application.application_number} by {self.actor}'

    @classmethod
    def log(cls, application, action, actor, details='', old_status='', new_status=''):
        """Convenience factory method to create an audit entry."""
        return cls.objects.create(
            application=application,
            action=action,
            actor=actor,
            details=details,
            old_status=old_status,
            new_status=new_status,
        )

class Inspection(models.Model):
    STATUS_CHOICES = [
        ('scheduled', _('Scheduled')),
        ('in_progress', _('In Progress')),
        ('completed', _('Completed')),
        ('cancelled', _('Cancelled')),
    ]

    OUTCOME_CHOICES = [
        ('pass', _('Pass – Meets Requirements')),
        ('conditional_pass', _('Conditional Pass – Minor Issues')),
        ('fail', _('Fail – Does Not Meet Requirements')),
        ('pending', _('Pending Report')),
    ]

    application = models.ForeignKey(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='inspections', verbose_name=_('Application'),
    )
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='inspections_done', verbose_name=_('Inspector'),
    )
    scheduled_date = models.DateField(verbose_name=_('Scheduled Date'), db_index=True)
    scheduled_time = models.TimeField(null=True, blank=True, verbose_name=_('Scheduled Time'))
    location_notes = models.TextField(blank=True, verbose_name=_('Location / Access Notes'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled', verbose_name=_('Status'), db_index=True)
    outcome = models.CharField(max_length=20, choices=OUTCOME_CHOICES, default='pending', verbose_name=_('Outcome'))
    report = models.TextField(blank=True, verbose_name=_('Inspection Report'))
    findings = models.TextField(blank=True, verbose_name=_('Key Findings'))
    recommendations = models.TextField(blank=True, verbose_name=_('Recommendations'))
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Completed At'))

    class Meta:
        verbose_name = _('Inspection')
        verbose_name_plural = _('Inspections')
        ordering = ['-scheduled_date']

    def __str__(self):
        return f'Inspection for {self.application.application_number} on {self.scheduled_date}'

    def get_outcome_badge(self):
        colors = {
            'pass': 'success',
            'conditional_pass': 'warning',
            'fail': 'danger',
            'pending': 'secondary',
        }
        return colors.get(self.outcome, 'secondary')

    @property
    def can_submit_report(self):
        return self.status == 'scheduled' and timezone.now().date() >= self.scheduled_date

    @property
    def is_overdue(self):
        return self.status == 'scheduled' and timezone.now().date() > self.scheduled_date


class LicenseNumberTemplate(models.Model):
    """
    Configurable license number format per license type.
    Supports placeholder tokens: {PREFIX}, {YEAR}, {YY}, {MONTH},
    {TYPE_CODE}, {CATEGORY_CODE}, {MUN_CODE}, {SEQ}, {SEQ:N}.
    """
    license_type = models.OneToOneField(
        'LicenseType', on_delete=models.CASCADE,
        related_name='number_template',
        verbose_name=_('License Type'),
        help_text=_('Each license type can have its own format template.'),
    )
    name = models.CharField(
        max_length=100, verbose_name=_('Template Name'),
        help_text=_('A descriptive name, e.g. "Agricultural Standard Format"'),
    )
    template = models.CharField(
        max_length=200,
        default='{PREFIX}-{TYPE_CODE}-{YEAR}-{SEQ}',
        verbose_name=_('Format Template'),
        help_text=_(
            'Use placeholders: {PREFIX}, {YEAR}, {YY}, {MONTH}, '
            '{TYPE_CODE}, {CATEGORY_CODE}, {MUN_CODE}, {SEQ}, {SEQ:4}'
        ),
    )
    prefix = models.CharField(
        max_length=20, default='ELS',
        verbose_name=_('Prefix'),
        help_text=_('Substituted for {PREFIX} in the template.'),
    )
    seq_padding = models.PositiveIntegerField(
        default=4,
        verbose_name=_('Sequence Padding'),
        help_text=_('Number of digits to pad the sequence number, e.g. 4 → 0001.'),
    )
    is_active = models.BooleanField(
        default=True, verbose_name=_('Active'),
        help_text=_('If disabled, the system default format is used for this license type.'),
    )
    description = models.TextField(
        blank=True, verbose_name=_('Description / Notes'),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Created At'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Updated At'))

    class Meta:
        verbose_name = _('License Number Template')
        verbose_name_plural = _('License Number Templates')
        ordering = ['license_type']

    def __str__(self):
        return f'{self.license_type.name} – {self.name}'

    def get_preview(self, sample_seq=1):
        """Return a rendered preview of this template with sample data."""
        from apps.licenses.numbering import render_template
        return render_template(
            self, seq=sample_seq,
            type_code=self.license_type.code,
            category_code=self.license_type.category.code if self.license_type.category_id else 'CAT',
            mun_code='DIL',
        )


class IssuedLicense(models.Model):
    application = models.OneToOneField(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='issued_license', verbose_name=_('Application'),
    )
    license_number = models.CharField(
        max_length=100, unique=True,
        verbose_name=_('License Number'), blank=True,
    )
    issued_date = models.DateField(verbose_name=_('Issue Date'))
    expiry_date = models.DateField(verbose_name=_('Expiry Date'))
    conditions = models.TextField(blank=True, verbose_name=_('License Conditions'))
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        verbose_name=_('Issued By'),
    )
    is_active = models.BooleanField(default=True, verbose_name=_('Active'), db_index=True)
    revoked_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Revoked At'))
    revocation_reason = models.TextField(blank=True, verbose_name=_('Revocation Reason'))

    class Meta:
        verbose_name = _('Issued License')
        verbose_name_plural = _('Issued Licenses')
        ordering = ['-issued_date']

    def __str__(self):
        return self.license_number

    def save(self, *args, **kwargs):
        if not self.license_number:
            from apps.licenses.numbering import generate_license_number
            self.license_number = generate_license_number(self.application)
        super().save(*args, **kwargs)

    def is_expired(self):
        from django.utils import timezone
        return self.expiry_date < timezone.now().date()

    def days_until_expiry(self):
        from django.utils import timezone
        delta = self.expiry_date - timezone.now().date()
        return delta.days


class EmailLog(models.Model):
    """Audit trail for every email notification the system attempts to send."""

    STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('sent', _('Sent')),
        ('failed', _('Failed')),
    ]

    subject = models.CharField(max_length=300, verbose_name=_('Subject'))
    recipients = models.TextField(
        verbose_name=_('Recipients'),
        help_text=_('Comma-separated list of email addresses'),
    )
    template = models.CharField(max_length=100, verbose_name=_('Template Name'))
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default='pending',
        verbose_name=_('Status'), db_index=True,
    )
    error = models.TextField(blank=True, verbose_name=_('Error Message'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Created At'))
    sent_at = models.DateTimeField(
        null=True, blank=True, verbose_name=_('Sent At'),
    )

    class Meta:
        verbose_name = _('Email Log')
        verbose_name_plural = _('Email Logs')
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.status.upper()}] {self.subject} → {self.recipients[:60]}'
