from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import Municipality, AdministrativePost, Suku


class User(AbstractUser):
    USER_TYPE_CHOICES = [
        ('applicant', _('Applicant')),
        ('staff', _('ANLA Staff')),
        ('inspector', _('Inspector')),
        ('admin', _('Administrator')),
    ]

    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPE_CHOICES,
        default='applicant',
        verbose_name=_('User Type'),
        db_index=True,
    )
    phone = models.CharField(max_length=20, blank=True, verbose_name=_('Phone'))
    address = models.TextField(blank=True, verbose_name=_('Address'))
    organization = models.CharField(max_length=200, blank=True, verbose_name=_('Organization / Company'))
    national_id = models.CharField(max_length=50, blank=True, verbose_name=_('National ID / Passport'))
    municipality = models.ForeignKey(
        Municipality, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name=_('Municipality')
    )
    administrative_post = models.ForeignKey(
        AdministrativePost, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name=_('Administrative Post')
    )
    suku = models.ForeignKey(
        Suku, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name=_('Suku')
    )
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True,
        verbose_name=_('Profile Picture'),
    )

    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')

    def is_applicant(self):
        return self.user_type == 'applicant'

    def is_staff_member(self):
        return self.user_type in ['staff', 'inspector', 'admin']

    def is_inspector(self):
        return self.user_type == 'inspector'

    def is_admin_user(self):
        return self.user_type == 'admin'

    def get_full_name_or_username(self):
        full_name = self.get_full_name()
        return full_name if full_name.strip() else self.username
