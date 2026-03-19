from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import SiteSettings


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        (_('General'), {
            'fields': (
                'site_name', 'site_name_pt', 'site_name_tet',
                'site_short_name', 'country_name', 'government_name',
                'tagline', 'tagline_pt', 'tagline_tet',
                'homepage_intro',
            ),
        }),
        (_('Branding & Appearance'), {
            'fields': (
                'logo', 'favicon',
                'primary_color', 'secondary_color', 'navbar_text_color',
            ),
        }),
        (_('Contact Information'), {
            'fields': (
                'contact_email', 'contact_phone', 'contact_address',
                'office_hours', 'website', 'facebook_url', 'twitter_url',
            ),
        }),
        (_('Email Notifications'), {
            'fields': (
                'from_email', 'email_signature',
                'notify_staff_on_submit',
                'notify_applicant_on_status_change',
                'notify_applicant_on_inspection',
                'notify_applicant_on_license_issued',
            ),
        }),
        (_('Map Defaults'), {
            'fields': ('default_map_lat', 'default_map_lng', 'default_map_zoom'),
        }),
        (_('Content'), {
            'fields': ('about_text', 'footer_text', 'terms_and_conditions'),
            'classes': ('collapse',),
        }),
        (_('PDF / License'), {
            'fields': ('license_footer_text', 'license_verify_url'),
        }),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
