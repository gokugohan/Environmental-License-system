# Environmental License Management System (ELMS)
## Complete User Manual
### ELMS — Environmental License Management System, Timor-Leste

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Getting Started](#2-getting-started)
   - 2.1 [Accessing the Portal](#21-accessing-the-portal)
   - 2.2 [Language Selection](#22-language-selection)
   - 2.3 [Creating an Account](#23-creating-an-account)
   - 2.4 [Logging In](#24-logging-in)
   - 2.5 [Managing Your Profile](#25-managing-your-profile)
3. [Public Features (No Login Required)](#3-public-features-no-login-required)
   - 3.1 [Home Page — Regulatory Pathway Finder](#31-home-page--regulatory-pathway-finder)
   - 3.2 [Public Consultations](#32-public-consultations)
   - 3.3 [License Verification](#33-license-verification)
4. [Applicant Guide](#4-applicant-guide)
   - 4.1 [Applicant Dashboard](#41-applicant-dashboard)
   - 4.2 [Starting a New Application](#42-starting-a-new-application)
   - 4.3 [Uploading Documents](#43-uploading-documents)
   - 4.4 [Submitting the Application](#44-submitting-the-application)
   - 4.5 [Tracking Your Application](#45-tracking-your-application)
   - 4.6 [Responding to Feedback](#46-responding-to-feedback)
   - 4.7 [Resubmitting an Application](#47-resubmitting-an-application)
   - 4.8 [Payments](#48-payments)
   - 4.9 [Your Issued Licenses](#49-your-issued-licenses)
   - 4.10 [My Documents](#410-my-documents)
5. [Staff Guide](#5-staff-guide)
   - 5.1 [Staff Dashboard](#51-staff-dashboard)
   - 5.2 [Searching and Filtering Applications](#52-searching-and-filtering-applications)
   - 5.3 [Reviewing an Application](#53-reviewing-an-application)
   - 5.4 [Environmental Screening](#54-environmental-screening)
   - 5.5 [EIA Terms of Reference](#55-eia-terms-of-reference)
   - 5.6 [Public Consultation](#56-public-consultation)
   - 5.7 [Recording Payments](#57-recording-payments)
   - 5.8 [Scheduling Inspections](#58-scheduling-inspections)
   - 5.9 [Issuing a License](#59-issuing-a-license)
   - 5.10 [Renewing a License](#510-renewing-a-license)
   - 5.11 [Revoking a License](#511-revoking-a-license)
   - 5.12 [Spatial Map](#512-spatial-map)
   - 5.13 [Analytics Dashboard](#513-analytics-dashboard)
6. [Inspector Guide](#6-inspector-guide)
   - 6.1 [Submitting an Inspection Report](#61-submitting-an-inspection-report)
   - 6.2 [Rescheduling an Inspection](#62-rescheduling-an-inspection)
7. [Admin Guide](#7-admin-guide)
   - 7.1 [User Management](#71-user-management)
   - 7.2 [Geography Management](#72-geography-management)
   - 7.3 [Verifying Payments](#73-verifying-payments)
   - 7.4 [Site Settings](#74-site-settings)
   - 7.5 [License Number Format Templates](#75-license-number-format-templates)
   - 7.6 [Django Admin Panel](#76-django-admin-panel)
8. [Reference](#8-reference)
   - 8.1 [Application Status Descriptions](#81-application-status-descriptions)
   - 8.2 [Environmental Screening Categories](#82-environmental-screening-categories)
   - 8.3 [Document Types](#83-document-types)
   - 8.4 [User Roles Summary](#84-user-roles-summary)
   - 8.5 [Complete Workflow Diagram](#85-complete-workflow-diagram)

---

## 1. System Overview

The **Environmental License Management System (ELMS)** is the official digital portal of the Republic of Timor-Leste for applying for, reviewing, and issuing environmental licenses under **Decree-Law 5/2011**.

The system supports the full licensing lifecycle:

- **Applicants** (businesses, individuals, organizations) submit applications, upload documents, respond to feedback, and receive their official license certificates.
- **Staff and Inspectors** (system officers) review applications, conduct environmental screening, schedule site inspections, verify payments, and issue licenses.
- **Administrators** configure the system, manage users, and control geography and branding settings.
- **The general public** can search for applicable license types, participate in public consultations, and verify the authenticity of any issued license — all without creating an account.

The portal is available in **English**, **Portuguese (Português)**, and **Tetum (Tetun)**.

---

## 2. Getting Started

### 2.1 Accessing the Portal

Open your web browser and navigate to the ELS portal URL provided by your ELMS administrator. The public **Home Page** is displayed immediately without any login.

### 2.2 Language Selection

The language switcher is located in the **top bar** of every page. Click **English**, **Português**, or **Tetun** to switch the entire portal interface to your preferred language. Your selection is remembered for the session.

### 2.3 Creating an Account

> **Note:** Self-registration creates an **inactive** account. You must wait for an ELMS administrator to activate your account before you can log in.

1. From the home page, click **Get Started** (top-right) or **Start New Application**.
2. You are redirected to the **Registration** page. Fill in the form:

   | Field | Required | Notes |
   |---|---|---|
   | First Name | Yes | |
   | Last Name | Yes | |
   | Username | Yes | Letters, numbers, and `@/./+/-/_` only. No spaces. |
   | Email Address | Yes | Used for system notifications |
   | Phone Number | No | Recommended for contact purposes |
   | National ID / Passport | No | |
   | Organization / Company | No | Enter your employer or company name |
   | Municipality | No | Select your district |
   | Address | No | |
   | Password | Yes | Minimum 8 characters; must not be entirely numeric |
   | Confirm Password | Yes | Must match the password above |

3. Click **Create Account**.
4. A confirmation page appears. Contact ELMS to request activation, or wait for a notification email.

### 2.4 Logging In

1. Click **Login** in the top navigation bar.
2. Enter your **Username or Email Address** and **Password**.
3. Click **Sign In**.

On success, you are redirected to your **Dashboard**. If login fails, check that your account has been activated by an administrator.

> **Forgot your password?** Contact your ELMS system administrator to have it reset.

### 2.5 Managing Your Profile

1. Click your **username** in the top-right corner → **My Profile**.
2. Edit any of the following fields: First Name, Last Name, Email, Phone, National ID, Municipality, Organization/Company, Address, Profile Picture.
3. Click **Save Changes**.

---

## 3. Public Features (No Login Required)

### 3.1 Home Page — Regulatory Pathway Finder

The home page provides a **Regulatory Pathway Finder** to help you identify which license type applies to your project before you register.

**How to use it:**

1. In the **Sector** panel, click the tile that matches your industry:
   - Agriculture & Forestry
   - Building & Construction
   - Environmental Impact Assessment
   - Industrial & Manufacturing
   - Mining & Extraction
   - Tourism & Hospitality
   - Waste Management
   - Water & Aquatic Resources

2. Select the **project scale**:
   - **Standard Operation** — routine or small-scale activities
   - **Major Project** — large-scale or high-impact activities

3. The **Regulatory Ledger** table below updates to show all applicable license types with:
   - Sector code badge
   - License name
   - Risk Classification (Low / Medium / High / Very High)
   - Processing time (days)
   - Administrative fee (USD)
   - **Proceed** button

4. Click **Proceed** on the target license type. If you are not logged in, you are redirected to Login or Register first. If you are already logged in, you go directly to the application form with that license type pre-selected.

You can also type in the **search box** above the table to filter license types by keyword.

### 3.2 Public Consultations

ELMS publishes public notices for projects that require community consultation (typically Category A and B projects).

**To view open consultations:**

1. Click **Public Consultations** from the footer, or navigate to `/licenses/consultations/`.
2. A list of all consultations is shown — each card displays the project title, consultation period, venue, and current status (Open / Closed).
3. Click **View & Comment** on any entry to open the consultation detail page.

**To submit a public comment:**

1. Open any consultation with status **Open**.
2. Scroll to the **Submit Your Comment** form at the bottom.
3. Fill in:
   - **Your Name** (required)
   - **Organization** (optional)
   - **Contact Information** (optional — email or phone for follow-up)
   - **Comment** (required — describe your concern, support, or questions)
4. Click **Submit Comment**.

Your comment is recorded and visible to staff. If staff post a response, it appears below your comment.

> Comments can only be submitted while the consultation status is **Open**. After the consultation closes, the comment period ends.

### 3.3 License Verification

Any person, institution, or business partner can verify whether an environmental license is genuine and currently valid.

1. Navigate to **Verify License** (footer link or `/licenses/verify/`).
2. Enter the **License Number** (e.g., `ELS-CON-STD-2026-0003`) or the **Verification Code** printed on the license certificate.
3. Click **Verify License**.

The system returns one of the following results:

| Result | Meaning |
|---|---|
| **VALID LICENSE** (green) | The license exists, belongs to the stated holder, and has not expired or been revoked |
| **EXPIRED** (yellow) | The license existed but its validity period has ended |
| **REVOKED** (red) | The license was formally cancelled by ELMS |
| **Not Found** | No license matches the entered number or code |

A valid result also displays full license details: holder name, project name, license type, issue date, expiry date, and issuing officer.

---

## 4. Applicant Guide

### 4.1 Applicant Dashboard

After logging in, applicants are taken to the **Applicant Control Center** (Dashboard).

The top section shows six summary counters:

| Counter | Meaning |
|---|---|
| Total Applications | All applications you have ever created |
| Drafts | Saved but not yet submitted |
| Under Review | Submitted and being processed by ELMS |
| Approved | Applications that have received formal approval |
| Declined | Applications that were rejected |
| Active Licenses | Currently valid issued licenses |

Below the counters is the **Application Ledger** — a table listing all your applications with columns for Reference Number, Project Name, License Type (sector code badge), Workflow Status badge, Submission Date, and a **Details** button.

At the bottom is the **License Vault** — a panel showing all your issued licenses with their license number, status badge (Active / Expiring Soon / Expired / Revoked), expiry date, and Download / Print buttons.

### 4.2 Starting a New Application

**Method A — From the Navigation Bar:**
1. Click **New Application** in the top navigation menu.
2. The application form opens with no license type pre-selected.

**Method B — From the Regulatory Pathway Finder:**
1. Use the home page Pathway Finder (Section 3.1) to find your license type.
2. Click **Proceed** — the form opens with the correct license type already selected.

**Filling in the Application Form:**

The form has three sections:

---

**Section 1 — Project Classification**

| Field | Required | Notes |
|---|---|---|
| Regulatory License Type | Yes | Select from the dropdown. Licenses are grouped by category (e.g., "Building & Construction > Standard Construction Permit"). The dropdown shows the license code and fee. |

---

**Section 2 — Geo-Spatial & Project Data**

| Field | Required | Notes |
|---|---|---|
| Official Project Name | Yes | The formal name of the project or activity |
| Technical Description | Yes | Describe the nature, scope, and purpose of the project |
| Municipality | No | Select your district from the dropdown |
| Administrative Post | No | Appears after selecting a Municipality |
| Suku / Village | No | Appears after selecting an Administrative Post |
| Site Location Description | No | Describe the site address or landmarks |
| GPS Coordinates (Map) | No | Click anywhere on the embedded map to drop a pin. Latitude and Longitude fields auto-fill. You can also type coordinates directly. |
| Project Area (Hectares) | No | Total site area |
| Estimated Investment (USD) | No | Approximate total project cost |
| Expected Workforce | No | Number of workers during operation |
| Project Start Date | No | |
| Project End Date | No | |

---

**Section 3 — Proponent Entity Data**

| Field | Required | Notes |
|---|---|---|
| Company / Proponent Name | No | Legal name of the applicant entity |
| Registration Number | No | Business or NGO registration number |
| Authorized Contact Person | No | Full name of the responsible contact |
| Contact Phone | No | |
| Official Email | No | For correspondence about this application |
| Environmental Impact Summary | No | Brief description of potential environmental effects |
| Mitigation Measures | No | How you plan to reduce or manage environmental impacts |
| Applicant Notes | No | Any additional information for ELMS |

---

3. Click **Initialize Dossier** to save the application as a **Draft**. You are redirected to the Application Detail page.

> The application is saved immediately as a Draft. You can return to edit it at any time before submitting.

### 4.3 Uploading Documents

A minimum of **one document** is required before you can submit an application. Documents must be uploaded while the application is in **Draft** or **Additional Information Required** status.

**To upload a document:**

1. Open the application detail page (click **Details** from the Dashboard).
2. Scroll to the **Documents** panel.
3. Click **Upload Document** (or the upload section is visible directly on the page).
4. Fill in the form:

   | Field | Required | Notes |
   |---|---|---|
   | Document Type | Yes | Select from the list (see Section 8.3) |
   | Title | Yes | A descriptive name for this file |
   | File | Yes | Maximum 20 MB. Allowed formats: PDF, DOC, DOCX, XLS, XLSX, JPG, PNG, ZIP, KML, and others. |
   | Notes | No | Any clarification about this document |

5. Click **Upload Document**.

The document appears in the Documents panel with its type, title, file size, upload date, and a **Download** link. A **Delete** button is available while the application is still editable.

> Upload all documents required by ELMS for your specific license type. Refer to the license type description for a checklist of required documents.

### 4.4 Submitting the Application

Once all required documents are uploaded and the application details are complete:

1. From the application detail page, click **Submit Application**.
2. Confirm the action in the dialog that appears.
3. The application status changes from **Draft** to **Submitted**.
4. staff receive an email notification (if configured).
5. You receive a confirmation message on screen.

> Once submitted, you can no longer edit the application or add/remove documents unless ELMS requests additional information.

### 4.5 Tracking Your Application

**Understanding the Progress Stepper:**

Every application detail page displays a **5-Step Stepper** at the top:

```
[1] Submission  →  [2] Screening  →  [3] Assessment  →  [4] Inspection  →  [5] Finalization
```

The active step is highlighted. Steps already completed are marked with a tick.

**Application Status Badges:**

The current status is shown as a colored badge next to the application number. See Section 8.1 for a full description of each status.

**Reviews and Feedback Thread:**

The right-side panel shows a chronological thread of all staff reviews. Each entry shows:
- The reviewing officer's name
- The date and time
- The decision taken
- The comments (if marked visible to applicant)

You can click **Reply** on any visible feedback to send a response to ELMS.

**Sidebar Information Cards:**

The application detail sidebar shows:
- **Screening Result** — Environmental category assigned (A, B, or C) with justification
- **EIA Terms of Reference** — Scope and submission deadline (if issued)
- **Payment Status** — Required fee, amount paid, verification status
- **Public Consultations** — Any open or closed consultation linked to this application
- **Assigned Reviewer** — The ELMS officer currently handling the application
- **Audit Trail** — A full chronological log of every action taken on this application

### 4.6 Responding to Feedback

When ELMS requires more information, the application status changes to **Additional Information Required** and you receive an email notification.

1. Open the application detail page.
2. A yellow banner appears: *"ELMS has requested additional information."*
3. Read the staff feedback in the Reviews thread.
4. Click **Reply** on the relevant review to send a message to the reviewer.
5. Upload any additional supporting documents using the Upload Document form (now re-enabled).
6. When ready, click **Resubmit Application** (see Section 4.7).

### 4.7 Resubmitting an Application

After addressing the requested changes:

1. Click **Resubmit Application** on the application detail page.
2. Confirm the action.
3. Status returns to **Submitted** and staff are notified.

### 4.8 Payments

Some license types require an administrative fee (as shown in the Regulatory Ledger). Payment is handled by staff on your behalf.

**What you need to do:**
1. Make payment directly to ELMS (bank transfer or in-person).
2. Obtain a payment receipt from ELMS finance staff.
3. staff will record and verify your payment in the system.

**Monitoring payment status on the portal:**

On the application detail page, the **Payment Status** sidebar card shows:
- Required fee amount
- Amount recorded / verified
- Individual payment records (receipt number, date, method, status)

Payment status values:
- **Pending** — Payment recorded but awaiting verification
- **Verified** — Payment confirmed by ELMS finance/admin
- **Rejected** — Payment record was rejected (contact ELMS for clarification)
- **Fee Exempt** — This license type has no fee

> Technical review of your application **cannot proceed** until the required fee is verified. This is a legal requirement under Decree-Law 5/2011.

### 4.9 Your Issued Licenses

When your license is issued, you receive an email notification and the **License Vault** on your Dashboard updates.

**To view and download your license:**

1. From the Dashboard, click the **View** button on the license in the License Vault.
   — OR —
   From the application detail page, click **View License / Download PDF**.

2. The **Official License Certificate** page shows:
   - Republic of Timor-Leste header and ELMS branding
   - License Number
   - License Holder name
   - License Type
   - Project Name and Municipality
   - Issue Date and Expiry Date
   - License Conditions
   - Verification URL (for third-party verification)

3. Click **Download PDF** to save the certificate as a PDF file.
4. Click **Print** to print directly from your browser.

**License status badges on the certificate:**

| Badge | Color | Meaning |
|---|---|---|
| Active | Green | Valid and currently in force |
| Expiring Soon | Yellow | Expires within 30 days — consider renewal |
| Expired | Orange | Past the expiry date |
| Revoked | Red | Cancelled by ELMS |

> Keep your license accessible at the project site at all times, as required by law.

**My Licenses page:**
Click **My Licenses** in the navigation (under your username) to see all licenses you have ever been issued, including expired and revoked ones.

### 4.10 My Documents

Click **My Documents** in the navigation bar to see all documents you have uploaded across all applications. Each entry shows the document type, title, application reference, upload date, and a Download link.

---

## 5. Staff Guide

Staff accounts (user type: **Staff**) have access to everything in the Applicant Guide plus the full set of administrative review tools described in this section.

### 5.1 Staff Dashboard

After logging in, staff are taken to the **Staff Command Center**. This is the main operational view.

**Summary Counters (top row):**

| Counter | Meaning |
|---|---|
| Global Dossiers | Total applications in the system |
| Awaiting Review | Applications submitted and awaiting staff action |
| Scheduled Inspections | Inspections with future dates |
| Approved Today | Approvals issued today |
| Certificates Issued | Total licenses ever issued |
| SLA Overdue | Applications exceeding their processing deadline |
| Declined | Total rejected applications |

**Today's Inspections Banner:**
If any inspections are scheduled for today, a highlighted alert banner lists them with the application reference, project name, and inspector name.

**Application Ledger:**
The main table shows all applications in the system with columns:
- Reference Number
- Project Name / Proponent
- License Type (sector badge)
- Workflow Status badge
- Submission Date
- Municipality
- Financial Status (Pending / Verified / Fee Exempt / Awaiting Audit / Partial)
- **View** and **Review** buttons

> The **Review** button is disabled (grayed out) until the application's administrative fee has been verified. This enforces the payment-first legal requirement.

### 5.2 Searching and Filtering Applications

Use the **Filter Bar** above the application ledger to narrow results:

| Filter | Description |
|---|---|
| Search text | Searches by application number, project name, applicant name, or company name |
| Workflow Status | Filter to a specific status (e.g., "Submitted", "Inspection Completed") |
| Jurisdiction / Municipality | Show only applications from a specific district |
| License Type | Filter by a specific license code |

Click **Search** to apply filters. Click **Clear** to reset.

Results are paginated at 25 per page. Use the page navigation at the bottom of the table.

### 5.3 Reviewing an Application

1. From the Staff Dashboard or application detail page, click the **Review** button (clipboard icon).

   > If the license has a fee and it has not been verified, you are blocked and redirected back to the application detail page. Record and verify the payment first (see Sections 5.7 and 7.3).

2. The **Staff Review** form appears with two fields:

   | Field | Required | Notes |
   |---|---|---|
   | Decision / Action | Yes | Select from the workflow decisions below |
   | Comments / Remarks | Yes | Your reasoning, instructions, or notes |
   | Visible to Applicant | No | Tick this to allow the applicant to read this comment in their review thread |

3. **Workflow Decisions available per application status:**

   | Decision | When Available | Effect |
   |---|---|---|
   | **Begin Screening** | Submitted | Starts environmental screening; status → Screening |
   | **Request Additional Information** | Screening, Under Review, Additional Info Required | Opens feedback loop; applicant is notified; status → Additional Info Required |
   | **Schedule Inspection** | Screening, Under Review, Inspection Completed | Transitions toward inspection; status → Inspection Scheduled |
   | **Begin Public Consultation** | Screening, Under Review | Opens consultation period; status → Public Consultation |
   | **Conclude Consultation** | Public Consultation | Ends consultation period; status → Under Review |
   | **Approve Application** | Screening, Under Review, Inspection Completed | Formally approves; status → Approved |
   | **Reject Application** | Screening, Under Review, Inspection Completed | Denies the application; status → Rejected |
   | **Internal Comment** | All statuses | Leaves a note; **does not change status** |

4. Click **Submit Review**.

> If you select **Begin Screening**, you are automatically redirected to the Environmental Screening form to complete the categorization.

### 5.4 Environmental Screening

Environmental Screening categorizes a project's potential impact per the Decree-Law 5/2011 Annexes.

1. From the application detail page, click **Begin Screening** — or it opens automatically after the "Begin Screening" review decision.
2. Fill in the **Project Screening** form:

   | Field | Required | Notes |
   |---|---|---|
   | Environmental Category | Yes | A, B, or C (see Section 8.2) |
   | Justification | Yes | Explain why this category was assigned |
   | Annex Reference | No | The specific annex and item in Decree-Law 5/2011 |

3. Click **Complete Screening**.

The screening result is saved and displayed in a card on the application detail page sidebar. The application status becomes **Screening**.

> Screening must be completed before any downstream decisions (approval, inspection, etc.) can be taken on the application.

### 5.5 EIA Terms of Reference

For **Category A** projects (Full Environmental Impact Assessment required):

1. After screening, the **Issue EIA ToR** button appears on the application detail.
2. Click it and fill in the **EIA Terms of Reference** form:

   | Field | Required | Notes |
   |---|---|---|
   | Submission Deadline | Yes | Date by which the applicant must submit the full EIA report |
   | Scope Description | Yes | What the EIA must cover |
   | Required Sections | No | Mandatory sections of the EIA report |
   | Additional Requirements | No | Any special study requirements |

3. Click **Issue Terms of Reference**.

The ToR is saved and displayed in the application detail sidebar. A record is added to the audit trail.

### 5.6 Public Consultation

For projects requiring community engagement:

**Opening a consultation:**

1. Click **Open Consultation** on the application detail page.
2. Fill in the **Public Consultation** form:

   | Field | Required | Notes |
   |---|---|---|
   | Notice Title | Yes | Public-facing title of the consultation notice |
   | Notice Description | Yes | Full description of the project and what is being consulted |
   | Consultation Start Date | Yes | Must be before the end date |
   | Consultation End Date | Yes | |
   | Venue | No | Physical location for any public meeting |
   | Status | Yes | Set to "Open" to accept comments immediately |
   | Consultation Report | No | Summary of findings (filled in after the period closes) |

3. Click **Create Consultation**.

The consultation appears in the public list at `/licenses/consultations/` and on the application detail sidebar. Members of the public can now submit comments without logging in.

**Monitoring comments:**
Comments from the public appear in the **Public Consultations** card on the application detail sidebar. Click "View" to read all comments.

**Concluding a consultation:**

1. On the application detail page, click **Conclude Consultation**.
2. Submit a review with decision **"Conclude Consultation & Resume Review"** and your summary notes.
3. Status returns to **Under Review**. You can then proceed to approval or inspection.

### 5.7 Recording Payments

When an applicant makes a fee payment or by bank transfer:

1. Open the application detail page.
2. Click **Record Payment** (in the application actions or sidebar).
3. Fill in the **Payment** form:

   | Field | Required | Notes |
   |---|---|---|
   | Amount (USD) | Yes | Must exactly match the required regulatory fee |
   | Payment Date | Yes | Date the payment was received |
   | Payment Method | Yes | Bank Transfer, Cash, or Cheque |
   | Reference Number | Yes | Bank transaction reference or receipt number from your system |
   | Notes | No | Any additional information |

4. Click **Record Payment**.

The payment is saved with status **Pending** and appears in the Payment ledger on the application detail page. An admin user must verify it before it unlocks the review process (see Section 7.3).

### 5.8 Scheduling Inspections

1. Open the application detail page.
2. Click **Schedule Inspection** in the action buttons.
3. Fill in the **Inspection** form:

   | Field | Required | Notes |
   |---|---|---|
   | Inspector | Yes | Select from staff, inspectors, or admins |
   | Scheduled Date | Yes | Must be today or a future date |
   | Scheduled Time | No | Preferred time for the site visit |
   | Location / Access Notes | No | Directions, site contact information, access instructions |

4. Click **Schedule Inspection**.

The application status changes to **Inspection Scheduled**. An email notification is sent to the applicant and assigned inspector (if configured).

> To reschedule, click **Reschedule** next to the inspection entry on the application detail page. A reschedule form appears pre-filled with the current details.

### 5.9 Issuing a License

A license can only be issued when:
- The application status is **Approved**
- The required administrative fee has been **Verified** (if a fee applies)

1. Open the application detail page.
2. Click **Issue License** in the action buttons.
3. Fill in the **License Issuance** form:

   | Field | Required | Notes |
   |---|---|---|
   | Issue Date | Yes | Defaults to today's date |
   | Expiry Date | Yes | Calculate based on the license type's validity period |
   | License Conditions | No | Any restrictions, obligations, or requirements attached to the license |

4. Click **Issue License** and confirm the dialog.

The application status changes to **License Issued**. The applicant receives an email notification with license details. The license certificate is immediately available for download.

> License issuance is **irreversible**. A license can be revoked (Section 5.11) but not deleted.

### 5.10 Renewing a License

1. Navigate to the issued license — either through **My Licenses**, the application detail, or by searching in the admin panel.
2. Click **Renew License** (blue button).
3. Fill in:

   | Field | Required | Notes |
   |---|---|---|
   | New Expiry Date | Yes | The extended validity date |
   | Renewal Notes | No | Internal justification or conditions for renewal |

4. Click **Confirm Renewal**.

The license expiry date is updated. The renewal is recorded in the audit trail.

### 5.11 Revoking a License

Revocation permanently cancels a license. It cannot be undone.

1. Open the issued license page.
2. Click **Revoke License** (red button).
3. Enter the mandatory **Reason for Revocation** (e.g., non-compliance, project abandonment, fraud).
4. Click **Confirm Revocation**.

The license status changes to **Revoked**. Anyone verifying the license number at the public verification page will see a **REVOKED** result.

### 5.12 Spatial Map

The GIS Spatial Map visualizes all applications that have GPS coordinates pinned on them.

**Accessing the map:** Click **Spatial Map** in the navigation bar.

**Features:**
- Color-coded map pins — each color corresponds to a workflow status (see the legend panel on the left).
- **Status filter** dropdown — click a status in the legend to hide/show those pins.
- **Application list panel** on the left — lists all visible applications sorted by submission date. Click an entry to fly the map to that pin.
- **Marker popups** — click any pin to see a small popup with Application Number, Project Name, License Type, District, Current Status, and a **View Application** link.
- **Staff** see all applications system-wide. **Applicants** see only their own applications.

> Applications without GPS coordinates do not appear on the map. Encourage applicants to set the map pin when submitting.

### 5.13 Analytics Dashboard

Click **Analytics** in the navigation bar to access the executive dashboard.

**Summary Cards:**
- Total Revenue (sum of all verified payments)
- Average Fee Collected per application
- Overdue Applications (past their SLA deadline)
- SLA Risk (applications approaching deadline)

**Charts:**
- **Application Status Distribution** (doughnut chart) — shows the percentage breakdown of applications per status
- **Geographic Activity** (bar chart) — shows application volumes per municipality

**SLA Performance Table:**
Shows the average processing time (hours and days) for each workflow status, helping identify bottlenecks in the process.

**SLA Violations Table:**
Lists all overdue applications with:
- Application reference
- Project name
- Assigned reviewer
- Days overdue
- **Expedite** and **Review** action buttons

---

## 6. Inspector Guide

Inspectors share the same access level as Staff. The primary tasks unique to the inspector role are:

### 6.1 Submitting an Inspection Report

Inspectors are assigned to specific inspections by staff. Once the scheduled inspection date has arrived:

1. Open the application detail page (accessible from the Staff Dashboard or from a notification email).
2. In the **Inspections** panel, find the scheduled inspection entry.
3. Click **Submit Report**.

   > The report button is only enabled on or after the scheduled inspection date. You cannot file a report for a future-dated inspection.

4. Fill in the **Inspection Report** form:

   | Field | Required | Notes |
   |---|---|---|
   | Inspection Outcome | Yes | Select the result (Pass / Fail / Conditional Pass — choices defined by ELMS) |
   | Inspection Report | No | Full narrative report of the site visit findings |
   | Key Findings | No | Bullet-point summary of important observations |
   | Recommendations | No | Suggested actions, conditions, or follow-ups |

5. Click **Submit Report**.

The inspection status changes to **Completed**. The application status advances to **Inspection Completed**. An email is sent to the applicant (if configured). Staff can then proceed to an approval or rejection review decision.

### 6.2 Rescheduling an Inspection

If you need to reschedule before the inspection date:

1. Open the application detail page.
2. In the **Inspections** panel, click **Reschedule** next to the scheduled inspection.
3. Update the date, time, or location notes.
4. Click **Save**.

---

## 7. Admin Guide

Admin accounts (user type: **Administrator** or Django superusers) have all Staff capabilities plus full system configuration access.

### 7.1 User Management

1. Click your username → **Site Settings** → **Users** tab
   — OR —
   Click **Admin Panel** → Users.

2. The **User Ledger** shows all registered users with their username, full name, email, role badge (Applicant / Staff / Inspector / Administrator), and status (Active / Inactive).

**Adding a new user:**

1. Click **Add User** (top-right of the Users tab).
2. An offcanvas panel slides in. Fill in:

   | Field | Required | Notes |
   |---|---|---|
   | Username | Yes | Unique identifier |
   | First Name | Yes | |
   | Last Name | Yes | |
   | Email | Yes | Used for notifications |
   | Role | Yes | Applicant / Staff / Inspector / Administrator |
   | Phone | No | |
   | Organization | No | |
   | Password | Yes | Minimum 6 characters (admin-created accounts) |

3. Click **Create User**.

**Editing a user:** Click the **pencil icon** next to the user. Update fields in the offcanvas panel and click **Update User**.

**Activating / Deactivating a user:**
Click the **pause/play icon** next to the user. Deactivated accounts cannot log in. This is how you activate newly registered applicant accounts — find them in the list (they will show as Inactive) and click the play icon.

**Deleting a user:**
Click the **trash icon** next to the user and confirm. Deletion is permanent.

> Deleting a user with associated applications may cause referential issues. Consider deactivating instead of deleting.

**Controlling self-registration:**
In the **General** tab of Site Settings, you can enable or disable the public registration form, and optionally set a registration open/close date window.

### 7.2 Geography Management

The system uses a three-level administrative geography hierarchy:
**Municipality → Administrative Post → Suku (Village)**

These are used in the application form's cascading location dropdowns.

**To manage geography:**

1. Click your username → **Site Settings** → **Geography** tab.
2. The panel shows a two-column drilldown:
   - Left: List of Municipalities
   - Right: Administrative Posts (when a Municipality is selected)
   - Far right: Sukus (when a Post is selected)

**Adding a Municipality:**
1. Click **Add Municipality** (above the left column).
2. Enter the **Code** (short identifier) and **Name**.
3. Click **Save**.

**Adding an Administrative Post:**
1. Click on the parent **Municipality** in the left column to select it.
2. Click **Add Post** (above the right column).
3. Enter the Code and Name.
4. Click **Save**.

**Adding a Suku:**
1. Click the parent **Administrative Post** to select it.
2. Click **Add Suku** (above the far-right column).
3. Enter the Code and Name.
4. Click **Save**.

**Editing or Deleting:** Click the **pencil** or **trash** icon next to any geography entry. Deleting a geography record will affect any applications that reference it.

### 7.3 Verifying Payments

Only Admin and superuser accounts can verify (or reject) payment records.

1. Open the application detail page of any application with a **Pending** payment.
2. Scroll to the **Payments** section in the sidebar or main content area.
3. For each pending payment, two buttons are shown:
   - **Verify Receipt** (green) — confirms the payment is genuine and correct
   - **Reject** (red) — marks the payment as rejected (e.g., incorrect amount, forged receipt)
4. Click the appropriate button.

> After verification, the payment status changes to **Verified** and the application's Review button becomes active for staff, unlocking the technical review process.

### 7.4 Site Settings

Access via: username dropdown → **Site Settings** (or `/core/settings/`).

The settings page has eight tabs. After making changes in any tab, click **Commit Changes** to save.

---

**Tab 1 — General**

| Setting | Description |
|---|---|
| Site Name (EN / PT / TET) | Portal name displayed in the browser title and emails |
| Short Name | Abbreviated name (e.g., "ELS") |
| Country Name | Displayed in the portal header |
| Institution Name (EN / PT / TET) | Full name of the licensing authority |
| Tagline (EN / PT / TET) | Subtitle shown under the institution name |
| Homepage Introduction (EN / PT / TET) | Text shown in the hero section of the home page |
| Registration Enabled | Toggle to allow or block new public registrations |
| Registration Start / End Date | Optional window for open registration periods |

---

**Tab 2 — Branding & Colors**

| Setting | Description |
|---|---|
| Logo | Upload a PNG image (recommended: 200 × 60 px, transparent background) |
| Favicon | Upload a PNG icon (recommended: 32 × 32 px) |
| Primary Color | Main brand color (used for headers, buttons, accents) — click to open color picker |
| Accent Color | Secondary highlight color |
| Navbar Text Color | Color of navigation link text |

A **live preview bar** updates as you change colors.

---

**Tab 3 — Contact Information**

| Setting | Description |
|---|---|
| Contact Email | Published in the footer and used as reply-to address |
| Contact Phone | Published in the footer |
| Office Hours | Text description (e.g., "Mon–Fri 08:00–17:00") |
| Website URL | External website (if separate from this portal) |
| Office Address | Physical address published in the footer |
| Facebook URL | Link shown in the footer |
| Twitter / X URL | Link shown in the footer |

---

**Tab 4 — Email Notifications**

| Setting | Description |
|---|---|
| From Email | The sender address for all system emails |
| Email Signature / Footer | Text appended to the bottom of every notification email |
| Notify Staff on Submission | Send email to staff when a new application is submitted |
| Notify Applicant on Status Change | Send email to applicant whenever their application status changes |
| Notify on Inspection Scheduled | Send email to applicant and inspector when an inspection is scheduled |
| Notify on License Issued | Send email to applicant when their license is issued |

---

**Tab 5 — Map Settings**

| Setting | Description |
|---|---|
| Default Map Latitude | Center latitude for the GIS map when it first loads |
| Default Map Longitude | Center longitude for the GIS map when it first loads |
| Default Zoom Level | Initial zoom level (1 = world, 18 = street level; 8–10 is typical for country-level) |

---

**Tab 6 — Content**

| Setting | Description |
|---|---|
| About Page Text | Full content of the About page |
| Footer Text | Short paragraph displayed in the page footer |
| Terms and Conditions | Legal terms displayed during registration |

---

**Tab 7 — PDF / License**

| Setting | Description |
|---|---|
| License PDF Footer Text | Text printed at the bottom of every license certificate PDF |
| License Verification URL | The URL printed on certificates for public verification (e.g., `https://anla.gov.tl/licenses/verify/`) |

---

**Tab 8 — SEO & Discovery**

| Setting | Description |
|---|---|
| Meta Description (EN / PT / TET) | Short description for search engine indexing |
| Meta Keywords (EN / PT / TET) | Comma-separated keywords for search engines |

---

### 7.5 License Number Format Templates

License numbers are generated automatically when a license is issued. Their format is configured per license type using templates.

**Access:** Username dropdown → **License Formats** (or `/licenses/admin/number-formats/`).

**Template Tokens (variables):**

| Token | Replaced With | Example |
|---|---|---|
| `{PREFIX}` | The configured prefix | `ELS` |
| `{YEAR}` | 4-digit current year | `2026` |
| `{YY}` | 2-digit current year | `26` |
| `{MONTH}` | 2-digit current month | `04` |
| `{TYPE_CODE}` | License type short code | `CON` |
| `{CATEGORY_CODE}` | License category code | `STD` |
| `{MUN_CODE}` | Municipality code | `DIL` |
| `{SEQ}` | Auto-incrementing sequence number | `0001` |
| `{SEQ:N}` | Sequence with N digits padding | `{SEQ:5}` → `00001` |

**Example template:** `{PREFIX}-{TYPE_CODE}-{CATEGORY_CODE}-{YEAR}-{SEQ:4}`
**Output:** `ELS-CON-STD-2026-0003`

**Creating a template:**

1. Click **New Format**.
2. Fill in: License Type (dropdown), Template Name, Format String, Prefix, Sequence Padding (number of digits), Active status, Description.
3. Use the **Live Preview** to see a sample output before saving.
4. Click **Save Template**.

Only one template per license type should be active at a time.

### 7.6 Django Admin Panel

For advanced data management, click **Admin Panel** from the username dropdown (only visible to superusers). This opens Django's built-in admin interface at `/admin/`.

From here you can directly view, edit, and delete any database record. Use with caution — changes here bypass the workflow validation and audit trail.

---

## 8. Reference

### 8.1 Application Status Descriptions

| Status | Color | Description |
|---|---|---|
| **Draft** | Grey | Application created but not yet submitted. Editable by the applicant. |
| **Submitted** | Blue | Submitted by the applicant. Awaiting staff action. |
| **Screening** | Teal | Under environmental categorization by ELMS (A, B, or C). |
| **Under Review** | Cyan | Active technical review in progress by staff. |
| **Additional Info Required** | Yellow | ELMS has requested more information. Applicant must respond and resubmit. |
| **Public Consultation** | Orange | An open public consultation period is in progress. |
| **Inspection Scheduled** | Light Blue | A site inspection has been arranged. Awaiting the inspection date. |
| **Inspection Completed** | Light Blue | The site inspection has been conducted and the report filed. |
| **Approved** | Green | Application has been formally approved. License issuance pending. |
| **Rejected** | Red | Application has been denied. Applicant is notified of the reason. |
| **License Issued** | Dark Green | The official environmental license has been issued. |

### 8.2 Environmental Screening Categories

Under Decree-Law 5/2011, all projects are classified into one of three environmental categories:

| Category | Risk Level | Requirement | Typical Processing |
|---|---|---|---|
| **Category A** | High / Very High | Full Environmental Impact Assessment (EIA) and mandatory Public Consultation | 90–180 days |
| **Category B** | Medium | Limited Environmental Assessment and possible Public Consultation | 45–90 days |
| **Category C** | Low | Basic environmental review; no full EIA required | 15–45 days |

The screening officer selects the category based on the project's sector, scale, location, and potential impacts as defined in the Annexes to Decree-Law 5/2011.

### 8.3 Document Types

When uploading supporting documents, select the most appropriate type from this list:

| Type Key | Display Name | Typical Use |
|---|---|---|
| `project_proposal` | Project Proposal | Main project description document |
| `eia_report` | Environmental Impact Assessment Report | Full EIA (Category A projects) |
| `land_ownership` | Land Ownership Certificate | Proof of land rights or lease |
| `company_registration` | Company Registration Certificate | Business entity proof |
| `technical_drawings` | Technical Drawings / Plans | Engineering plans, blueprints, site layouts |
| `financial_proof` | Proof of Financial Capacity | Bank statements, financial guarantees |
| `permit_other_agency` | Permit from Other Agency | Related permits from other government bodies |
| `map_location` | Location Map / GPS Coordinates | Site map, GIS data (KML, GeoJSON) |
| `photos` | Site Photos | Current site photography |
| `other` | Other Supporting Document | Any document that does not fit the above categories |

### 8.4 User Roles Summary

| Role | Can Apply | Can Review | Can Screen | Can Inspect | Can Issue Licenses | Can Verify Payments | Can Manage Settings |
|---|---|---|---|---|---|---|---|
| **Applicant** | Yes | — | — | — | — | — | — |
| **Staff** | — | Yes | Yes | Yes | Yes | — | — |
| **Inspector** | — | Yes | Yes | Yes | — | — | — |
| **Administrator** | — | Yes | Yes | Yes | Yes | Yes | Yes |
| **Superuser** | — | Yes | Yes | Yes | Yes | Yes | Yes + Django Admin |

### 8.5 Complete Workflow Diagram

```
[Applicant]                  [Staff / Inspector]              [Admin]
     │                               │                            │
     ▼                               │                            │
 DRAFT ──────────────────────────────┼────────────────────────────┤
  │ (fill form, upload documents)    │                            │
  ▼                                  │                            │
 SUBMITTED ──────────────────────────►                            │
                     │               │                            │
                     ▼               │                            │
             [Record Payment] ───────┼───────────► [Verify Payment]
                     │               │                            │
                     ▼               │                            │
              SCREENING ◄────────────┤
              (Begin Screening)      │
                     │               │
                     ▼               │
              [Complete Screening    │
               → Category A/B/C]     │
                     │               │
        ┌────────────┼──────────────►│
        │            │               │
        ▼            ▼               │
  [Issue EIA ToR] [Open Public       │
  (Category A)    Consultation]      │
        │            │               │
        │            ▼               │
        │     PUBLIC CONSULTATION    │
        │            │               │
        │     [Conclude Consult.]    │
        │            │               │
        └────────────►               │
                     │               │
                 UNDER REVIEW        │
                     │               │
          ┌──────────┴──────────┐    │
          ▼                     ▼    │
   [Request Info]    [Schedule Inspection]
          │                     │
          ▼                     ▼
  ADDITIONAL INFO    INSPECTION SCHEDULED
  REQUIRED                      │
     │                          ▼
[Applicant         [Inspector submits report]
 resubmits]                     │
     │                          ▼
  SUBMITTED         INSPECTION COMPLETED
                               │
                    ┌──────────┴──────────┐
                    ▼                     ▼
                [Approve]            [Reject]
                    │                     │
                    ▼                     ▼
                APPROVED             REJECTED
                    │
          [Verify all payments]
                    │
               [Issue License]
                    │
                    ▼
            LICENSE ISSUED
                    │
          ┌─────────┴─────────┐
          ▼                   ▼
      [Renew]             [Revoke]
          │                   │
     (new expiry)        REVOKED
```

---

*This manual covers version 1.x of the Environmental License System as deployed for ELMS, Timor-Leste. For technical support, contact your system administrator or write to the ELMS helpdesk.*
