from django.db import migrations

from apps.accounts.permissions import (
    PERMISSION_MATRIX, ROLE_GROUP_NAMES, ROLE_DEFAULT_CAPS, cap_codename, CAP_LABELS,
)

ROLE_DESCRIPTIONS = {
    'applicant': 'Self-service applicants who submit and track their own applications.',
    'staff': 'Operational staff who screen, review and process applications.',
    'inspector': 'Field inspectors who conduct site visits and file reports.',
    'director': 'Competent authority who formally approves, rejects and issues licenses.',
    'admin': 'System administrator: settings, users, roles and configuration.',
}


def seed_rbac(apps, schema_editor):
    ContentType = apps.get_model('contenttypes', 'ContentType')
    Permission = apps.get_model('auth', 'Permission')
    Group = apps.get_model('auth', 'Group')
    GroupProfile = apps.get_model('accounts', 'GroupProfile')
    User = apps.get_model('accounts', 'User')

    # 1. Content type that owns the capability permissions
    ct, _ = ContentType.objects.get_or_create(app_label='accounts', model='globalpermissions')

    # 2. Capability permissions (codename 'cap_<key>')
    perm_by_key = {}
    for _group, caps in PERMISSION_MATRIX:
        for key, label, _roles in caps:
            perm, _created = Permission.objects.get_or_create(
                codename=cap_codename(key),
                content_type=ct,
                defaults={'name': str(label)},
            )
            perm_by_key[key] = perm

    # 3. System role groups + profiles + default permission assignment
    group_by_role = {}
    for role, gname in ROLE_GROUP_NAMES.items():
        group, _ = Group.objects.get_or_create(name=gname)
        group_by_role[role] = group
        group.permissions.set([perm_by_key[k] for k in ROLE_DEFAULT_CAPS.get(role, set()) if k in perm_by_key])
        GroupProfile.objects.get_or_create(
            group=group,
            defaults={'is_system': True, 'description': ROLE_DESCRIPTIONS.get(role, '')},
        )

    # 4. Backfill existing users into the group matching their user_type
    for user in User.objects.all():
        group = group_by_role.get(user.user_type)
        if group:
            user.groups.add(group)


def unseed_rbac(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name__in=list(ROLE_GROUP_NAMES.values())).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0002_globalpermissions_alter_user_user_type_groupprofile'),
        ('auth', '0012_alter_user_first_name_max_length'),
        ('contenttypes', '0002_remove_content_type_name'),
    ]

    operations = [
        migrations.RunPython(seed_rbac, unseed_rbac),
    ]
