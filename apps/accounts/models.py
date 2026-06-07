from django.contrib.auth.models import AbstractUser, Group
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import Municipality, AdministrativePost, Suku
from apps.accounts.permissions import PERMISSION_MATRIX, cap_codename


class User(AbstractUser):
    USER_TYPE_CHOICES = [
        ('applicant', _('Applicant')),
        ('staff', _('Staff')),
        ('inspector', _('Inspector')),
        ('director', _('Director / Approver')),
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
        return self.user_type in ['staff', 'inspector', 'director', 'admin']

    def is_inspector(self):
        return self.user_type == 'inspector'

    def is_director(self):
        return self.user_type == 'director'

    def is_admin_user(self):
        return self.user_type == 'admin'

    def can_approve(self):
        """Director-level authority required for formal approve/reject/issue decisions."""
        return self.user_type == 'director' or self.is_superuser

    def get_full_name_or_username(self):
        full_name = self.get_full_name()
        return full_name if full_name.strip() else self.username


class GlobalPermissions(models.Model):
    """Permission-holder for app-wide RBAC capabilities.

    No database table (managed = False); it exists only so Django registers the
    capability rows in auth_permission (codename 'cap_<key>'), which Groups and
    users are then granted. The canonical list lives in accounts/permissions.py.
    """
    class Meta:
        managed = False
        default_permissions = ()
        permissions = [
            (cap_codename(key), str(label))
            for _group, caps in PERMISSION_MATRIX
            for key, label, _roles in caps
        ]


class GroupProfile(models.Model):
    """Extra metadata for an auth Group (role): description + system-role flag."""
    group = models.OneToOneField(
        Group, on_delete=models.CASCADE, related_name='profile',
        verbose_name=_('Group'),
    )
    description = models.CharField(max_length=255, blank=True, verbose_name=_('Description'))
    is_system = models.BooleanField(
        default=False, verbose_name=_('System Role'),
        help_text=_('System roles map to user types and cannot be deleted.'),
    )

    class Meta:
        verbose_name = _('Group Profile')
        verbose_name_plural = _('Group Profiles')

    def __str__(self):
        return f'{self.group.name} profile'
