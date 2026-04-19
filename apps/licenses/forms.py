from django import forms
from django.utils.translation import gettext_lazy as _
from .models import (
    LicenseApplication, ApplicationDocument, ApplicationReview,
    Inspection, IssuedLicense, LicenseType,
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


class ApplicationDocumentForm(forms.ModelForm):
    class Meta:
        model = ApplicationDocument
        fields = ['document_type', 'title', 'file', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 2}),
        }


class ApplicationReviewForm(forms.ModelForm):
    class Meta:
        model = ApplicationReview
        fields = ['decision', 'comments', 'is_visible_to_applicant']
        widgets = {
            'comments': forms.Textarea(attrs={'rows': 4}),
        }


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
            user_type__in=['inspector', 'staff', 'admin']
        )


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
