# ANLA – Environmental Licensing System
## Autoridade Nacional de Licenciamento Ambiental – Timor-Leste

A full-featured web application for managing environmental licenses in Timor-Leste.

---

## Features

- **Multilingual UI**: English, Portuguese (Português), and Tetum
- **8 License Categories** covering all major environmental sectors:
  - Environmental Impact Assessment (EIA)
  - Building & Construction
  - Industrial & Manufacturing
  - Mining & Extraction
  - Agriculture & Forestry
  - Tourism & Hospitality
  - Waste Management
  - Water & Aquatic Resources
- **17 License Types** with risk levels, fees, and processing timelines
- **Full Application Workflow**: Draft → Submit → Review → Inspection → Approve/Reject → Issue License
- **Document Management**: Upload and manage application documents
- **Site Inspection Management**: Schedule and report on field inspections
- **Digital License Certificates**: Printable license certificates
- **Role-based access**: Applicants, Staff, Inspectors, Administrators
- **Admin Panel**: Full Django admin interface

---

## Tech Stack

- **Backend**: Django 4.2 (Python)
- **Database**: SQLite (development) / PostgreSQL (production)
- **Frontend**: Bootstrap 5, Bootstrap Icons
- **i18n**: Django i18n with .po translation files

---

## Setup

```bash
# 1. Clone and navigate
cd Environmental-License-system

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy and configure environment
cp .env.example .env
# Edit .env with your settings

# 4. Run migrations
python manage.py migrate

# 5. Seed initial data (license categories, types, demo users)
python manage.py seed_data

# 6. Run the server
python manage.py runserver
```

## Demo Accounts

After running `seed_data`:

| Username | Password | Role |
|---|---|---|
| `admin` | `anla2024!` | Administrator (full access) |
| `staff01` | `anla2024!` | ANLA Staff (review applications) |
| `inspector01` | `anla2024!` | Inspector (site inspections) |
| `applicant01` | `anla2024!` | Applicant (submit applications) |

---

## Application Workflow

```
Applicant                      ANLA Staff / Inspector
─────────────────────────────────────────────────────
1. Register account
2. Submit application →        3. Review application
4. Upload documents →          5. Request more info (if needed)
                               6. Schedule site inspection
                               7. Submit inspection report
                               8. Approve / Reject
9. Download license ←          9. Issue license
```

---

## License Status Flow

`Draft` → `Submitted` → `Under Review` → `Additional Info Required` → `Inspection Scheduled` → `Inspection Completed` → `Approved` → `License Issued`

---

## Environment Variables

See `.env.example` for all configuration options.

---

## Project Structure

```
├── config/              # Django project settings and URLs
├── apps/
│   ├── accounts/        # User authentication and profiles
│   ├── licenses/        # License applications, reviews, inspections
│   └── core/            # Home page, about, contact
├── templates/           # HTML templates (Bootstrap 5)
├── static/              # CSS, JavaScript
└── locale/              # Translation files (en, pt, tet)
```

---

*Developed for the Autoridade Nacional de Licenciamento Ambiental (ANLA), Timor-Leste*
