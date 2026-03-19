from django.shortcuts import render
from django.utils.translation import gettext_lazy as _
from apps.licenses.models import LicenseCategory, LicenseType, LicenseApplication, IssuedLicense


def home(request):
    categories = LicenseCategory.objects.filter(is_active=True).prefetch_related('types')
    stats = {
        'total_applications': LicenseApplication.objects.count(),
        'issued_licenses': IssuedLicense.objects.filter(is_active=True).count(),
        'license_types': LicenseType.objects.filter(is_active=True).count(),
        'categories': categories.count(),
    }
    return render(request, 'core/home.html', {
        'categories': categories,
        'stats': stats,
    })


def about(request):
    return render(request, 'core/about.html')


def contact(request):
    return render(request, 'core/contact.html')
