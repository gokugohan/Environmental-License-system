from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.utils.translation import gettext_lazy as _
from .models import User


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, label=_('Email Address'))
    first_name = forms.CharField(max_length=100, required=True, label=_('First Name'))
    last_name = forms.CharField(max_length=100, required=True, label=_('Last Name'))
    phone = forms.CharField(max_length=20, required=False, label=_('Phone Number'))
    organization = forms.CharField(max_length=200, required=False, label=_('Organization / Company'))
    national_id = forms.CharField(max_length=50, required=False, label=_('National ID / Passport'))
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False, label=_('Address'))

    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'phone', 'organization', 'national_id', 'municipality', 
            'administrative_post', 'suku', 'address',
        ]

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(_('This email address is already registered.'))
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.user_type = 'applicant'
        user.is_active = False
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(label=_('Username or Email'))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'autofocus': True, 'class': 'form-control'})
        self.fields['password'].widget.attrs.update({'class': 'form-control'})


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'email', 'phone',
            'organization', 'national_id', 'municipality', 
            'administrative_post', 'suku', 'address',
            'profile_picture',
        ]
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
            'municipality': forms.Select(attrs={'class': 'form-select'}),
            'administrative_post': forms.Select(attrs={'class': 'form-select'}),
            'suku': forms.Select(attrs={'class': 'form-select'}),
        }
