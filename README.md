# Environmental License System (ELS)
## Institutional Command Center – Timor-Leste

A premium, institutional-grade web portal designed for the centralized management of environmental licenses. Built with the **FluxUI v4** design system, the system provides a high-density, authoritative framework for environmental risk assessment, site inspection, and secure certification.

---

## 🏛️ Institutional Design
The system features a **Premium High-Contrast Design**:
- **Institutional Hero**: A deep forest-green gradient surface with data-grid overlays for an authoritative presence, now featuring **localized multi-language introductions**.
- **Taxonomy Grid**: Refined, accent-bordered cards for categorizing environmental risks and licensing types.
- **Workflow Pipeline**: A connected, step-by-step visual tracker for the regulatory compliance lifecycle.
- **Advanced SEO & Discovery**: System-wide metadata optimization avec localized meta tags and Open Graph connectivity for professional social visibility.

---

## ✨ Features

- **FluxUI v4 Core**: Professional dark-mode accents, glassmorphism navigation, and **Inter** refined typography.
- **Institutional Localization**: Fully dynamically localized in **English**, **Portuguese (Português)**, and **Tetum (Tetun)**, including site branding and tagline.
- **High-Accuracy GIS Seeding**: Comprehensive geography hierarchy (**Municipality → Post → Suku**) with pinpoint coordinate accuracy for regulatory site verification.
- **Project Dossier Maps**: Integrated Leaflet.js visualization on detail pages for immediate spatial review of application sites.
- **8 Environmental Sectors**: Categorized taxonomy covering Agriculture, Construction, Mining, Waste, and more.
- **Operational Dashboards**: Specialized "Control Center" views optimized for high-density administrative workflows.
- **Automated Certification**: Secure, dynamic generation of official Environmental Licenses upon approval.

---

## 🛠️ Tech Stack

- **Backend**: Django (Python)
- **Database**: SQLite (Development) / PostgreSQL (Production)
- **Frontend**: Custom Flux v4 Design System (Bootstrap 5 based)
- **Mapping**: Leaflet.js with high-accuracy spatial coordinates
- **SEO/Social**: Dynamic Open Graph & Twitter Card localized metadata
- **i18n**: Full Gettext-based localization with binary MO logic

---

## 🚀 Rapid Setup

```bash
# 1. Environment Preparation
pip install -r requirements.txt

# 2. Database Initialization
python manage.py migrate

# 3. System Seeding (Taxonomy, Hierarchy Geography, and Demo Users)
python manage.py seed_data

# 4. Proponent Seeding (15 High-Accuracy Projects with GIS Pins)
python manage.py seed_applications

# 5. Launch Portal
python manage.py runserver
```

---

## 🔑 Demo Access
Default password for all accounts: `anla2024!`

| Identity | Role | Purpose |
|---|---|---|
| `admin` | **Administrator** | Full system oversight and **SEO/Branding** configuration |
| `staff01` | **ANLA Staff** | Technical review and GIS dossier validation |
| `inspector01` | **Inspector** | Field verification and site reports |
| `applicant01` | **Proponent** | Project submission and GIS data management |

---

## 📊 Governance Workflow

1. **Identification**: Proponent identifies project scope and environmental risk category.
2. **Submission**: Dossier is uploaded with **precise GPS coordinates** and administrative hierarchy.
3. **Review & Inspection**: Technical staff and site inspectors verify compliance via **integrated GIS maps**.
4. **Certification**: Upon approval, a secure digital Environmental License is issued.

---
*Modernized by Antigravity for the Environmental License System Portal — v4.1*

---

## 📝 Review Decisions Explained

When an application is "In Review", staff have several decision options available. Environmental licensing is a complex workflow, and these options reflect that:

1. **Request Additional Information**: Changes the status to "Additional Information Required" and opens a feedback loop. Used when documents are missing or clarification is needed.
2. **Schedule Inspection (Kalendariza Inspeksaun)**: Transitions the application into the inspection phase for physical site verification.
3. **Approve Application**: Formally approves the application in principle (may await fee payment or final sign-off before issuance).
4. **Reject Application**: Explicitly denies the application for failing to meet environmental or legal requirements.
5. **Issue License (Emite Lisensa)**: Directly bypasses intermediate approval steps to generate the official, active License immediately.
6. **Internal Comment**: A way for staff, inspectors, and admins to leave notes on the dossier without changing its status. While the comment itself can optionally be made visible to the applicant, the resulting discussion thread remains strictly internal.
