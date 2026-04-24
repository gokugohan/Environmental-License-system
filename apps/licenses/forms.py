from django import forms
from django.utils.translation import gettext_lazy as _
from .models import (
    LicenseApplication, ApplicationDocument, ApplicationReview,
    Inspection, IssuedLicense, LicenseType, ApplicantResponse,
    LicenseNumberTemplate,
    # Phase 1 & 2 models
    ProjectScreening, PublicConsultation, PublicComment,
    EIATermsOfReference, Payment,
)


class LicenseApplicationForm(forms.ModelForm):
    class Meta:
        model = LicenseApplication
        fields = [
            'license_type',
            'project_name', 'project_description',
            'project_location', 'municipality', 'administrative_post', 'suku',
            'latitude', 'longitude',
            'project_area_hectares', 'estimated_investment_usd',
            'expected_workers', 'project_start_date', 'project_end_date',
            'company_name', 'company_registration_no',
            'contact_person', 'contact_email', 'contact_phone',
            'environmental_impact_summary', 'mitigation_measures',
            'applicant_notes',
        ]
        widgets = {
            'project_description': forms.Textarea(attrs={'rows': 4}),
            'environmental_impact_summary': forms.Textarea(attrs={'rows': 4}),
            'mitigation_measures': forms.Textarea(attrs={'rows': 4}),
            'applicant_notes': forms.Textarea(attrs={'rows': 3}),
            'project_start_date': forms.DateInput(attrs={'type': 'date'}),
            'project_end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['license_type'].queryset = LicenseType.objects.filter(is_active=True).select_related('category')
        self.fields['license_type'].label_from_instance = lambda obj: f'{obj.code} – {obj.name} ({obj.category.name})'
        # Mark optional fields
        optional_fields = [
            'municipality', 'administrative_post', 'suku',
            'latitude', 'longitude',
            'project_area_hectares', 'estimated_investment_usd',
            'expected_workers', 'project_start_date', 'project_end_date',
            'company_name', 'company_registration_no',
            'environmental_impact_summary', 'mitigation_measures', 'applicant_notes',
        ]
        for field in optional_fields:
            self.fields[field].required = False
            
        # Customize geography labels
        self.fields['municipality'].empty_label = _('Select Municipality')
        self.fields['administrative_post'].empty_label = _('Select Administrative Post')
        self.fields['suku'].empty_label = _('Select Suku')


# Allowed upload extensions and max size (20 MB)
_ALLOWED_EXTENSIONS = {
    '.pdf', '.doc', '.docx', '.odt',
    '.xls', '.xlsx', '.ods',
    '.jpg', '.jpeg', '.png', '.gif', '.tif', '.tiff',
    '.zip', '.rar', '.7z',
    '.dwg', '.dxf',
    '.kml', '.kmz', '.geojson',
    '.txt', '.csv',
}
_MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20 MB


class ApplicationDocumentForm(forms.ModelForm):
    class Meta:
        model = ApplicationDocument
        fields = ['document_type', 'title', 'file', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def clean_file(self):
        import os
        file = self.cleaned_data.get('file')
        if file:
            # Size check
            if file.size > _MAX_UPLOAD_BYTES:
                raise forms.ValidationError(
                    _('File size must not exceed 20 MB. Your file is %(size).1f MB.') % {
                        'size': file.size / (1024 * 1024)
                    }
                )
            # Extension check
            _basename, ext = os.path.splitext(file.name)
            if ext.lower() not in _ALLOWED_EXTENSIONS:
                raise forms.ValidationError(
                    _('File type "%(ext)s" is not permitted. '
                      'Allowed types: %(allowed)s') % {
                        'ext': ext or _('(no extension)'),
                        'allowed': ', '.join(sorted(_ALLOWED_EXTENSIONS)),
                    }
                )
        return file


class ApplicationReviewForm(forms.ModelForm):
    class Meta:
        model = ApplicationReview
        fields = ['decision', 'comments', 'is_visible_to_applicant']
        widgets = {
            'comments': forms.Textarea(attrs={'rows': 4}),
        }

    # Decisions that require Director / Competent Authority per Decree-Law 5/2011
    DIRECTOR_ONLY_DECISIONS = {'approve', 'reject', 'issue_license'}

    def __init__(self, *args, **kwargs):
        self.application = kwargs.pop('application', None)
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.application:
            from apps.licenses.workflow import get_allowed_decisions
            allowed = get_allowed_decisions(self.application)

            # Restrict approval decisions to Director / superuser only
            user_can_approve = (
                self.user is not None and
                (self.user.is_superuser or self.user.user_type == 'director')
            )
            if not user_can_approve:
                allowed = [d for d in allowed if d not in self.DIRECTOR_ONLY_DECISIONS]

            original_choices = ApplicationReview.DECISION_CHOICES
            self.fields['decision'].choices = [
                choice for choice in original_choices if choice[0] in allowed
            ]


class InspectionForm(forms.ModelForm):
    class Meta:
        model = Inspection
        fields = ['inspector', 'scheduled_date', 'scheduled_time', 'location_notes']
        widgets = {
            'scheduled_date': forms.DateInput(attrs={'type': 'date'}),
            'scheduled_time': forms.TimeInput(attrs={'type': 'time'}),
            'location_notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.accounts.models import User
        self.fields['inspector'].queryset = User.objects.filter(
            user_type__in=['inspector', 'staff', 'director']
        )

    def clean_scheduled_date(self):
        scheduled_date = self.cleaned_data.get('scheduled_date')
        from django.utils import timezone
        if scheduled_date and scheduled_date < timezone.now().date():
            raise forms.ValidationError(_("The scheduled date cannot be in the past."))
        return scheduled_date


class InspectionReportForm(forms.ModelForm):
    class Meta:
        model = Inspection
        fields = ['outcome', 'report', 'findings', 'recommendations']
        widgets = {
            'report': forms.Textarea(attrs={'rows': 5}),
            'findings': forms.Textarea(attrs={'rows': 4}),
            'recommendations': forms.Textarea(attrs={'rows': 4}),
        }


class IssuedLicenseForm(forms.ModelForm):
    class Meta:
        model = IssuedLicense
        fields = ['issued_date', 'expiry_date', 'conditions']
        widgets = {
            'issued_date': forms.DateInput(attrs={'type': 'date'}),
            'expiry_date': forms.DateInput(attrs={'type': 'date'}),
            'conditions': forms.Textarea(attrs={'rows': 5}),
        }


class ApplicationSearchForm(forms.Form):
    query = forms.CharField(
        required=False,
        label=_('Search'),
        widget=forms.TextInput(attrs={'placeholder': _('Application number, project name...')}),
    )
    status = forms.ChoiceField(
        required=False,
        choices=[('', _('All Statuses'))] + list(LicenseApplication.STATUS_CHOICES),
        label=_('Status'),
    )
    municipality = forms.ModelChoiceField(
        required=False,
        queryset=None, # Will be set in __init__
        empty_label=_('All Municipalities'),
        label=_('Municipality'),
    )

    license_type = forms.ModelChoiceField(
        required=False,
        queryset=LicenseType.objects.none(),
        empty_label=_('All License Types'),
        label=_('License Type'),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.core.models import Municipality
        from apps.licenses.models import LicenseType
        self.fields['municipality'].queryset = Municipality.objects.all()
        self.fields['license_type'].queryset = LicenseType.objects.filter(is_active=True)


class ApplicantResponseForm(forms.ModelForm):
    class Meta:
        model = ApplicantResponse
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3, 'placeholder': _('Write your response to this feedback...')}),
        }


class RevokeLicenseForm(forms.ModelForm):
    class Meta:
        model = IssuedLicense
        fields = ['revocation_reason']
        widgets = {
            'revocation_reason': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['revocation_reason'].required = True


class RenewLicenseForm(forms.ModelForm):
    renewal_notes = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3}),
        required=False,
        label=_('Renewal Notes / Justification')
    )

    class Meta:
        model = IssuedLicense
        fields = ['expiry_date']
        widgets = {
            'expiry_date': forms.DateInput(attrs={'type': 'date'}),
        }


class LicenseNumberTemplateForm(forms.ModelForm):
    class Meta:
        model = LicenseNumberTemplate
        fields = ['license_type', 'name', 'template', 'prefix', 'seq_padding', 'is_active', 'description']
        widgets = {
            'template': forms.TextInput(attrs={
                'class': 'form-control font-monospace',
                'placeholder': '{PREFIX}-{TYPE_CODE}-{YEAR}-{SEQ}',
            }),
            'description': forms.Textarea(attrs={'rows': 3}),
        }
        help_texts = {
            'template': _(
                'Tokens: {PREFIX}, {YEAR}, {YY}, {MONTH}, '
                '{TYPE_CODE}, {CATEGORY_CODE}, {MUN_CODE}, {SEQ}, {SEQ:N}'
            ),
        }

# ═══════════════════════════════════════════════════════════════════════════════
# Phase 1 & 2 — Enhancement Forms
# ═══════════════════════════════════════════════════════════════════════════════

class ProjectScreeningForm(forms.ModelForm):
    class Meta:
        model = ProjectScreening
        fields = ['category', 'justification', 'annex_reference']
        widgets = {
            'justification': forms.Textarea(attrs={'rows': 4}),
        }


class PublicConsultationForm(forms.ModelForm):
    class Meta:
        model = PublicConsultation
        fields = [
            'notice_title', 'notice_description',
            'consultation_start_date', 'consultation_end_date',
            'venue', 'status', 'consultation_report',
        ]
        widgets = {
            'notice_description': forms.Textarea(attrs={'rows': 4}),
            'consultation_start_date': forms.DateInput(attrs={'type': 'date'}),
            'consultation_end_date': forms.DateInput(attrs={'type': 'date'}),
            'consultation_report': forms.Textarea(attrs={'rows': 5}),
        }

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('consultation_start_date')
        end = cleaned.get('consultation_end_date')
        if start and end and end < start:
            raise forms.ValidationError(_('End date must be after start date.'))
        return cleaned


class PublicCommentForm(forms.ModelForm):
    """Public-facing form — no login required."""
    class Meta:
        model = PublicComment
        fields = ['commenter_name', 'commenter_organization', 'commenter_contact', 'comment_text']
        widgets = {
            'comment_text': forms.Textarea(attrs={'rows': 4, 'placeholder': _('Your comment...')}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['commenter_organization'].required = False
        self.fields['commenter_contact'].required = False


class EIATermsOfReferenceForm(forms.ModelForm):
    class Meta:
        model = EIATermsOfReference
        fields = ['submission_deadline', 'scope_description', 'required_sections', 'additional_requirements']
        widgets = {
            'submission_deadline': forms.DateInput(attrs={'type': 'date'}),
            'scope_description': forms.Textarea(attrs={'rows': 5}),
            'required_sections': forms.Textarea(attrs={'rows': 4}),
            'additional_requirements': forms.Textarea(attrs={'rows': 3}),
        }


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'payment_date', 'payment_method', 'reference_number', 'notes']
        widgets = {
            'payment_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        self.application = kwargs.pop('application', None)
        super().__init__(*args, **kwargs)

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if self.application and amount is not None:
            required_fee = self.application.license_type.fee_amount
            if amount != required_fee:
                raise forms.ValidationError(
                    _('Payment Rejected: The amount (USD %(amount)s) must exactly match the required regulatory fee (USD %(required)s).') % {
                        'amount': amount,
                        'required': required_fee
                    }
                )
        return amount
