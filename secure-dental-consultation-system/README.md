# Secure Dental Consultation and Prescription Management System

A production-oriented full-stack healthcare platform for dental clinics to securely manage patient records, consultations, prescriptions, uploaded reports, and OCR-extracted text from handwritten documents.

## Tech Stack

- Frontend: React + Tailwind CSS + Vite
- Backend: Flask + SQLAlchemy
- Database: PostgreSQL
- OCR: OpenCV + Tesseract OCR
- Authentication: JWT (Flask-JWT-Extended)
- Password hashing: bcrypt (Flask-Bcrypt)
- Encryption: AES-256 (AES-GCM via cryptography)

## Core Features

- Role-based authentication (Admin, Dentist, Receptionist)
- Secure login/registration/forgot password flow
- Dashboard metrics and recent audit activities
- Patient CRUD with AES-256 encryption of sensitive fields
- Consultation management and consultation history
- Prescription management (digital + handwritten upload + PDF export)
- OCR workflow (upload, preprocess, extract text, store, searchable)
- Global search over patients, diagnosis, medicines, and OCR text
- Audit logging and failed-login monitoring
- HTTPS-ready backend settings (secure cookies + reverse proxy support)

## Folder Structure

```text
secure-dental-consultation-system/
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── consultations.py
│   │   │   ├── dashboard.py
│   │   │   ├── ocr_routes.py
│   │   │   ├── patients.py
│   │   │   ├── prescriptions.py
│   │   │   ├── reports.py
│   │   │   └── search.py
│   │   ├── utils/
│   │   │   ├── audit.py
│   │   │   ├── crypto.py
│   │   │   ├── ocr.py
│   │   │   └── security.py
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── extensions.py
│   │   └── models.py
│   ├── uploads/
│   ├── .env.example
│   ├── requirements.txt
│   ├── run.py
│   └── seed.py
├── frontend/
│   ├── src/
│   │   ├── api/client.js
│   │   ├── components/
│   │   ├── context/AuthContext.jsx
│   │   ├── pages/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── vite.config.js
├── database/
│   └── schema.sql
├── docker-compose.yml
└── README.md
```

## Database Tables

Implemented tables:

- users
- password_reset_tokens
- patients
- consultations
- prescriptions
- reports
- ocr_records
- audit_logs

SQL script is available at `database/schema.sql`.

## Setup Instructions

### 1) Start PostgreSQL

Option A: Local PostgreSQL installation.

Option B: Docker Compose.

```bash
docker compose up -d
```

### 2) Backend Setup (Flask)

```bash
cd backend
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy environment file and configure secrets.

```bash
copy .env.example .env
```

Generate AES key (must be 32-byte key in base64-url format).

```bash
python -c "import os,base64; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"
```

Paste generated value into `AES_KEY` in `.env`.

Run database schema and seed sample data.

```bash
# Create tables via SQL script
# psql -U postgres -d secure_dental_db -f ../database/schema.sql

python seed.py
python run.py
```

Backend starts at `http://localhost:5000`.

### 3) Frontend Setup (React + Tailwind)

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

Frontend starts at `http://localhost:5173`.

## Default Sample Users

Created by `backend/seed.py`:

- Admin: `admin@dental.local` / `Admin@123`
- Dentist: `dentist@dental.local` / `Dentist@123`
- Receptionist: `reception@dental.local` / `Reception@123`

## API Overview

### Auth

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/forgot-password`
- `POST /api/auth/reset-password`
- `GET /api/auth/me`
- `GET /api/auth/activity` (admin only)

### Dashboard

- `GET /api/dashboard/`

### Patients

- `GET /api/patients/`
- `GET /api/patients/<id>`
- `POST /api/patients/`
- `PUT /api/patients/<id>`
- `DELETE /api/patients/<id>` (admin only)

### Consultations

- `POST /api/consultations/`
- `PUT /api/consultations/<id>`
- `GET /api/consultations/patient/<patient_id>`

### Prescriptions

- `POST /api/prescriptions/`
- `POST /api/prescriptions/upload`
- `GET /api/prescriptions/`
- `GET /api/prescriptions/<id>/pdf`

### Reports

- `POST /api/reports/upload`
- `GET /api/reports/`

### OCR

- `POST /api/ocr/upload`
- `GET /api/ocr/`

### Search

- `GET /api/search/?q=<keyword>`

## Security Controls Included

- bcrypt password hashing
- JWT with role claims
- Role-based access decorators
- AES-256 encryption for sensitive patient fields
- Audit logs for critical operations
- Failed login detection and temporary lock behavior
- Secure upload extension validation
- Reverse-proxy + HTTPS-ready config (`ProxyFix`, secure cookies)

## Production Hardening Checklist

- Enforce HTTPS via reverse proxy (Nginx/Caddy)
- Store secrets in environment vault (not `.env` on server)
- Add CSRF protection if using cookie tokens
- Restrict CORS to approved domains
- Add malware scanning for uploads
- Add rate-limiting and WAF rules
- Replace forgot-password token response with email delivery
- Add backup policies and encrypted-at-rest database volumes
- Add CI/CD checks (tests, lint, SAST, dependency scan)

## Notes for B.Tech Final-Year Project

- Includes full-stack architecture, OCR-based AI module integration, cybersecurity controls, and healthcare data workflows.
- Strong extension opportunities: appointment scheduling, analytics, e-prescription standards, HL7/FHIR adapters, SIEM integration.
