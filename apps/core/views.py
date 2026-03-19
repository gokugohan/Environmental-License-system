from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from apps.licenses.models import LicenseCategory, LicenseType, LicenseApplication, IssuedLicense
from .models import SiteSettings
from .forms import SiteSettingsForm


def home(request):
    categories = LicenseCategory.objects.filter(is_active=True).prefetch_related('types')
    stats = {
        'total_applications': LicenseApplication.objects.count(),
        'issued_licenses': IssuedLicense.objects.filter(is_active=True).count(),
        'license_types': LicenseType.objects.filter(is_active=True).count(),
        'categories': categories.count(),
    }
    return render(request, 'core/home.html', {'categories': categories, 'stats': stats})


def about(request):
    return render(request, 'core/about.html')


def contact(request):
    return render(request, 'core/contact.html')


@login_required
def settings_page(request):
    """Site settings management page – admin only."""
    if request.user.user_type not in ['admin'] and not request.user.is_superuser:
        messages.error(request, _('You do not have permission to access site settings.'))
        return redirect('licenses:dashboard')

    site_settings = SiteSettings.get()

    if request.method == 'POST':
        form = SiteSettingsForm(request.POST, request.FILES, instance=site_settings)
        if form.is_valid():
            form.save()
            messages.success(request, _('Site settings saved successfully.'))
            return redirect('core:settings')
        else:
            messages.error(request, _('Please correct the errors below.'))
    else:
        form = SiteSettingsForm(instance=site_settings)

    return render(request, 'core/settings.html', {
        'form': form,
        'site_settings': site_settings,
    })
