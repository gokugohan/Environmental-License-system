"""
End-to-end workflow test for the Environmental License System.

Steps exercised:
  1. Applicant creates application (draft)
  2. Applicant uploads a document
  3. Applicant submits the application
  4. Staff records payment
  5. Admin verifies payment
  6. Staff submits review: begin_screening → redirected to screening form
  7. Staff completes project screening (Category C)
  8. Staff schedules inspection
  9. Staff submits inspection report
 10. Director approves application
 11. Director issues license
 12. Verification of final state

Run with:
    venv/Scripts/python.exe workflow_test.py
"""
import os
import sys
import django
from io import BytesIO

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(__file__))
# Set stdout to UTF-8 so Unicode symbols render on Windows
sys.stdout.reconfigure(encoding='utf-8')
django.setup()

# Allow the test client's default host
from django.conf import settings as django_settings
if 'testserver' not in django_settings.ALLOWED_HOSTS:
    django_settings.ALLOWED_HOSTS.append('testserver')

from django.test import Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from apps.accounts.models import User
from apps.licenses.models import (
    LicenseApplication, LicenseType, ApplicationDocument,
    ApplicationReview, Inspection, IssuedLicense, Payment,
    ApplicationAuditLog,
)

# ── helpers ──────────────────────────────────────────────────────────────────

PASS = '\033[92m✓\033[0m'
FAIL = '\033[91m✗\033[0m'
INFO = '\033[94m·\033[0m'

def check(label, condition, detail=''):
    tag = PASS if condition else FAIL
    line = f'  {tag}  {label}'
    if detail:
        line += f'  ({detail})'
    print(line)
    if not condition:
        raise AssertionError(f'FAILED: {label}')

def step(title):
    print(f'\n\033[1m{title}\033[0m')

def login(client, username):
    user = User.objects.get(username=username)
    client.force_login(user)
    return user

def follow(client, response):
    """Follow a chain of redirects and return the final response."""
    while response.status_code in (301, 302):
        response = client.get(response['Location'], follow=False)
    return response

def fake_pdf(name='test_document.pdf'):
    content = b'%PDF-1.4 fake pdf for testing'
    return SimpleUploadedFile(name, content, content_type='application/pdf')

# ── setup ────────────────────────────────────────────────────────────────────

client = Client(enforce_csrf_checks=False)

# Pick a license type with a fee so we test the payment gate too
license_type = LicenseType.objects.get(name='Standard Construction Permit')
print(f'\n{INFO}  Using license type: {license_type.name}  (fee=${license_type.fee_amount})')

inspector_user = User.objects.get(username='inspector01')
today = timezone.now().date()

# ════════════════════════════════════════════════════════════════════════════
# STEP 1 — Applicant creates application
# ════════════════════════════════════════════════════════════════════════════
step('Step 1: Applicant creates application (draft)')

applicant = login(client, 'applicant01')
resp = client.post('/licenses/apply/', {
    'license_type': license_type.pk,
    'project_name': 'Test Construction Project',
    'project_description': 'A test construction project for workflow validation.',
    'project_location': 'Dili, Timor-Leste',
    'contact_person': 'Test Applicant',
    'contact_email': 'applicant@company.com',
    'contact_phone': '+670 7777 8888',
})
check('POST /licenses/apply/ redirects', resp.status_code == 302)

# Extract the new application pk from the redirect
app_pk = int(resp['Location'].rstrip('/').split('/')[-1])
application = LicenseApplication.objects.get(pk=app_pk)
check('Application created with status=draft', application.status == 'draft',
      f'app#{app_pk} {application.application_number}')

# ════════════════════════════════════════════════════════════════════════════
# STEP 2 — Applicant uploads a document
# ════════════════════════════════════════════════════════════════════════════
step('Step 2: Applicant uploads a document')

resp = client.post(f'/licenses/applications/{app_pk}/', {
    'upload_document': '1',
    'document_type': 'project_proposal',
    'title': 'Test Project Proposal',
    'file': fake_pdf(),
})
check('Document upload redirects', resp.status_code == 302)

# Verify document exists in DB
doc_count = ApplicationDocument.objects.filter(application=application).count()
check('Document record created', doc_count >= 1, f'{doc_count} document(s)')

# ════════════════════════════════════════════════════════════════════════════
# STEP 3 — Applicant submits the application
# ════════════════════════════════════════════════════════════════════════════
step('Step 3: Applicant submits application')

resp = client.post(f'/licenses/applications/{app_pk}/submit/')
check('Submit redirects', resp.status_code == 302)

application.refresh_from_db()
check('Status → submitted', application.status == 'submitted',
      f'actual: {application.status}')
check('submitted_at set', application.submitted_at is not None)

# ════════════════════════════════════════════════════════════════════════════
# STEP 4 — Staff records payment
# ════════════════════════════════════════════════════════════════════════════
step('Step 4: Staff records payment')

staff = login(client, 'staff01')
resp = client.post(f'/licenses/applications/{app_pk}/payment/', {
    'amount': str(license_type.fee_amount),
    'payment_date': str(today),
    'payment_method': 'bank_transfer',
    'reference_number': 'REF-TEST-001',
    'notes': 'Payment recorded during workflow test',
})
check('Record payment redirects', resp.status_code == 302)

payment = Payment.objects.filter(application=application).first()
check('Payment record created', payment is not None)
check('Payment status=pending', payment.status == 'pending',
      f'actual: {payment.status}')
check('Payment amount correct', payment.amount == license_type.fee_amount,
      f'${payment.amount} == ${license_type.fee_amount}')

# ════════════════════════════════════════════════════════════════════════════
# STEP 5 — Admin verifies payment
# ════════════════════════════════════════════════════════════════════════════
step('Step 5: Admin verifies payment')

login(client, 'admin')
resp = client.post(f'/licenses/payments/{payment.pk}/verify/', {'action': 'verify'})
check('Verify payment redirects', resp.status_code == 302)

payment.refresh_from_db()
check('Payment status=verified', payment.status == 'verified',
      f'actual: {payment.status}')

# ════════════════════════════════════════════════════════════════════════════
# STEP 6 — Staff submits review: begin_screening
# ════════════════════════════════════════════════════════════════════════════
step('Step 6: Staff review → begin_screening')

staff = login(client, 'staff01')
resp = client.post(f'/licenses/applications/{app_pk}/review/', {
    'decision': 'begin_screening',
    'comments': 'Initiating environmental screening per Decree-Law 5/2011.',
    'is_visible_to_applicant': True,
})
check('Review POST redirects', resp.status_code == 302)

application.refresh_from_db()
check('Status → screening', application.status == 'screening',
      f'actual: {application.status}')

review = ApplicationReview.objects.filter(application=application).order_by('-reviewed_at').first()
check('Review record created', review is not None)
check('Review decision=begin_screening', review.decision == 'begin_screening')

# ════════════════════════════════════════════════════════════════════════════
# STEP 7 — Staff completes project screening (Category C)
# ════════════════════════════════════════════════════════════════════════════
step('Step 7: Staff completes project screening (Category C)')

resp = client.post(f'/licenses/applications/{app_pk}/screening/', {
    'category': 'C',
    'justification': 'Small-scale construction with minimal environmental impact.',
    'annex_reference': 'Annex III, Decree-Law 5/2011',
})
check('Screening POST redirects', resp.status_code == 302)

from apps.licenses.models import ProjectScreening
screening = ProjectScreening.objects.filter(application=application).first()
check('Screening record created', screening is not None)
check('Screening category=C', screening.category == 'C', f'actual: {screening.category}')

# ════════════════════════════════════════════════════════════════════════════
# STEP 8 — Staff schedules inspection (date = today so report can be filed)
# ════════════════════════════════════════════════════════════════════════════
step('Step 8: Staff schedules inspection')

resp = client.post(f'/licenses/applications/{app_pk}/schedule-inspection/', {
    'inspector': inspector_user.pk,
    'scheduled_date': str(today),
    'scheduled_time': '09:00',
    'location_notes': 'Construction site at Dili.',
})
check('Schedule inspection redirects', resp.status_code == 302)

application.refresh_from_db()
check('Status → inspection_scheduled', application.status == 'inspection_scheduled',
      f'actual: {application.status}')

inspection = Inspection.objects.filter(application=application).first()
check('Inspection record created', inspection is not None)
check('Inspection status=scheduled', inspection.status == 'scheduled')
check('can_submit_report is True', inspection.can_submit_report,
      f'scheduled_date={inspection.scheduled_date}, today={today}')

# ════════════════════════════════════════════════════════════════════════════
# STEP 9 — Staff submits inspection report
# ════════════════════════════════════════════════════════════════════════════
step('Step 9: Staff submits inspection report')

resp = client.post(f'/licenses/inspections/{inspection.pk}/report/', {
    'outcome': 'pass',
    'report': 'Site inspection completed. All construction standards met.',
    'findings': 'No significant environmental issues found.',
    'recommendations': 'Proceed with license issuance.',
})
check('Inspection report POST redirects', resp.status_code == 302)

inspection.refresh_from_db()
application.refresh_from_db()
check('Inspection status=completed', inspection.status == 'completed',
      f'actual: {inspection.status}')
check('Status → inspection_completed', application.status == 'inspection_completed',
      f'actual: {application.status}')

# ════════════════════════════════════════════════════════════════════════════
# STEP 10 — Director approves application
# ════════════════════════════════════════════════════════════════════════════
step('Step 10: Director approves application')

login(client, 'director01')
resp = client.post(f'/licenses/applications/{app_pk}/review/', {
    'decision': 'approve',
    'comments': 'Application approved following successful inspection.',
    'is_visible_to_applicant': True,
})
check('Approve POST redirects', resp.status_code == 302)

application.refresh_from_db()
check('Status → approved', application.status == 'approved',
      f'actual: {application.status}')

# ════════════════════════════════════════════════════════════════════════════
# STEP 11 — Director issues license
# ════════════════════════════════════════════════════════════════════════════
step('Step 11: Director issues license')

import datetime
expiry = today + datetime.timedelta(days=365)
resp = client.post(f'/licenses/applications/{app_pk}/issue-license/', {
    'issued_date': str(today),
    'expiry_date': str(expiry),
    'conditions': 'Standard conditions apply per Decree-Law 5/2011.',
})
check('Issue license POST redirects', resp.status_code == 302)

application.refresh_from_db()
check('Status → license_issued', application.status == 'license_issued',
      f'actual: {application.status}')

issued = IssuedLicense.objects.filter(application=application).first()
check('IssuedLicense record created', issued is not None)
check('License number generated', bool(issued.license_number),
      f'number: {issued.license_number}')
check('Expiry date set correctly', issued.expiry_date == expiry)

# ════════════════════════════════════════════════════════════════════════════
# STEP 12 — Audit trail check
# ════════════════════════════════════════════════════════════════════════════
step('Step 12: Audit trail verification')

audit_actions = list(
    ApplicationAuditLog.objects.filter(application=application)
    .values_list('action', flat=True)
    .order_by('timestamp')
)
print(f'  {INFO}  Audit trail: {audit_actions}')

expected_actions = {'created', 'document_uploaded', 'submitted',
                    'payment_recorded', 'payment_verified',
                    'review_added', 'inspection_scheduled',
                    'inspection_completed', 'license_issued'}
recorded = set(audit_actions)
missing = expected_actions - recorded
check('All key audit actions recorded', not missing,
      f'missing: {missing}' if missing else 'complete')

# ════════════════════════════════════════════════════════════════════════════
# SUMMARY
# ════════════════════════════════════════════════════════════════════════════
print(f'\n\033[1m{"═"*60}\033[0m')
print(f'\033[92m  All steps passed.\033[0m')
print(f'  Application : {application.application_number}')
print(f'  License     : {issued.license_number}')
print(f'  Issued to   : {application.applicant}')
print(f'  Expires     : {issued.expiry_date}')
print(f'  Audit entries: {ApplicationAuditLog.objects.filter(application=application).count()}')
print(f'\033[1m{"═"*60}\033[0m\n')

# Clean up test data so this script can be re-run
issued.delete()
inspection.delete()
screening.delete()
ApplicationReview.objects.filter(application=application).delete()
payment.delete()
ApplicationDocument.objects.filter(application=application).delete()
application.delete()
print(f'  {INFO}  Test data cleaned up.\n')
