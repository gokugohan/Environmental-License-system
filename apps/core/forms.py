from django import forms
from django.utils.translation import gettext_lazy as _
from .models import SiteSettings


class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        exclude = []
        labels = {
            'logo': _('Portal Logo'),
            'favicon': _('Browser Favicon'),
        }
        help_texts = {
            'logo': _('Recommended: PNG, 200×60px'),
            'favicon': _('Recommended: PNG, 32×32px'),
        }
        widgets = {
            'primary_color':       forms.TextInput(attrs={'type': 'color', 'class': 'form-control form-control-color'}),
            'secondary_color':     forms.TextInput(attrs={'type': 'color', 'class': 'form-control form-control-color'}),
            'navbar_text_color':   forms.TextInput(attrs={'type': 'color', 'class': 'form-control form-control-color'}),
            'contact_address':     forms.Textarea(attrs={'rows': 3}),
            'email_signature':     forms.Textarea(attrs={'rows': 3}),
            'about_text':          forms.Textarea(attrs={'rows': 6}),
            'footer_text':         forms.Textarea(attrs={'rows': 2}),
            'homepage_intro':      forms.Textarea(attrs={'rows': 3}),
            'homepage_intro_pt':   forms.Textarea(attrs={'rows': 3}),
            'homepage_intro_tet':  forms.Textarea(attrs={'rows': 3}),
            'meta_description':    forms.Textarea(attrs={'rows': 3}),
            'meta_description_pt': forms.Textarea(attrs={'rows': 3}),
            'meta_description_tet':forms.Textarea(attrs={'rows': 3}),
            'terms_and_conditions':forms.Textarea(attrs={'rows': 8}),
            'license_footer_text': forms.Textarea(attrs={'rows': 3}),
            'registration_start_date': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'registration_end_date':   forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
        }
