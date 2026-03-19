from django.db import models
from django.utils.translation import gettext_lazy as _


class SiteSettings(models.Model):
    """Singleton model for full system customization."""

    # ── General ──────────────────────────────────────────────────────────────
    site_name = models.CharField(
        max_length=200, default='Environmental Licensing System',
        verbose_name=_('Site Name (English)'),
    )
    site_name_pt = models.CharField(
        max_length=200, blank=True, default='Sistema de Licenciamento Ambiental',
        verbose_name=_('Site Name (Portuguese)'),
    )
    site_name_tet = models.CharField(
        max_length=200, blank=True, default='Sistema Lisensamentu Ambiental',
        verbose_name=_('Site Name (Tetum)'),
    )
    site_short_name = models.CharField(
        max_length=50, default='ELS',
        verbose_name=_('Short Name / Acronym'),
        help_text=_('Shown in navbar and email subject lines'),
    )
    tagline = models.CharField(
        max_length=300, blank=True,
        default='Environmental Protection for Sustainable Development',
        verbose_name=_('Tagline (English)'),
    )
    tagline_pt = models.CharField(max_length=300, blank=True, verbose_name=_('Tagline (Portuguese)'))
    tagline_tet = models.CharField(max_length=300, blank=True, verbose_name=_('Tagline (Tetum)'))

    country_name = models.CharField(
        max_length=100, default='Timor-Leste',
        verbose_name=_('Country Name'),
    )
    government_name = models.CharField(
        max_length=200, blank=True, default='Government of Timor-Leste',
        verbose_name=_('Government / Ministry Name'),
    )

    # ── Branding ─────────────────────────────────────────────────────────────
    logo = models.ImageField(
        upload_to='settings/', blank=True, null=True,
        verbose_name=_('Logo'),
        help_text=_('Displayed in navbar and PDF exports. Recommended: PNG, 200×60px'),
    )
    favicon = models.ImageField(
        upload_to='settings/', blank=True, null=True,
        verbose_name=_('Favicon'),
        help_text=_('Browser tab icon. Recommended: PNG, 32×32px'),
    )
    primary_color = models.CharField(
        max_length=7, default='#1b5e20',
        verbose_name=_('Primary Color'),
        help_text=_('Hex color code, e.g. #1b5e20'),
    )
    secondary_color = models.CharField(
        max_length=7, default='#f9a825',
        verbose_name=_('Secondary / Accent Color'),
        help_text=_('Hex color code, e.g. #f9a825'),
    )
    navbar_text_color = models.CharField(
        max_length=7, default='#ffffff',
        verbose_name=_('Navbar Text Color'),
    )

    # ── Contact ───────────────────────────────────────────────────────────────
    contact_email = models.EmailField(blank=True, default='info@example.gov', verbose_name=_('Contact Email'))
    contact_phone = models.CharField(max_length=50, blank=True, verbose_name=_('Contact Phone'))
    contact_address = models.TextField(blank=True, verbose_name=_('Office Address'))
    office_hours = models.CharField(
        max_length=200, blank=True,
        default='Monday–Friday: 8:00 AM – 5:00 PM',
        verbose_name=_('Office Hours'),
    )
    website = models.URLField(blank=True, verbose_name=_('Website URL'))
    facebook_url = models.URLField(blank=True, verbose_name=_('Facebook URL'))
    twitter_url = models.URLField(blank=True, verbose_name=_('Twitter / X URL'))

    # ── Email Notifications ───────────────────────────────────────────────────
    from_email = models.EmailField(
        blank=True, default='noreply@example.gov',
        verbose_name=_('From Email Address'),
        help_text=_('Sender address for all system emails'),
    )
    email_signature = models.TextField(
        blank=True,
        default='This is an automated message. Please do not reply to this email.',
        verbose_name=_('Email Signature / Footer'),
    )
    notify_staff_on_submit = models.BooleanField(
        default=True,
        verbose_name=_('Notify Staff on New Application'),
    )
    notify_applicant_on_status_change = models.BooleanField(
        default=True,
        verbose_name=_('Notify Applicant on Status Change'),
    )
    notify_applicant_on_inspection = models.BooleanField(
        default=True,
        verbose_name=_('Notify Applicant & Inspector on Inspection Scheduled'),
    )
    notify_applicant_on_license_issued = models.BooleanField(
        default=True,
        verbose_name=_('Notify Applicant when License is Issued'),
    )

    # ── Map Defaults ──────────────────────────────────────────────────────────
    default_map_lat = models.DecimalField(
        max_digits=9, decimal_places=6, default=-8.874217,
        verbose_name=_('Default Map Latitude'),
        help_text=_('Center point for the map. Default: Dili, Timor-Leste'),
    )
    default_map_lng = models.DecimalField(
        max_digits=9, decimal_places=6, default=125.727539,
        verbose_name=_('Default Map Longitude'),
    )
    default_map_zoom = models.IntegerField(
        default=9,
        verbose_name=_('Default Map Zoom Level'),
        help_text=_('1 = world view, 18 = street level'),
    )

    # ── Content ───────────────────────────────────────────────────────────────
    about_text = models.TextField(blank=True, verbose_name=_('About Page Text'))
    footer_text = models.TextField(blank=True, verbose_name=_('Footer Text'))
    homepage_intro = models.TextField(
        blank=True,
        default='Apply for environmental licenses online, track your application status, and receive your license digitally.',
        verbose_name=_('Homepage Introduction Text'),
    )
    terms_and_conditions = models.TextField(blank=True, verbose_name=_('Terms and Conditions'))

    # ── PDF / License ─────────────────────────────────────────────────────────
    license_footer_text = models.TextField(
        blank=True,
        default='This license is issued by official government authority. Falsification is a criminal offence.',
        verbose_name=_('License PDF Footer Text'),
    )
    license_verify_url = models.URLField(blank=True, verbose_name=_('License Verification URL'))

    class Meta:
        verbose_name = _('Site Settings')
        verbose_name_plural = _('Site Settings')

    def __str__(self):
        return f'{self.site_name} – Settings'

    def save(self, *args, **kwargs):
        self.pk = 1  # Singleton: always save as record 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass  # Prevent deletion of the singleton

    @classmethod
    def get(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def get_site_name(self, lang='en'):
        if lang == 'pt' and self.site_name_pt:
            return self.site_name_pt
        if lang == 'tet' and self.site_name_tet:
            return self.site_name_tet
        return self.site_name

    def get_tagline(self, lang='en'):
        if lang == 'pt' and self.tagline_pt:
            return self.tagline_pt
        if lang == 'tet' and self.tagline_tet:
            return self.tagline_tet
        return self.tagline
