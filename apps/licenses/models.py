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
        ('screening', _('Screening')),
        ('under_review', _('Under Review')),
        ('additional_info_required', _('Additional Information Required')),
        ('public_consultation', _('Public Consultation')),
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

    @property
    def sla_days_elapsed(self):
        """Returns number of calendar days since submission."""
        if not self.submitted_at:
            return 0
        from django.utils import timezone
        end_time = self.updated_at if self.status in ['approved', 'rejected', 'license_issued'] else timezone.now()
        delta = end_time - self.submitted_at
        return delta.days

    @property
    def sla_status(self):
        """Returns 'on_track', 'approaching', or 'overdue' based on LicenseType limits."""
        if self.status in ['draft', 'approved', 'rejected', 'license_issued']:
            return 'completed'
        
        elapsed = self.sla_days_elapsed
        limit = self.license_type.processing_days or 30
        
        if elapsed > limit:
            return 'overdue'
        if elapsed > (limit * 0.8):
            return 'approaching'
        return 'on_track'

    @property
    def sla_percentage(self):
        """Returns completion percentage of the allowed processing time."""
        if not self.submitted_at: return 0
        limit = self.license_type.processing_days or 30
        return min(100, round((self.sla_days_elapsed / limit) * 100))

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
            'screening': 'info',
            'under_review': 'info',
            'additional_info_required': 'warning',
            'public_consultation': 'warning',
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
        return self.status in ['draft', 'additional_info_required']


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
        ('begin_screening', _('Begin Screening')),
        ('request_info', _('Request Additional Information')),
        ('begin_consultation', _('Begin Public Consultation')),
        ('conclude_consultation', _('Conclude Consultation & Resume Review')),
        ('schedule_inspection', _('Schedule Inspection')),
        ('approve', _('Approve Application')),
        ('reject', _('Reject Application')),
        ('issue_license', _('Issue License')),
        ('comment', _('Internal Comment')),
    ]

    STATUS_AFTER_DECISION = {
        'begin_screening': 'screening',
        'request_info': 'additional_info_required',
        'begin_consultation': 'public_consultation',
        'conclude_consultation': 'under_review',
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
        ('status_change', _('Status Changed')),
        ('review_added', _('Review Added')),
        ('document_uploaded', _('Document Uploaded')),
        ('document_deleted', _('Document Deleted')),
        ('response_added', _('Applicant Response Added')),
        ('inspection_scheduled', _('Inspection Scheduled')),
        ('inspection_completed', _('Inspection Completed')),
        ('license_issued', _('License Issued')),
        ('license_revoked', _('License Revoked')),
        ('license_renewed', _('License Renewed')),
        ('resubmitted', _('Application Resubmitted')),
        ('eia_tor_issued', _('EIA Terms of Reference Issued')),
        ('payment_recorded', _('Payment Recorded')),
        ('payment_verified', _('Payment Verified')),
        ('payment_rejected', _('Payment Rejected')),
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
    verification_code = models.CharField(
        max_length=64, unique=True, blank=True,
        verbose_name=_('Verification Code'),
        help_text=_('Unique code for public license authenticity verification.'),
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
        if not self.verification_code:
            import uuid
            self.verification_code = uuid.uuid4().hex
        super().save(*args, **kwargs)

    def is_expired(self):
        from django.utils import timezone
        return self.expiry_date < timezone.now().date()

    def days_until_expiry(self):
        from django.utils import timezone
        delta = self.expiry_date - timezone.now().date()
        return delta.days

    @property
    def validity_status(self):
        """Returns 'valid', 'expired', or 'revoked'."""
        if not self.is_active:
            return 'revoked'
        if self.is_expired():
            return 'expired'
        return 'valid'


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


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 1 — Legally Critical (Decree-Law 5/2011)
# ═══════════════════════════════════════════════════════════════════════════════

ENVIRONMENTAL_CATEGORY_CHOICES = [
    ('A', _('Category A – Full EIA Required')),
    ('B', _('Category B – Simplified Assessment')),
    ('C', _('Category C – Minimal / Exempt')),
]


class ProjectScreening(models.Model):
    """
    Mandatory first step per Decree-Law 5/2011, Annexes I & II.
    Determines the environmental category (A/B/C) which drives the
    entire downstream assessment process.
    """
    application = models.OneToOneField(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='screening', verbose_name=_('Application'),
    )
    category = models.CharField(
        max_length=1, choices=ENVIRONMENTAL_CATEGORY_CHOICES,
        verbose_name=_('Environmental Category'),
    )
    determination_date = models.DateField(
        auto_now_add=True, verbose_name=_('Determination Date'),
    )
    determined_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        verbose_name=_('Determined By'),
    )
    justification = models.TextField(
        verbose_name=_('Justification / Legal Rationale'),
        help_text=_('Explain why this category was assigned.'),
    )
    annex_reference = models.CharField(
        max_length=100, blank=True,
        verbose_name=_('Annex / Section Reference'),
        help_text=_('Reference to Annex I or II of Decree-Law 5/2011'),
    )
    requires_full_eia = models.BooleanField(
        default=False, verbose_name=_('Requires Full EIA'),
    )
    requires_public_consultation = models.BooleanField(
        default=False, verbose_name=_('Requires Public Consultation'),
    )

    class Meta:
        verbose_name = _('Project Screening')
        verbose_name_plural = _('Project Screenings')

    def __str__(self):
        return f'{self.application.application_number} → Category {self.category}'

    def save(self, *args, **kwargs):
        if self.category == 'A':
            self.requires_full_eia = True
            self.requires_public_consultation = True
        elif self.category == 'B':
            self.requires_full_eia = False
            self.requires_public_consultation = False
        else:
            self.requires_full_eia = False
            self.requires_public_consultation = False
        super().save(*args, **kwargs)


class PublicConsultation(models.Model):
    """
    Mandatory for Category A projects per DL 5/2011, Art. 16–19
    and Ministerial Decision 47/2017.
    """
    CONSULTATION_STATUS = [
        ('planned', _('Planned')),
        ('open', _('Open for Comments')),
        ('closed', _('Closed')),
        ('report_submitted', _('Report Submitted')),
    ]

    application = models.ForeignKey(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='consultations', verbose_name=_('Application'),
    )
    notice_title = models.CharField(max_length=300, verbose_name=_('Notice Title'))
    notice_description = models.TextField(
        verbose_name=_('Public Notice Description'),
        help_text=_('Project summary for public disclosure.'),
    )
    consultation_start_date = models.DateField(verbose_name=_('Consultation Start Date'))
    consultation_end_date = models.DateField(verbose_name=_('Consultation End Date'))
    venue = models.CharField(
        max_length=300, blank=True,
        verbose_name=_('Consultation Venue'),
        help_text=_('Physical location for in-person public hearing.'),
    )
    status = models.CharField(
        max_length=20, choices=CONSULTATION_STATUS, default='planned',
        verbose_name=_('Status'), db_index=True,
    )
    consultation_report = models.TextField(
        blank=True, verbose_name=_('Consultation Summary Report'),
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        verbose_name=_('Created By'),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Created At'))

    @property
    def is_expired(self):
        from django.utils import timezone
        return timezone.now().date() > self.consultation_end_date

    class Meta:
        verbose_name = _('Public Consultation')
        verbose_name_plural = _('Public Consultations')
        ordering = ['-consultation_start_date']

    def __str__(self):
        return f'{self.notice_title} ({self.application.application_number})'

    @property
    def is_open(self):
        today = timezone.now().date()
        return (
            self.status == 'open'
            and self.consultation_start_date <= today <= self.consultation_end_date
        )


class PublicComment(models.Model):
    """Public comment submitted during a consultation period."""
    consultation = models.ForeignKey(
        PublicConsultation, on_delete=models.CASCADE,
        related_name='comments', verbose_name=_('Consultation'),
    )
    commenter_name = models.CharField(max_length=200, verbose_name=_('Name'))
    commenter_organization = models.CharField(
        max_length=200, blank=True, verbose_name=_('Organization'),
    )
    commenter_contact = models.CharField(
        max_length=200, blank=True, verbose_name=_('Contact (Email/Phone)'),
    )
    comment_text = models.TextField(verbose_name=_('Comment'))
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Submitted At'))
    staff_response = models.TextField(blank=True, verbose_name=_('Staff Response'))
    responded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, verbose_name=_('Responded By'),
    )
    responded_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Responded At'))

    class Meta:
        verbose_name = _('Public Comment')
        verbose_name_plural = _('Public Comments')
        ordering = ['-submitted_at']

    def __str__(self):
        return f'Comment by {self.commenter_name} on {self.consultation}'


class EIATermsOfReference(models.Model):
    """
    Terms of Reference issued by ELMS after screening, per MD 46/2017.
    Defines what the EIA study must cover.
    """
    application = models.OneToOneField(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='eia_tor', verbose_name=_('Application'),
    )
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        verbose_name=_('Issued By'),
    )
    issued_date = models.DateField(auto_now_add=True, verbose_name=_('Issued Date'))
    submission_deadline = models.DateField(
        verbose_name=_('EIA Submission Deadline'),
        help_text=_('Deadline for the applicant to submit the EIA report.'),
    )
    scope_description = models.TextField(
        verbose_name=_('Scope Description'),
        help_text=_('Define the required study components, baseline data, and assessment methodology.'),
    )
    required_sections = models.TextField(
        blank=True, verbose_name=_('Required EIA Sections (one per line)'),
        help_text=_('e.g. Baseline Environment, Impact Prediction, Alternatives Analysis, Mitigation Measures'),
    )
    additional_requirements = models.TextField(
        blank=True, verbose_name=_('Additional Requirements'),
    )

    class Meta:
        verbose_name = _('EIA Terms of Reference')
        verbose_name_plural = _('EIA Terms of Reference')

    def __str__(self):
        return f'ToR for {self.application.application_number}'

    def get_required_sections_list(self):
        return [s.strip() for s in self.required_sections.split('\n') if s.strip()]


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 2 — Important Enhancements
# ═══════════════════════════════════════════════════════════════════════════════

class EvaluationCommittee(models.Model):
    """
    Multi-member evaluation committee per Ministerial Decision 45/2017.
    """
    RECOMMENDATION_CHOICES = [
        ('pending', _('Pending')),
        ('approve', _('Recommend Approval')),
        ('reject', _('Recommend Rejection')),
        ('revise', _('Recommend Revision')),
    ]

    application = models.OneToOneField(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='evaluation_committee', verbose_name=_('Application'),
    )
    formed_date = models.DateField(verbose_name=_('Committee Formation Date'))
    recommendation = models.CharField(
        max_length=20, choices=RECOMMENDATION_CHOICES, default='pending',
        verbose_name=_('Committee Recommendation'),
    )
    recommendation_date = models.DateField(
        null=True, blank=True, verbose_name=_('Recommendation Date'),
    )
    recommendation_report = models.TextField(
        blank=True, verbose_name=_('Recommendation Report'),
    )

    class Meta:
        verbose_name = _('Evaluation Committee')
        verbose_name_plural = _('Evaluation Committees')

    def __str__(self):
        return f'Committee for {self.application.application_number}'


class CommitteeMember(models.Model):
    ROLE_CHOICES = [
        ('chair', _('Chairperson')),
        ('member', _('Member')),
        ('technical_expert', _('Technical Expert')),
        ('observer', _('Observer')),
    ]
    VOTE_CHOICES = [
        ('pending', _('Pending')),
        ('approve', _('Approve')),
        ('reject', _('Reject')),
        ('abstain', _('Abstain')),
    ]

    committee = models.ForeignKey(
        EvaluationCommittee, on_delete=models.CASCADE,
        related_name='members', verbose_name=_('Committee'),
    )
    member = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, verbose_name=_('System User'),
    )
    external_name = models.CharField(
        max_length=200, blank=True,
        verbose_name=_('External Member Name'),
    )
    organization = models.CharField(max_length=200, verbose_name=_('Organization'))
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member', verbose_name=_('Role'))
    vote = models.CharField(max_length=20, choices=VOTE_CHOICES, default='pending', verbose_name=_('Vote'))
    comments = models.TextField(blank=True, verbose_name=_('Comments'))

    class Meta:
        verbose_name = _('Committee Member')
        verbose_name_plural = _('Committee Members')

    def __str__(self):
        name = self.member.get_full_name() if self.member else self.external_name
        return f'{name} ({self.organization})'


class FeeSchedule(models.Model):
    """Configurable fee structure per license type and stage (2025 Gov Decree)."""
    STAGE_CHOICES = [
        ('application', _('Application Submission')),
        ('screening', _('Screening')),
        ('eia_review', _('EIA Review')),
        ('license_issuance', _('License Issuance')),
        ('renewal', _('Renewal')),
        ('amendment', _('Amendment')),
    ]

    license_type = models.ForeignKey(
        LicenseType, on_delete=models.CASCADE,
        related_name='fee_schedules', verbose_name=_('License Type'),
    )
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, verbose_name=_('Stage'))
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name=_('Amount (USD)'))
    description = models.CharField(max_length=200, verbose_name=_('Description'))
    is_active = models.BooleanField(default=True, verbose_name=_('Active'))

    class Meta:
        verbose_name = _('Fee Schedule')
        verbose_name_plural = _('Fee Schedules')
        unique_together = ['license_type', 'stage']
        ordering = ['license_type', 'stage']

    def __str__(self):
        return f'{self.license_type.code} – {self.get_stage_display()} – USD {self.amount}'


class Payment(models.Model):
    """Tracks payments against an application."""
    PAYMENT_METHOD_CHOICES = [
        ('bank_transfer', _('Bank Transfer')),
        ('cash', _('Cash')),
        ('check', _('Check / Cheque')),
        ('online', _('Online Payment')),
    ]
    PAYMENT_STATUS_CHOICES = [
        ('pending', _('Pending Verification')),
        ('verified', _('Verified')),
        ('rejected', _('Rejected')),
    ]

    application = models.ForeignKey(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='payments', verbose_name=_('Application'),
    )
    fee_schedule = models.ForeignKey(
        FeeSchedule, on_delete=models.SET_NULL,
        null=True, blank=True, verbose_name=_('Fee Schedule'),
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name=_('Amount (USD)'))
    payment_date = models.DateField(verbose_name=_('Payment Date'))
    payment_method = models.CharField(
        max_length=20, choices=PAYMENT_METHOD_CHOICES, verbose_name=_('Payment Method'),
    )
    reference_number = models.CharField(max_length=100, verbose_name=_('Reference Number'))
    receipt_number = models.CharField(
        max_length=100, unique=True, blank=True, verbose_name=_('Receipt Number'),
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='verified_payments', verbose_name=_('Verified By'),
    )
    verified_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Verified At'))
    status = models.CharField(
        max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending',
        verbose_name=_('Status'), db_index=True,
    )
    notes = models.TextField(blank=True, verbose_name=_('Notes'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Created At'))

    class Meta:
        verbose_name = _('Payment')
        verbose_name_plural = _('Payments')
        ordering = ['-payment_date']

    def __str__(self):
        return f'Payment {self.receipt_number} – USD {self.amount}'

    def save(self, *args, **kwargs):
        if not self.receipt_number:
            with transaction.atomic():
                year = timezone.now().year
                prefix = f'REC-{year}-'
                last = (
                    Payment.objects
                    .select_for_update()
                    .filter(receipt_number__startswith=prefix)
                    .order_by('receipt_number')
                    .last()
                )
                seq = 1
                if last:
                    try:
                        seq = int(last.receipt_number.split('-')[-1]) + 1
                    except (ValueError, IndexError):
                        seq = Payment.objects.filter(
                            receipt_number__startswith=prefix
                        ).count() + 1
                self.receipt_number = f'{prefix}{str(seq).zfill(5)}'
        super().save(*args, **kwargs)


class StatusTransitionLog(models.Model):
    """Tracks time spent in each status for SLA/deadline reporting."""
    application = models.ForeignKey(
        LicenseApplication, on_delete=models.CASCADE,
        related_name='transition_logs', verbose_name=_('Application'),
    )
    status = models.CharField(max_length=30, verbose_name=_('Status'))
    entered_at = models.DateTimeField(verbose_name=_('Entered At'))
    exited_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Exited At'))
    duration_hours = models.FloatField(null=True, blank=True, verbose_name=_('Duration (Hours)'))

    class Meta:
        verbose_name = _('Status Transition Log')
        verbose_name_plural = _('Status Transition Logs')
        ordering = ['application', 'entered_at']

    def __str__(self):
        return f'{self.application.application_number} – {self.status}'

    def close(self):
        """Mark exit time and compute duration."""
        self.exited_at = timezone.now()
        delta = self.exited_at - self.entered_at
        self.duration_hours = round(delta.total_seconds() / 3600, 2)
        self.save(update_fields=['exited_at', 'duration_hours'])


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 3 — Nice-to-Have
# ═══════════════════════════════════════════════════════════════════════════════

class LicenseAmendment(models.Model):
    """Formal amendment/variation to an issued license."""
    AMENDMENT_TYPE_CHOICES = [
        ('minor_variation', _('Minor Variation')),
        ('major_variation', _('Major Variation')),
        ('transfer', _('License Transfer')),
        ('extension', _('Time Extension')),
    ]
    AMENDMENT_STATUS_CHOICES = [
        ('submitted', _('Submitted')),
        ('under_review', _('Under Review')),
        ('approved', _('Approved')),
        ('rejected', _('Rejected')),
    ]

    license = models.ForeignKey(
        IssuedLicense, on_delete=models.CASCADE,
        related_name='amendments', verbose_name=_('License'),
    )
    amendment_type = models.CharField(
        max_length=20, choices=AMENDMENT_TYPE_CHOICES, verbose_name=_('Amendment Type'),
    )
    description = models.TextField(verbose_name=_('Description of Changes'))
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='amendment_requests', verbose_name=_('Requested By'),
    )
    requested_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Requested At'))
    status = models.CharField(
        max_length=20, choices=AMENDMENT_STATUS_CHOICES, default='submitted',
        verbose_name=_('Status'), db_index=True,
    )
    requires_new_eia = models.BooleanField(default=False, verbose_name=_('Requires New EIA'))
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='amendment_reviews', verbose_name=_('Reviewed By'),
    )
    decision_date = models.DateField(null=True, blank=True, verbose_name=_('Decision Date'))
    conditions = models.TextField(blank=True, verbose_name=_('Conditions / Notes'))

    class Meta:
        verbose_name = _('License Amendment')
        verbose_name_plural = _('License Amendments')
        ordering = ['-requested_at']

    def __str__(self):
        return f'{self.get_amendment_type_display()} – {self.license.license_number}'
