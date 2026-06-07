from django.db import migrations

from apps.accounts.permissions import (
    PERMISSION_MATRIX, ROLE_GROUP_NAMES, ROLE_DEFAULT_CAPS, cap_codename,
)


def seed(apps, schema_editor):
    """Create any new capability permissions and additively grant each system
    role-group its default capabilities (does not remove existing assignments)."""
    ContentType = apps.get_model('contenttypes', 'ContentType')
    Permission = apps.get_model('auth', 'Permission')
    Group = apps.get_model('auth', 'Group')

    ct, _ = ContentType.objects.get_or_create(app_label='accounts', model='globalpermissions')

    perm_by_key = {}
    for _group, caps in PERMISSION_MATRIX:
        for key, label, _roles in caps:
            perm, _created = Permission.objects.get_or_create(
                codename=cap_codename(key), content_type=ct,
                defaults={'name': str(label)},
            )
            perm_by_key[key] = perm

    for role, gname in ROLE_GROUP_NAMES.items():
        group = Group.objects.filter(name=gname).first()
        if not group:
            continue
        defaults = [perm_by_key[k] for k in ROLE_DEFAULT_CAPS.get(role, set()) if k in perm_by_key]
        if defaults:
            group.permissions.add(*defaults)   # additive


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0004_alter_globalpermissions_options'),
        ('auth', '0012_alter_user_first_name_max_length'),
        ('contenttypes', '0002_remove_content_type_name'),
    ]

    operations = [
        migrations.RunPython(seed, noop),
    ]
