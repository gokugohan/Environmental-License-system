"""Keep each user's primary role-Group in sync with their `user_type`.

The five system roles map to five auth Groups. When a user is saved, we ensure
they belong to the Group matching their user_type and drop the OTHER four system
role-groups. Custom (non-system) groups and per-user permission overrides are
left untouched, so extra capabilities granted in the Roles/Users UI persist.
"""
from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User
from .permissions import ROLE_GROUP_NAMES


@receiver(post_save, sender=User)
def sync_user_role_group(sender, instance, **kwargs):
    target_name = ROLE_GROUP_NAMES.get(instance.user_type)
    if not target_name:
        return

    system_group_names = set(ROLE_GROUP_NAMES.values())
    current_system = instance.groups.filter(name__in=system_group_names)

    # Already correct? (exactly the target system group)
    if current_system.count() == 1 and current_system.first().name == target_name:
        return

    # Remove any other system role-groups, then add the correct one.
    to_remove = list(current_system.exclude(name=target_name))
    if to_remove:
        instance.groups.remove(*to_remove)

    target = Group.objects.filter(name=target_name).first()
    if target and not instance.groups.filter(pk=target.pk).exists():
        instance.groups.add(target)
