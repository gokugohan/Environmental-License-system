"""
Workflow state machine for LicenseApplication status transitions.

Enhanced per Decree-Law 5/2011 to include:
  - Screening phase (mandatory categorization A/B/C)
  - Public consultation phase (mandatory for Category A)

Usage:
    from .workflow import can_transition, get_allowed_decisions

    if not can_transition(application.status, review.decision):
        # block the transition
"""
from django.utils.translation import gettext_lazy as _

# Maps current application status → list of review decisions that are legally allowed.
# 'comment' is always allowed (internal notes, never changes status).
ALLOWED_DECISIONS = {
    'draft': [],  # applicant hasn't submitted yet — no staff action
    'submitted': [
        'begin_screening', 'comment',
    ],
    'screening': [
        'request_info', 'schedule_inspection', 'approve', 'reject',
        'begin_consultation', 'comment',
    ],
    'under_review': [
        'request_info', 'schedule_inspection', 'approve', 'reject',
        'begin_consultation', 'comment',
    ],
    'additional_info_required': [
        'request_info', 'schedule_inspection', 'approve', 'reject',
        'begin_consultation', 'comment',
    ],
    'public_consultation': ['comment'],
    'inspection_scheduled': ['comment'],
    'inspection_completed': [
        'approve', 'reject', 'request_info', 'comment',
    ],
    'approved': ['issue_license', 'comment'],
    # Terminal states — only internal comments allowed
    'rejected': ['comment'],
    'license_issued': ['comment'],
}

# Human-readable rejection reasons for each blocked transition
BLOCKED_MESSAGES = {
    'draft': _('This application has not been submitted yet.'),
    'rejected': _('This application has already been rejected. Only internal comments are allowed.'),
    'license_issued': _('A license has already been issued. Only internal comments are allowed.'),
    'inspection_scheduled': _('Wait for the inspection to be completed before taking further action.'),
    'public_consultation': _('Wait for the public consultation period to conclude before taking further action.'),
}


def can_transition(current_status: str, decision: str) -> bool:
    """Return True if the given review decision is allowed for the current application status."""
    return decision in ALLOWED_DECISIONS.get(current_status, [])


def get_allowed_decisions(current_status: str) -> list:
    """Return the list of allowed review decisions for the current status."""
    return ALLOWED_DECISIONS.get(current_status, [])


def get_blocked_message(current_status: str) -> str:
    """Return a human-readable explanation of why a transition is blocked."""
    return BLOCKED_MESSAGES.get(
        current_status,
        _('This action is not permitted in the current application state (%(status)s).')
        % {'status': current_status},
    )
