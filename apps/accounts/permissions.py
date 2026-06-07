"""
Canonical Role → Permission matrix for the Environmental Licensing System.

THIS FILE IS THE SINGLE SOURCE OF TRUTH for "who can do what".

  * Enforcement helpers (is_staff_member / is_workflow_user / can_approve and the
    per-view `user_has(...)` checks) derive their role sets from here.
  * The "Role Permissions Matrix" shown on the Users settings page is rendered
    from here too.

To change a permission, edit the role set on the relevant capability below — the
enforced behaviour and the on-screen matrix both update automatically.

Notes:
  * Django superusers implicitly have every capability.
  * Roles come from accounts.User.USER_TYPE_CHOICES:
    applicant, staff, inspector, director, admin.
"""
from django.utils.translation import gettext_lazy as _

ROLES_ORDER = ['applicant', 'staff', 'inspector', 'director', 'admin']

# (group label, [(capability key, label, {roles that have it}), ...])
# Derived from the actual gated actions in apps/licenses/views.py & apps/core/views.py.
PERMISSION_MATRIX = [
    (_("Applications"), [
        ("submit_application", _("Create & submit own applications"), {"applicant"}),
        ("view_all", _("View all applications (staff dossiers)"), {"staff", "inspector", "director", "admin"}),
        ("view_map", _("View the spatial map"), {"staff", "inspector", "director", "admin"}),
    ]),
    (_("Screening & Review"), [
        ("screening", _("Run environmental screening (A/B/C)"), {"staff", "inspector", "director"}),
        ("request_info", _("Request additional information"), {"staff", "inspector", "director"}),
        ("eia_tor", _("Issue EIA Terms of Reference"), {"staff", "inspector", "director"}),
        ("consultation", _("Open public consultation"), {"staff", "inspector", "director"}),
        ("conclude_consultation", _("Conclude public consultation"), {"staff", "inspector", "director"}),
        ("schedule_inspection", _("Schedule / reschedule inspections"), {"staff", "inspector", "director"}),
        ("file_report", _("File inspection reports"), {"inspector", "director"}),
    ]),
    (_("Decisions & Licensing"), [
        ("approve_reject", _("Approve or reject applications"), {"director"}),
        ("issue_license", _("Issue licenses"), {"director"}),
        ("renew_license", _("Renew licenses"), {"director"}),
        ("revoke_license", _("Revoke licenses"), {"director"}),
        ("record_payment", _("Record fee payments"), {"staff", "inspector", "director"}),
        ("verify_payment", _("Verify / reject payment receipts"), {"admin"}),
    ]),
    (_("Administration"), [
        ("analytics", _("View analytics & reports"), {"staff", "inspector", "director", "admin"}),
        ("manage_users", _("Manage user accounts"), {"admin"}),
        ("manage_roles", _("Manage roles & permissions"), {"admin"}),
        ("configure_site", _("Configure site settings"), {"admin"}),
        ("manage_license_types", _("Manage license categories & types"), {"admin"}),
        ("manage_geography", _("Manage geography data"), {"admin"}),
        ("manage_number_formats", _("Manage license number formats"), {"admin"}),
        ("django_admin", _("Access the Django admin panel"), {"admin"}),
    ]),
]

# Maps a staff-review decision to the capability it requires ('comment' is open to all reviewers).
DECISION_CAP = {
    'begin_screening': 'screening',
    'request_info': 'request_info',
    'begin_consultation': 'consultation',
    'conclude_consultation': 'conclude_consultation',
    'schedule_inspection': 'schedule_inspection',
    'approve': 'approve_reject',
    'reject': 'approve_reject',
    'issue_license': 'issue_license',
    'comment': None,
}

# Flattened capability -> roles lookup (DEFAULTS used only to seed Groups)
_CAP_ROLES = {key: roles for _group, caps in PERMISSION_MATRIX for key, _label, roles in caps}
CAP_LABELS = {key: label for _group, caps in PERMISSION_MATRIX for key, label, _roles in caps}
ALL_CAP_KEYS = [key for _group, caps in PERMISSION_MATRIX for key, _label, _roles in caps]

# Default role -> set(capability keys), derived from the matrix (seed source).
ROLE_DEFAULT_CAPS = {
    role: {key for key, roles in _CAP_ROLES.items() if role in roles}
    for role in ROLES_ORDER
}

# user_type -> Django Group name (the 5 system roles)
ROLE_GROUP_NAMES = {
    'applicant': 'Applicant',
    'staff': 'Staff',
    'inspector': 'Inspector',
    'director': 'Director',
    'admin': 'Admin',
}

# Capabilities that make someone an operational "workflow" user (gates the Review screen).
WORKFLOW_CAPS = {
    'screening', 'request_info', 'eia_tor', 'consultation', 'conclude_consultation',
    'schedule_inspection', 'file_report', 'record_payment',
}

CAP_PREFIX = 'cap_'
PERM_APP_LABEL = 'accounts'


def cap_codename(key):
    """capability key -> Django permission codename."""
    return CAP_PREFIX + key


def cap_perm(key):
    """capability key -> full permission string 'accounts.cap_<key>'."""
    return f'{PERM_APP_LABEL}.{CAP_PREFIX}{key}'


def role_has_default(role, capability):
    """Default matrix membership — used ONLY for seeding groups, not enforcement."""
    return role in _CAP_ROLES.get(capability, set())


def user_has(user, capability):
    """Enforcement check: True if the user holds the capability.

    Backed by Django's permission system, so it honors role-Group membership,
    any extra Groups, per-user permission overrides, and superuser.
    """
    if not getattr(user, 'is_authenticated', False):
        return False
    if user.is_superuser:
        return True
    return user.has_perm(cap_perm(capability))
