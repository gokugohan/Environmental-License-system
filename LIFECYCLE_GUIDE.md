# Environmental Licensing System (ELS) — Lifecycle & User Manual
## Institutional Guide to Timor-Leste's Regulatory Workflow

This manual provides a detailed walkthrough of the Environmental Licensing Lifecycle as implemented in the ELS, aligned with **Decree-Law No. 5/2011** and related Ministerial Decisions.

---

## 🔄 The Regulatory Lifecycle at a Glance

The system follows a strictly linear progression governed by legal requirements. An application must pass through specific "gates" before moving to the next stage.

```mermaid
stateDiagram-v2
    [*] --> Draft : Application Created
    Draft --> Submitted : Applicant Uploads Docs & Submits
    
    state "Phase 1: Legal Categorization" as P1 {
        Submitted --> Screening : Staff Categorization (A/B/C)
        Screening --> Public_Consultation : If Required (MD 47/2017)
        Screening --> EIA_ToR_Issuance : If Category A/B
    }
    
    state "Phase 2: Technical Assessment" as P2 {
        Public_Consultation --> Under_Review : Conclude Consultation
        Under_Review --> Inspection_Scheduled : Field Verification
        Inspection_Scheduled --> Inspection_Completed : Report Filed
    }
    
    state "Phase 3: Final Determination" as P3 {
        Inspection_Completed --> Approved
        Inspection_Completed --> Rejected
        Approved --> Payment_Pending : Fee Calculation
        Payment_Pending --> License_Issued : Payment Verified
    }
    
    License_Issued --> [*]
    Rejected --> [*]
---

## 📈 Tracking Progress: The Workflow Stepper

The system includes a visual **Progress Stepper** at the top of every application dossier. This stepper indicates the real-time stage of the project:

1.  **Submission**: (Green = Submitted | Blue = Draft)
2.  **Screening**: (Green = Categorized | Blue = Categorization in Progress)
3.  **Assessment**: (Green = Review Done | Blue = Consultation/EIA Ongoing)
4.  **Inspection**: (Green = Report Filed | Blue = Scheduled)
5.  **Finalization**: (Green = License Issued | Blue = Approved/Denied)

> [!IMPORTANT]
> **Strict Sequential Gate**: Step 2 (Screening) is a mandatory gate. The system **hides all downstream buttons** (Inspection, Consultation, EIA) until the Screening record is officially saved by staff.


---

## 👤 For Applicants (Proponents)

### 1. Project Initiation (Draft)
- **Action**: Fill in project details, GPS coordinates, and estimated investment.
- **Documents**: You MUST upload a Project Proposal and Location Map at minimum.
- **Editability**: You can edit all fields while in `Draft` status.

### 2. Submission
- **Action**: Once ready, click **"Submit Application"**.
- **Constraint**: The dossier becomes **locked** for editing. You can only view it until staff requests more information.

### 3. Responding to Feedback
- **Status**: `Additional Information Required`.
- **Action**: If staff finds gaps, the dossier unlocks. You can update details, upload new documents, and post a **Reply** in the feedback thread.
- **Re-submission**: Click **"Resubmit Application"** to return the dossier to staff review.

### 4. Fee Payment
- **Action**: Once the project is approved in principle, you will be notified of the required fee.
- **Verification**: Pay at the designated bank/office and ensure staff records your receipt in the system.

---

## 🛡️ For ANLA Staff & Administrators

> [!CAUTION]
> **Sequential Enforcement**: You cannot schedule inspections or open consultations until Step 1 (Screening) is completed. If you don't see these buttons, check if the project has been categorized yet.

### 1. Environmental Screening (Phase 1)
- **Gate**: This is the **prerequisite** for all technical work.
- **Trigger**: Application reaches `Submitted` status.
- **Action**: Click **"Screen Project"**.
- **Decision Matrix**:
    - **Category A**: High impact. Requires full EIA, Public Consultation, and Evaluation Committee.
    - **Category B**: Moderate impact. Requires EMP and potential consultation.
    - **Category C**: Minimal impact. Basic environmental management required.
- **Effect**: Unlocks downstream assessment tools and moves the Progress Stepper to Step 2.

### 2. Public Consultation (MD 47/2017)
- **Action**: Click **"Open Consultation"**.
- **Setup**: Define start/end dates and upload the Public Notice.
- **Concluding**: Once the consultation period is over, use the **Review** button and select **"Conclude Consultation & Resume Review"** to move the dossier back to `Under Review`.
- **Constraint**: Final decisions (Approve/Reject) are **blocked** during this phase to ensure all public comments are technically considered before a determination is made.
- **Public Visibility**: The project appears on the public portal for community comments.

### 3. EIA Terms of Reference (MD 46/2017)
- **Action**: Click **"Issue EIA ToR"**.
- **Setup**: Define the scope of the study and set a submission deadline for the proponent.
- **Effect**: Generates a scoped requirement that the applicant must meet.

### 4. Site Inspection
- **Action**: Click **"Schedule Inspection"**.
- **Workflow**: Assign an Inspector and date. The inspector then files a digital report through their dashboard.
- **Outcome**: The report becomes a permanent part of the dossier.

### 5. Payment Recording
- **Action**: Click **"Record Payment"**.
- **Data**: Enter Amount, Receipt Number, and Date.
- **Validation**: System generates an internal payment record associated with the application.

### 6. License Issuance
- **Trigger**: `Approved` status + Payment Verified.
- **Action**: Click **"Issue License"**.
- **Security**: The system auto-generates a unique **Verification Code** and QR-ready UUID for the official certificate.

---

## 🌐 Public Functions (No Login Required)

### License Verification
- **URL**: `/verify/`
- **Method**: Enter the License Number or the Verification Code found on the certificate.
- **Result**: Displays the real-time validity status (Active, Expired, Revoked) and project details.

### Community Participation
- **URL**: `/consultations/`
- **Method**: Browse projects currently in the consultation phase.
- **Action**: Submit formal comments or concerns. These are automatically routed to the assigned reviewer.

---

## 📋 Status Dictionary

| Status | Who can act? | What does it mean? |
|--------|--------------|-------------------|
| `Draft` | Applicant | Preparation phase. |
| `Submitted` | Staff | Waiting for Screening. |
| `Screening` | Staff | Categorization in progress. |
| `Additional Info Required` | Applicant | Feedback loop active. |
| `Public Consultation` | Public / Staff | Open for community input. |
| `Under Review` | Staff | Technical assessment in progress. |
| `Inspection Scheduled` | Inspector | Field visit planned. |
| `Inspection Completed` | Staff | Report ready for final decision. |
| `Approved` | Staff | Approved, awaiting payment/issuance. |
| `Rejected` | N/A | Application denied. |
| `License Issued` | N/A | Certificate is active. |

---

## 📜 Regulatory Compliance Summary

| Requirement | Legal Basis | Implementation |
|-------------|-------------|----------------|
| **Screening** | DL 5/2011, Art. 12 | `ProjectScreening` Model |
| **Consultation** | MD 47/2017 | `PublicConsultation` Portal |
| **EIA Scoping** | MD 46/2017 | `EIATermsOfReference` Engine |
| **Evaluation** | MD 45/2017 | `EvaluationCommittee` Module |
| **Verification** | Digital Gov Law | UUID/QR Verification System |

---
*Manual Version 5.0 — Generated by Antigravity AI*
