# Environmental License System — Comprehensive Enhancement Assessment
## Implementation Plan — Generated 2026-04-23 20:40

> Based on Timor-Leste's legal framework: **Decree-Law No. 5/2011** (Environmental Licensing), **DL 39/2022** (Amendments), **DL 41/2022** (ANLA Establishment), and **Ministerial Decisions 45–47/2017** (Evaluation Committee, EIA/EMP, Public Consultation).

---

## Executive Summary

The current ELS is a **solid operational foundation** with strong features: multi-language support (EN/PT/Tetum), GIS integration, audit trails, PDF generation, configurable license numbering, email notifications, and a well-structured workflow state machine. However, when evaluated against the actual Timor-Leste environmental licensing legal framework and real-world regulatory operations, **10 critical gaps** emerge that would need to be addressed for the system to function as a production-grade ANLA tool.

### Current Strengths ✅
| Feature | Status |
|---|---|
| Multi-language (EN/PT/Tetum) | ✅ Complete |
| Workflow state machine | ✅ Well-designed |
| Audit trail (ApplicationAuditLog) | ✅ Comprehensive |
| GIS/Map integration | ✅ Functional |
| PDF certificate generation | ✅ Professional |
| Email notification system | ✅ With logging |
| License revocation & renewal | ✅ Implemented |
| Configurable license numbering | ✅ Template-based |
| Role-based access (4 roles) | ✅ Functional |
| Document upload with validation | ✅ With file-type/size checks |

---

## Enhancement Areas (Ranked by Legal Criticality)

---

### 1. 🔴 Project Categorization & Screening Engine

**Legal Basis**: Decree-Law 5/2011, Annexes I & II; Ministerial Decision 46/2017

**Current State**: The system has `LicenseCategory` and `LicenseType` with a `risk_level` field (low/medium/high/very_high), but there is **no formal screening/categorization workflow** that maps to the legally mandated Category A / B / C classification.

**Gap**: Under Timor-Leste law, the *first* step in any environmental licensing process is **screening** — determining whether a project falls into Category A (full EIA required), Category B (simplified assessment), or Category C (minimal/exempt). This determination drives the *entire* downstream process.

**Proposed Enhancement**:

#### [NEW] `apps/licenses/models.py` — `ProjectScreening` model
- Add `EnvironmentalCategory` choices: `A`, `B`, `C`
- Add a `ProjectScreening` model linked to `LicenseApplication` that records:
  - `category_determination` (A/B/C)
  - `determination_date`
  - `determined_by` (FK to User)
  - `justification` (text — legal rationale for the category assignment)
  - `annex_reference` (which annex/section applies)
  - `requires_full_eia` (boolean, auto-set based on category)
  - `requires_public_consultation` (boolean, auto-set for Cat A)

#### [MODIFY] Workflow — Add `screening` status
```
draft → submitted → screening → under_review → ...
```
Staff must complete screening before review can proceed.

#### [NEW] Screening checklist UI
- Interactive form with project characteristics mapped to Annex I/II criteria
- Auto-suggests category based on project type, area, investment amount

---

### 2. 🔴 Public Consultation Module

**Legal Basis**: Decree-Law 5/2011, Art. 16–19; Ministerial Decision 47/2017

**Current State**: **Completely absent.** There is no mechanism for public consultation, public notice publication, or community feedback collection.

**Gap**: For Category A projects (and sometimes Category B), Timor-Leste law **mandates** public consultation. This includes:
- Publishing a public notice with project details
- A defined consultation period (typically 20–30 days)
- Recording and responding to public comments
- Including consultation results in the evaluation report

**Proposed Enhancement**:

#### [NEW] `apps/licenses/models.py` — Public Consultation models
```python
class PublicConsultation(Model):
    application = FK(LicenseApplication)
    notice_title = CharField(...)
    notice_description = TextField(...)  # Project summary for public
    consultation_start_date = DateField(...)
    consultation_end_date = DateField(...)
    venue = CharField(...)  # Physical location for in-person consultation
    status = CharField(choices=['planned','open','closed','report_submitted'])
    consultation_report = TextField(...)  # Summary of findings
    created_by = FK(User)

class PublicComment(Model):
    consultation = FK(PublicConsultation)
    commenter_name = CharField(...)
    commenter_organization = CharField(blank=True)
    commenter_contact = CharField(blank=True)
    comment_text = TextField(...)
    submitted_at = DateTimeField(auto_now_add=True)
    staff_response = TextField(blank=True)
    responded_by = FK(User, null=True)
    responded_at = DateTimeField(null=True)
```

#### [NEW] Public consultation portal page (no login required)
- Displays active consultations with project summaries
- Anonymous or identified comment submission form
- Staff can review, respond to, and summarize comments

#### [MODIFY] Workflow — Block approval without consultation
For Category A projects, the system should enforce that a consultation has been completed before approval is allowed.

---

### 3. 🔴 EIA & EMP Structured Document Management

**Legal Basis**: Decree-Law 5/2011, Art. 10–15; Ministerial Decision 46/2017

**Current State**: Documents are uploaded as generic files with a `document_type` dropdown. The EIA report is just one option among many (`eia_report`). There is **no structured EIA/EMP workflow** — no terms of reference, no scoping, no section tracking.

**Gap**: A real EIA process requires:
- **Terms of Reference (ToR)**: ANLA issues scoping terms defining what the EIA must cover
- **EIA Report structure**: Specific sections (baseline, impact prediction, alternatives, mitigation)
- **Environmental Management Plan (EMP)**: Separate document with construction/operation/closure phases
- **Version control**: EIA documents often go through review-revise-resubmit cycles

**Proposed Enhancement**:

#### [NEW] `EIATermsOfReference` model
- Issued by staff after screening
- Links to application
- Defines required study components
- Has a deadline for EIA submission

#### [MODIFY] `ApplicationDocument` — Add version tracking
```python
version = PositiveIntegerField(default=1)
supersedes = FK('self', null=True)  # Links to previous version
review_status = CharField(choices=['pending','accepted','revision_needed','rejected'])
reviewer_comment = TextField(blank=True)
```

#### [NEW] EIA Section Checklist
- Configurable checklist of required EIA sections per category
- Staff can mark each section as adequate/inadequate during review
- Drives completeness tracking

---

### 4. 🟡 Evaluation Committee Support

**Legal Basis**: Ministerial Decision 45/2017

**Current State**: Only a single `assigned_reviewer` is tracked. There is no concept of a multi-member evaluation committee.

**Gap**: Under Ministerial Decision 45/2017, an **Evaluation Committee** reviews EIA documents and makes recommendations. This committee typically includes members from multiple government agencies and technical experts.

**Proposed Enhancement**:

#### [NEW] `EvaluationCommittee` and `CommitteeMember` models
```python
class EvaluationCommittee(Model):
    application = FK(LicenseApplication)
    formed_date = DateField()
    recommendation = CharField(choices=['approve','reject','revise','pending'])
    recommendation_date = DateField(null=True)
    recommendation_report = TextField(blank=True)

class CommitteeMember(Model):
    committee = FK(EvaluationCommittee)
    member = FK(User, null=True)
    external_name = CharField(blank=True)  # For non-system members
    organization = CharField(...)
    role = CharField(choices=['chair','member','technical_expert','observer'])
    vote = CharField(choices=['approve','reject','abstain','pending'])
    comments = TextField(blank=True)
```

---

### 5. 🟡 Fee & Payment Management

**Legal Basis**: Government Decree on Licensing Fees (2025); "Polluter Pays" principle

**Current State**: `LicenseType.fee_amount` exists as a static field, but there is **no payment tracking, receipt generation, or payment verification workflow**.

**Gap**: The 2025 fee regulation establishes fees that vary by project category and licensing stage. ANLA needs to:
- Track payment status per application
- Generate payment invoices/receipts
- Block workflow progression until fees are paid
- Support different fee structures per category/stage

**Proposed Enhancement**:

#### [NEW] `apps/licenses/models.py` — Payment models
```python
class FeeSchedule(Model):
    """Configurable fee structure per category/stage."""
    license_type = FK(LicenseType)
    stage = CharField(choices=['application','screening','eia_review','license_issuance','renewal'])
    amount = DecimalField(max_digits=12, decimal_places=2)
    description = CharField(max_length=200)
    is_active = BooleanField(default=True)

class Payment(Model):
    application = FK(LicenseApplication)
    fee_schedule = FK(FeeSchedule, null=True)
    amount = DecimalField(...)
    payment_date = DateField()
    payment_method = CharField(choices=['bank_transfer','cash','check','online'])
    reference_number = CharField(...)
    receipt_number = CharField(unique=True)
    verified_by = FK(User, null=True)
    verified_at = DateTimeField(null=True)
    status = CharField(choices=['pending','verified','rejected'])
    notes = TextField(blank=True)
```

#### [MODIFY] Workflow — Add payment gates
- Submission requires application fee payment (or proof of payment)
- License issuance requires all outstanding fees cleared

---

### 6. 🟡 Post-License Compliance Monitoring

**Legal Basis**: Decree-Law 5/2011, Art. 20–24; ANLA supervision mandate

**Current State**: The system handles the lifecycle up to license issuance and has basic revocation/renewal, but there is **no compliance monitoring framework** after the license is issued.

**Gap**: Real environmental licensing requires ongoing monitoring:
- License holders must submit periodic compliance reports
- ANLA conducts periodic compliance inspections (distinct from pre-license inspections)
- Environmental monitoring data (water quality, air quality, noise levels, etc.)
- Corrective action tracking when violations are found
- License suspension (distinct from revocation) for non-compliance

**Proposed Enhancement**:

#### [NEW] `apps/compliance/` — New Django app
```python
class ComplianceReport(Model):
    """Periodic compliance report submitted by license holder."""
    license = FK(IssuedLicense)
    reporting_period_start = DateField()
    reporting_period_end = DateField()
    submitted_by = FK(User)
    submitted_at = DateTimeField(auto_now_add=True)
    status = CharField(choices=['submitted','under_review','accepted','requires_action'])
    emp_adherence_summary = TextField()
    incidents_reported = TextField(blank=True)

class ComplianceInspection(Model):
    """Post-license compliance inspection."""
    license = FK(IssuedLicense)
    inspector = FK(User)
    inspection_date = DateField()
    compliance_status = CharField(choices=['compliant','minor_violation','major_violation','critical'])
    findings = TextField()
    corrective_actions_required = TextField(blank=True)
    deadline_for_correction = DateField(null=True)
    follow_up_date = DateField(null=True)

class CorrectiveAction(Model):
    """Tracks required corrective actions and their resolution."""
    inspection = FK(ComplianceInspection)
    description = TextField()
    priority = CharField(choices=['low','medium','high','critical'])
    deadline = DateField()
    status = CharField(choices=['open','in_progress','completed','overdue','escalated'])
    resolution_notes = TextField(blank=True)
    resolved_at = DateTimeField(null=True)

class LicenseSuspension(Model):
    """Temporary suspension of a license (distinct from revocation)."""
    license = FK(IssuedLicense)
    suspended_by = FK(User)
    suspended_at = DateTimeField(auto_now_add=True)
    reason = TextField()
    conditions_for_reinstatement = TextField()
    reinstated_at = DateTimeField(null=True)
    reinstated_by = FK(User, null=True)
```

---

### 7. 🟡 Deadline & SLA Tracking Engine

**Legal Basis**: Decree-Law 5/2011 (processing timelines); Administrative procedure law

**Current State**: `LicenseType.processing_days` exists but is **never enforced or tracked**. There are no SLA alerts, overdue warnings, or deadline management.

**Gap**: Real government licensing systems must:
- Track statutory processing deadlines
- Alert staff when deadlines approach
- Report on SLA compliance rates
- Auto-escalate overdue applications
- Track time spent in each status

**Proposed Enhancement**:

#### [NEW] `apps/licenses/models.py` — `StatusTransitionLog`
```python
class StatusTransitionLog(Model):
    """Tracks exact time spent in each status for SLA reporting."""
    application = FK(LicenseApplication)
    status = CharField(max_length=30)
    entered_at = DateTimeField()
    exited_at = DateTimeField(null=True)
    duration_hours = FloatField(null=True)  # Computed on exit
```

#### [NEW] Management command: `check_deadlines`
- Runs daily via cron/scheduler
- Identifies applications approaching or past their processing deadline
- Sends alert emails to assigned reviewers and supervisors
- Flags overdue applications in the dashboard

#### [MODIFY] Staff dashboard
- Add "Overdue" and "Approaching Deadline" warning panels
- Color-code applications by SLA status (green/amber/red)

---

### 8. 🟢 Reporting & Analytics Dashboard

**Current State**: Basic count statistics on dashboards (`total`, `pending_review`, etc.). No historical trends, no exportable reports, no performance analytics.

**Gap**: ANLA management and government oversight require:
- Monthly/quarterly/annual processing statistics
- Average processing time per license type
- Geographic distribution analysis
- Staff workload distribution
- Revenue reports (fees collected)
- Compliance rate reports

**Proposed Enhancement**:

#### [NEW] `apps/licenses/views.py` — Reports views
- **Processing Performance**: Average days from submission to decision, by license type and time period
- **Geographic Distribution**: Applications per municipality, heatmap
- **Staff Workload**: Applications per reviewer, inspections per inspector
- **Revenue Report**: Fees due vs. collected (when payment module is added)
- **Compliance Dashboard**: Active licenses, upcoming expirations, compliance status

#### [NEW] CSV/Excel export for all report views

---

### 9. 🟢 Digital Signature & QR Verification

**Current State**: PDF has a placeholder signature area ("______ Authorized Signature") and a configurable `license_verify_url`, but **no actual verification mechanism** exists.

**Gap**: For a license to have legal validity in a digital system:
- Each license should have a unique verification code/QR code
- A public verification page should confirm license authenticity
- Ideally, digital signatures or at least hash-based integrity checks

**Proposed Enhancement**:

#### [MODIFY] `IssuedLicense` model
```python
verification_code = CharField(max_length=64, unique=True)  # UUID or hash
verification_url = property(...)  # Auto-generated URL
```

#### [NEW] Public verification view (no login required)
- Input license number or scan QR code
- Displays license status, holder, project, validity
- Shows "VALID" / "EXPIRED" / "REVOKED" badge

#### [MODIFY] License PDF
- Embed QR code linking to verification URL
- Include verification code in footer

---

### 10. 🟢 Application Amendment & Variation System

**Current State**: Applications can only be edited in `draft`, `under_review`, or `additional_info_required` status. There is no concept of formal amendments to an issued license.

**Gap**: In real-world operations:
- Project scope may change after license issuance (expansion, modification)
- License holders need to apply for **license amendments/variations**
- Material changes may trigger a new EIA review
- Non-material changes may be approved with simplified review

**Proposed Enhancement**:

#### [NEW] `LicenseAmendment` model
```python
class LicenseAmendment(Model):
    license = FK(IssuedLicense)
    amendment_type = CharField(choices=['minor_variation','major_variation','transfer','extension'])
    description = TextField()
    requested_by = FK(User)
    requested_at = DateTimeField(auto_now_add=True)
    status = CharField(choices=['submitted','under_review','approved','rejected'])
    requires_new_eia = BooleanField(default=False)
    reviewed_by = FK(User, null=True)
    decision_date = DateField(null=True)
    conditions = TextField(blank=True)
```

---

## Implementation Priority Matrix

| # | Enhancement | Legal Criticality | Effort | Recommended Phase |
|---|---|---|---|---|
| 1 | Project Categorization & Screening | 🔴 **Critical** | Medium | Phase 1 |
| 2 | Public Consultation Module | 🔴 **Critical** | High | Phase 1 |
| 3 | EIA/EMP Document Management | 🔴 **Critical** | High | Phase 1 |
| 5 | Fee & Payment Management | 🟡 **Important** | Medium | Phase 2 |
| 4 | Evaluation Committee | 🟡 **Important** | Medium | Phase 2 |
| 6 | Compliance Monitoring | 🟡 **Important** | High | Phase 2 |
| 7 | Deadline & SLA Tracking | 🟡 **Important** | Low | Phase 2 |
| 9 | Digital Signature & QR Verification | 🟢 **Nice-to-have** | Low | Phase 3 |
| 8 | Reporting & Analytics | 🟢 **Nice-to-have** | Medium | Phase 3 |
| 10 | Amendment & Variation System | 🟢 **Nice-to-have** | Medium | Phase 3 |

---

## Additional Quick Wins (Code-Level)

These are smaller improvements that don't require new models but would improve the system:

| Issue | Current | Fix |
|---|---|---|
| `can_be_edited()` allows edit during `under_review` | Applicants shouldn't edit during review | Restrict to `draft` and `additional_info_required` only |
| No CSRF protection on AJAX geography endpoints | `get_posts()` and `get_sukus()` lack auth | Add `@login_required` or rate limiting |
| `applications_geojson` references `is_staff` (undefined) | Line 798 calls `is_staff()` instead of `is_staff_member()` | Fix function name reference |
| No file virus scanning | Uploads only check extension/size | Integrate ClamAV or similar |
| Thread-based email sending | Uses `threading.Thread(daemon=True)` | Migrate to Celery for reliability |
| SQLite in production | `db_els_fixed.sqlite3` | Migrate to PostgreSQL for concurrency |
| Insecure default `SECRET_KEY` | Hardcoded fallback in settings | Remove fallback, require env variable |
| No rate limiting | Login/registration/API endpoints | Add `django-ratelimit` |
| No session timeout | Sessions don't expire | Add `SESSION_COOKIE_AGE` setting |

---

## Verification Plan

### Phase 1 Verification
1. Run `python manage.py makemigrations` — confirm all new models generate clean migrations
2. Run `python manage.py migrate` — confirm migrations apply without errors
3. Run `python manage.py check --deploy` — confirm deployment checks pass
4. Test screening workflow: create application → submit → staff performs screening → proceeds to review
5. Test public consultation: create consultation → submit public comment → staff responds
6. Test EIA workflow: issue ToR → applicant uploads EIA → staff reviews sections

### Phase 2 Verification
1. Test fee management: configure fee schedule → record payment → verify workflow gates
2. Test evaluation committee: form committee → members vote → recommendation recorded
3. Test compliance module: submit compliance report → schedule compliance inspection → track corrective actions
4. Test SLA tracking: confirm overdue applications are flagged and alerts are sent

### Phase 3 Verification
1. Test QR verification: issue license → scan QR → verify on public page
2. Test reports: generate processing performance, geographic, and workload reports
3. Test amendments: request amendment → review → approve/reject

---

*Implementation Plan generated by Antigravity for the Environmental License System — v4.2*
*Legal framework references: DL 5/2011, DL 39/2022, DL 41/2022, MD 45-47/2017*
