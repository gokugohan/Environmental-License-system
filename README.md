# Environmental License System (ELS)
## Sistema Lisensamentu Ambientál — Timor-Leste

A production-grade institutional web portal for the centralized management of environmental licenses, aligned with **Decree-Law No. 5/2011**, **DL 39/2022**, **DL 41/2022**, and **Ministerial Decisions 45–47/2017**. Built with the **FluxUI v4** design system, the system provides a high-density, authoritative framework for environmental screening, impact assessment, public consultation, site inspection, fee management, and secure certification.

---

## 🏛️ Institutional Design
The system features a **Premium High-Contrast Design**:
- **Institutional Hero**: A deep forest-green gradient surface with data-grid overlays for an authoritative presence, featuring **localized multi-language introductions**.
- **Taxonomy Grid**: Refined, accent-bordered cards for categorizing environmental risks and licensing types.
- **Workflow Pipeline**: A connected, step-by-step visual tracker (Progress Stepper) for the regulatory compliance lifecycle.
- **Strict Linear Gates**: System-enforced sequential progression (Screening → Assessment → Inspection → Approval).
- **Advanced SEO & Discovery**: System-wide metadata optimization with localized meta tags and Open Graph connectivity.

---

## ✨ Features

### Core Platform
- **FluxUI v4 Core**: Professional dark-mode accents, glassmorphism navigation, and **Inter** refined typography.
- **Institutional Localization**: Fully dynamically localized in **English**, **Portuguese (Português)**, and **Tetum (Tetun)**, including site branding and tagline.
- **High-Accuracy GIS Seeding**: Comprehensive geography hierarchy (**Municipality → Post → Suku**) with pinpoint coordinate accuracy for regulatory site verification.
- **Project Dossier Maps**: Integrated Leaflet.js visualization on detail pages for immediate spatial review of application sites.
- **8 Environmental Sectors**: Categorized taxonomy covering Agriculture, Construction, Mining, Waste, and more.
- **Operational Dashboards**: Specialized "Control Center" views optimized for high-density administrative workflows.
- **Automated Certification**: Secure, dynamic generation of official Environmental Licenses upon approval.
- **Configurable License Numbering**: Admin-managed templates with tokens (`{PREFIX}`, `{YEAR}`, `{TYPE_CODE}`, `{SEQ}`, etc.) for institution-specific formatting.
- **Comprehensive Audit Trail**: Every status change, review, and document operation is logged with actor, timestamp, and details.

### Regulatory Enhancements (DL 5/2011 Compliance)

| Module | Legal Basis | Description |
|--------|-------------|-------------|
| **Environmental Screening** | DL 5/2011, Annexes I & II | Mandatory A/B/C categorization determining downstream EIA requirements |
| **Public Consultation** | DL 5/2011, Art. 16–19 | Public notice portal with community comment submission (no login required) |
| **EIA Terms of Reference** | MD 46/2017 | Scoping document issuance with deadlines and required study sections |
| **Evaluation Committee** | MD 45/2017 | Multi-stakeholder review panels with member roles and voting |
| **Fee & Payment Management** | Fee Regulation 2025 | Configurable fee schedules, atomic receipt generation, payment verification |
| **SLA Tracking** | Administrative Law | Time-in-status tracking per application for processing deadline compliance |
| **License Verification** | Digital Governance | Public QR/code-based license authenticity verification (no login required) |
| **License Amendments** | DL 5/2011, Art. 22 | Post-issuance variations, transfers, and extensions with review workflow |

### Security & Hardening
- **Session Management**: 8-hour session timeout with HTTP-only cookies
- **XSS Protection**: Browser XSS filter enabled
- **Clickjacking Protection**: `X-Frame-Options: DENY`
- **CSRF**: Secure CSRF cookie configuration
- **Authorization**: `@login_required` enforced on all internal endpoints; geography APIs protected

---

## 🛠️ Tech Stack

- **Backend**: Django 6.0 (Python 3.14)
- **Database**: SQLite (Development) / PostgreSQL (Production)
- **Frontend**: Custom Flux v4 Design System (Bootstrap 5 based)
- **Mapping**: Leaflet.js with high-accuracy spatial coordinates
- **PDF Generation**: ReportLab with QR verification codes
- **SEO/Social**: Dynamic Open Graph & Twitter Card localized metadata
- **i18n**: Full Gettext-based localization (EN/PT/Tetum) with binary MO logic

---

## 🚀 Rapid Setup

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 2. Install dependencies
pip install -r requirements.txt

# 3. Database initialization
python manage.py migrate

# 4. System seeding (Taxonomy, Geography Hierarchy, Demo Users)
python manage.py seed_data

# 5. Proponent seeding (15 high-accuracy projects with GIS pins)
python manage.py seed_applications

# 6. Launch portal
python manage.py runserver
```

---

## 🔑 Demo Access
Default password for all accounts: `els2024!`

| Identity | Role | Purpose |
|---|---|---|
| `admin` | **Administrator** | System configuration, users, settings, geography — no workflow access |
| `director01` | **Director / Approver** | Formal approval/rejection of applications, license issuance/revocation (DL 5/2011 competent authority) |
| `staff01` | **Staff** | Screening, technical review, consultation management, EIA scoping, payment recording |
| `inspector01` | **Inspector** | Field verification and site inspection reports |
| `applicant01` | **Applicant** | Project submission, document upload, GIS data management |

## 📊 Governance Workflow

```
                                      ┌──────────────────┐
                                      │  Public Comment   │ (no login required)
                                      └────────┬─────────┘
                                               ▼
┌───────┐   ┌───────────┐   ┌───────────┐   ┌─────────────────────┐   ┌──────────────┐
│ Draft │──▶│ Submitted │──▶│ Screening │──▶│ Public Consultation │──▶│ Under Review │
└───────┘   └───────────┘   └─────┬─────┘   └──────────┬──────────┘   └──────┬───────┘
                                  │ (Step 2 Mandatory Gate)    │              │
                                  │                            ▼              │
                                  │                     ┌────────────┐        │
                                  └────────────────────▶│ Assessment │────────┤
                                                        └────────────┘        │
                                                                     ┌───────┴───────┐
                                                                     ▼               ▼
                                                               ┌──────────┐   ┌──────────┐
                                                               │ Approved │   │ Rejected │
                                                               └────┬─────┘   └──────────┘
                                                                    ▼
                                                             ┌──────────────┐
                                                             │License Issued│
                                                             └──────────────┘
```

### Workflow Statuses

| Status | Description |
|--------|-------------|
| `draft` | Application being prepared by proponent |
| `submitted` | Formally submitted, awaiting staff action |
| `screening` | Environmental category determination (A/B/C) in progress |
| `under_review` | Technical review by staff |
| `additional_info_required` | Feedback loop — applicant must respond |
| `public_consultation` | Public notice period open for community input |
| `inspection_scheduled` | Site inspection planned |
| `inspection_completed` | Inspector has filed report |
| `approved` | Application approved, awaiting license issuance |
| `rejected` | Application denied |
| `license_issued` | Official Environmental License generated |

---

## 📝 Review Decisions

| Decision | Effect | Available From |
|----------|--------|----------------|
| **Begin Screening** | Moves to `screening` status | `submitted` |
| **Request Additional Information** | Opens feedback loop | `screening`, `under_review`, `additional_info_required`, `inspection_completed` |
| **Begin Public Consultation** | Opens public comment period | `screening`, `under_review`, `additional_info_required` |
| **Schedule Inspection** | Triggers site inspection | `screening`, `under_review`, `additional_info_required` |
| **Approve Application** | Formal approval in principle | `screening`, `under_review`, `additional_info_required`, `inspection_completed` |
| **Reject Application** | Denies the application | `screening`, `under_review`, `additional_info_required`, `inspection_completed` |
| **Issue License** | Generates official certificate | `approved` |
| **Internal Comment** | Staff notes, no status change | All statuses |

---

## 🌐 Public-Facing Pages (No Login Required)

| URL | Purpose |
|-----|---------|
| `/licenses/consultations/` | Browse open public consultations |
| `/licenses/consultations/<id>/` | View consultation details and submit comments |
| `/licenses/verify/` | Verify license authenticity by number or QR code |

---

## 📁 Project Structure

```
apps/
├── accounts/          # User management, roles, authentication
├── core/              # Site settings, geography (Municipality/Post/Suku), base views
└── licenses/          # Core licensing engine
    ├── models.py      # 25+ models (application, review, screening, consultation, payment, etc.)
    ├── views.py       # 30+ views (dashboards, forms, public pages, GIS, PDF)
    ├── workflow.py    # State machine with transition guards
    ├── forms.py       # 15+ form classes with validation
    ├── admin.py       # Full admin registrations with inlines
    ├── numbering.py   # Configurable license number generation engine
    ├── pdf.py         # ReportLab-based PDF certificate generation
    └── urls.py        # 45+ URL routes
templates/
├── base.html          # FluxUI v4 base layout
└── licenses/          # All license-related templates (30+ files)
config/
├── settings.py        # Django settings with security hardening
└── urls.py            # Root URL configuration
```

---

## 📜 Legal Framework

This system is designed to comply with:

- **Decree-Law No. 5/2011** — Environmental Licensing Base Law
- **Decree-Law No. 39/2022** — Amendments to DL 5/2011
- **Decree-Law No. 41/2022** — Establishment of ANLA
- **Ministerial Decision No. 45/2017** — Evaluation Committee Procedures
- **Ministerial Decision No. 46/2017** — EIA/EMP Requirements
- **Ministerial Decision No. 47/2017** — Public Consultation Procedures

---

*Modernized by Antigravity for the Environmental License System Portal — v5.0*

> [!TIP]
> For a detailed walkthrough of the regulatory workflow, roles, and status definitions, see the [**Detailed Lifecycle Guide & User Manual**](file:///d:/chebre/src/Environmental-License-system-django/Environmental-License-system/LIFECYCLE_GUIDE.md).

