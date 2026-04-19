from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import SiteSettings, Municipality, AdministrativePost, Suku

@admin.register(Municipality)
class MunicipalityAdmin(admin.ModelAdmin):
    list_display = ['code', 'name']
    search_fields = ['name', 'code']

@admin.register(AdministrativePost)
class AdministrativePostAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'municipality']
    list_filter = ['municipality']
    search_fields = ['name', 'code']

@admin.register(Suku)
class SukuAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'administrative_post']
    list_filter = ['administrative_post__municipality', 'administrative_post']
    search_fields = ['name', 'code']

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """
    Standard admin for SiteSettings. We use explicit super()
    to avoid any context proxy issues (super() objects) in Python 3.14.
    """
    fieldsets = (
        (_('Identity & Naming'), {
            'fields': (
                ('site_name', 'site_short_name'),
                'site_name_pt', 'site_name_tet',
                'institution_name', 'institution_name_pt', 'institution_name_tet',
                'tagline', 'tagline_pt', 'tagline_tet',
                'country_name'
            ),
        }),
        (_('Branding & UI'), {
            'fields': (
                ('logo', 'favicon'),
                ('primary_color', 'secondary_color', 'navbar_text_color'),
            ),
        }),
        (_('Global Contact'), {
            'fields': (
                'contact_email', 'contact_phone', 'contact_address',
                'office_hours', 'website',
                ('facebook_url', 'twitter_url')
            ),
        }),
        (_('Automated Notifications'), {
            'fields': (
                'from_email', 'email_signature',
                ('notify_staff_on_submit', 'notify_applicant_on_status_change'),
                ('notify_applicant_on_inspection', 'notify_applicant_on_license_issued'),
            ),
        }),
        (_('Geographical / Map Defaults'), {
            'fields': (('default_map_lat', 'default_map_lng'), 'default_map_zoom'),
        }),
        (_('System Content'), {
            'fields': ('homepage_intro', 'about_text', 'footer_text', 'terms_and_conditions'),
        }),
        (_('Legal & Certification'), {
            'fields': ('license_footer_text', 'license_verify_url'),
        }),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
