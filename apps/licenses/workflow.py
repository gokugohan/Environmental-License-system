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
    'public_consultation': [
        'conclude_consultation', 'request_info', 'comment',
    ],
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
    'public_consultation': _('Please ensure the consultation period has legally concluded before taking a final decision.'),
    'payment_required': _('Regulatory Block: This application requires an administrative fee. Technical review cannot proceed until the payment is verified by the Finance/Admin department (Decree-Law 5/2011).'),
}


def can_transition(application, decision: str) -> bool:
    """Return True if the given review decision is allowed for the current application status."""
    allowed = get_allowed_decisions(application)
    return decision in allowed


def get_allowed_decisions(application) -> list:
    """Return the list of allowed review decisions for the current status."""
    current_status = application.status
    decisions = ALLOWED_DECISIONS.get(current_status, []).copy()

    # LEGAL GATE: Enforce Decree-Law 5/2011 Payment Verification
    # The administrative process only officially begins after payment is verified.
    # We exclude 'approved' status here because that status handles its own issuance gate.
    if application.license_type.fee_amount > 0 and current_status not in ['draft', 'approved', 'license_issued', 'rejected']:
        from django.db.models import Sum
        verified_paid = application.payments.filter(status='verified').aggregate(total=Sum('amount'))['total'] or 0
        if verified_paid < application.license_type.fee_amount:
            # Only allow internal comments until financial compliance is met
            return ['comment']

    # Enforce strict linear progression: No downstream actions without screening
    has_screening = hasattr(application, 'screening') and application.screening is not None
    
    if current_status not in ['draft', 'submitted'] and not has_screening:
        # If we somehow bypassed screening, only allow screening or comments
        return ['begin_screening', 'comment']
    
    # Even in 'screening' or 'under_review' status, block final calls if screening record is missing
    if current_status in ['screening', 'under_review', 'additional_info_required']:
        if not has_screening:
            # Must complete the Screening Form first. 
            # If already in 'screening' status, don't show the transition again in dropdown
            if current_status == 'screening':
                return ['comment']
            return ['begin_screening', 'comment']

    return decisions


def get_blocked_message(application) -> str:
    """Return a human-readable explanation of why a transition is blocked."""
    current_status = application.status
    
    # Check for payment block specifically
    if application.license_type.fee_amount > 0 and current_status not in ['draft', 'approved', 'license_issued', 'rejected']:
        from django.db.models import Sum
        verified_paid = application.payments.filter(status='verified').aggregate(total=Sum('amount'))['total'] or 0
        if verified_paid < application.license_type.fee_amount:
            return BLOCKED_MESSAGES.get('payment_required')

    return BLOCKED_MESSAGES.get(
        current_status,
        _('This action is not permitted in the current application state (%(status)s).')
        % {'status': current_status},
    )
