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
    tagline_pt = models.CharField(max_length=300, blank=True, verbose_name=_('Tagline (Portuguese)'), default='')
    tagline_tet = models.CharField(max_length=300, blank=True, verbose_name=_('Tagline (Tetum)'), default='')

    country_name = models.CharField(
        max_length=100, default='Timor-Leste',
        verbose_name=_('Country Name'),
    )
    institution_name = models.CharField(
        max_length=200, blank=True, default='',
        verbose_name=_('Institution Name (English)'),
    )
    institution_name_pt = models.CharField(
        max_length=200, blank=True, default='',
        verbose_name=_('Institution Name (Portuguese)'),
    )
    institution_name_tet = models.CharField(
        max_length=200, blank=True, default='',
        verbose_name=_('Institution Name (Tetum)'),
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
    hero_image = models.ImageField(
        upload_to='settings/', blank=True, null=True,
        verbose_name=_('Hero Background Image'),
        help_text=_('Homepage hero banner background. Recommended: wide image, ~1600×600px.'),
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

    # ── Registration Window ───────────────────────────────────────────────────
    registration_enabled = models.BooleanField(
        default=True,
        verbose_name=_('Registration Enabled'),
        help_text=_('Global toggle to enable/disable new user registration.'),
    )
    registration_start_date = models.DateTimeField(
        blank=True, null=True,
        verbose_name=_('Registration Start Date'),
        help_text=_('Optional: If set, registration will only be available on or after this date.'),
    )
    registration_end_date = models.DateTimeField(
        blank=True, null=True,
        verbose_name=_('Registration End Date'),
        help_text=_('Optional: If set, registration will only be available on or before this date.'),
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
        verbose_name=_('Homepage Introduction Text (English)'),
    )
    homepage_intro_pt = models.TextField(blank=True, verbose_name=_('Homepage Introduction Text (Portuguese)'), default='')
    homepage_intro_tet = models.TextField(blank=True, verbose_name=_('Homepage Introduction Text (Tetum)'), default='')

    meta_description = models.TextField(
        blank=True,
        verbose_name=_('Meta Description (English)'),
        help_text=_('Summarize the portal for search engines.')
    )
    meta_description_pt = models.TextField(blank=True, verbose_name=_('Meta Description (Portuguese)'))
    meta_description_tet = models.TextField(blank=True, verbose_name=_('Meta Description (Tetum)'))

    meta_keywords = models.CharField(
        max_length=500, blank=True,
        verbose_name=_('Meta Keywords (English)'),
        help_text=_('Comma-separated keywords.')
    )
    meta_keywords_pt = models.CharField(max_length=500, blank=True, verbose_name=_('Meta Keywords (Portuguese)'))
    meta_keywords_tet = models.CharField(max_length=500, blank=True, verbose_name=_('Meta Keywords (Tetum)'))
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
        super(SiteSettings, self).save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass  # Prevent deletion of the singleton

    @classmethod
    def get(cls):
        """Safer singleton access."""
        obj = cls.objects.filter(pk=1).first()
        if not obj:
            # Create a default instance if it doesn't exist
            obj = cls(pk=1)
            obj.save()
        return obj

    @property
    def name(self):
        from django.utils.translation import get_language
        return self.get_site_name(get_language())

    @property
    def short_name(self):
        return self.site_short_name

    @property
    def slogan(self):
        from django.utils.translation import get_language
        return self.get_tagline(get_language())

    @property
    def institution(self):
        from django.utils.translation import get_language
        lang = get_language()
        if lang == 'pt' and self.institution_name_pt:
            return self.institution_name_pt
        if lang == 'tet' and self.institution_name_tet:
            return self.institution_name_tet
        return self.institution_name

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

    @property
    def localized_intro(self):
        from django.utils.translation import get_language
        lang = get_language()
        if lang == 'pt' and self.homepage_intro_pt:
            return self.homepage_intro_pt
        if lang == 'tet' and self.homepage_intro_tet:
            return self.homepage_intro_tet
        return self.homepage_intro

    @property
    def localized_meta_description(self):
        from django.utils.translation import get_language
        lang = get_language()
        if lang == 'pt' and self.meta_description_pt:
            return self.meta_description_pt
        if lang == 'tet' and self.meta_description_tet:
            return self.meta_description_tet
        return self.meta_description

    @property
    def localized_meta_keywords(self):
        from django.utils.translation import get_language
        lang = get_language()
        if lang == 'pt' and self.meta_keywords_pt:
            return self.meta_keywords_pt
        if lang == 'tet' and self.meta_keywords_tet:
            return self.meta_keywords_tet
        return self.meta_keywords


class Municipality(models.Model):
    name = models.CharField(max_length=100, verbose_name=_('Name'))
    code = models.CharField(max_length=100, unique=True, verbose_name=_('Code'))

    class Meta:
        verbose_name = _('Municipality')
        verbose_name_plural = _('Municipalities')
        ordering = ['name']

    def __str__(self):
        return self.name


class AdministrativePost(models.Model):
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name='posts', verbose_name=_('Municipality'))
    name = models.CharField(max_length=100, verbose_name=_('Name'))
    code = models.CharField(max_length=100, unique=True, verbose_name=_('Code'))

    class Meta:
        verbose_name = _('Administrative Post')
        verbose_name_plural = _('Administrative Posts')
        ordering = ['municipality', 'name']

    def __str__(self):
        return f'{self.name} ({self.municipality.name})'


class Suku(models.Model):
    administrative_post = models.ForeignKey(AdministrativePost, on_delete=models.CASCADE, related_name='sukus', verbose_name=_('Administrative Post'))
    name = models.CharField(max_length=100, verbose_name=_('Name'))
    code = models.CharField(max_length=100, unique=True, verbose_name=_('Code'))

    class Meta:
        verbose_name = _('Suku')
        verbose_name_plural = _('Sukus')
        ordering = ['administrative_post', 'name']

    def __str__(self):
        return f'{self.name} ({self.administrative_post.name})'
