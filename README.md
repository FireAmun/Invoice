# Smart Invoice Generator 🧾

A production-quality, full-stack invoice management SaaS application built for freelancers, SMEs, and accountants with **Saudi VAT awareness** (15% VAT, SAR currency, ZATCA compliance).

![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?style=flat&logo=typescript&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=flat&logo=react&logoColor=61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=flat&logo=tailwind-css&logoColor=white)

## ✨ Features

### Core Features
- 🔐 **User Authentication** - JWT-based auth with access & refresh tokens
- 👥 **Client Management** - Full CRUD for clients with bilingual support (EN/AR)
- 📄 **Invoice Management** - Create, edit, track invoices with line items
- 💰 **Saudi VAT Support** - 15% VAT calculation, SAR currency
- 📊 **Dashboard Analytics** - Revenue stats, aging reports, top clients
- ⚙️ **Settings** - Business profile, invoice numbering, logo upload

### Advanced Features
- 📥 **PDF Generation** - Professional PDF invoices with ReportLab
- 📱 **ZATCA QR Codes** - Saudi e-invoicing compliant QR codes (TLV encoding)
- 🔍 **OCR Support** - Extract invoice data from images (Arabic/English)
- 🌙 **Dark Mode** - Full dark theme support with persistence
- 📱 **Responsive Design** - Mobile-first, works on all devices

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM with SQLite (WAL mode)
- **Pydantic** - Data validation
- **JWT** - Authentication (python-jose)
- **ReportLab** - PDF generation
- **EasyOCR** - Optical character recognition

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **React Query** - Server state management
- **Zustand** - Client state management
- **React Hook Form + Zod** - Form handling & validation

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or yarn

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv ../.venv
..\.venv\Scripts\activate  # Windows
source ../.venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

### Access the App
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/v1/docs

## 📁 Project Structure

```
Invoice/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/    # API routes
│   │   ├── core/                # Config, DB, security
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── services/            # PDF, QR, OCR services
│   │   └── main.py
│   ├── data/                    # SQLite DB & uploads
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/          # Reusable components
│   │   ├── hooks/               # Custom hooks
│   │   ├── layouts/             # Page layouts
│   │   ├── lib/                 # Utils, API client
│   │   ├── pages/               # Page components
│   │   ├── store/               # Zustand stores
│   │   └── types/               # TypeScript types
│   ├── package.json
│   └── tailwind.config.js
│
└── README.md
```

## 📡 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login |
| POST | `/api/v1/auth/refresh` | Refresh token |
| GET | `/api/v1/auth/me` | Get profile |

### Clients
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/clients` | List clients |
| POST | `/api/v1/clients` | Create client |
| GET | `/api/v1/clients/{id}` | Get client |
| PUT | `/api/v1/clients/{id}` | Update client |
| DELETE | `/api/v1/clients/{id}` | Delete client |

### Invoices
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/invoices` | List invoices |
| POST | `/api/v1/invoices` | Create invoice |
| GET | `/api/v1/invoices/{id}` | Get invoice |
| PUT | `/api/v1/invoices/{id}` | Update invoice |
| DELETE | `/api/v1/invoices/{id}` | Delete invoice |
| POST | `/api/v1/invoices/{id}/status` | Update status |
| GET | `/api/v1/invoices/{id}/pdf` | Download PDF |
| GET | `/api/v1/invoices/{id}/qr` | Get ZATCA QR code |

### Dashboard
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/dashboard/stats` | Dashboard statistics |
| GET | `/api/v1/dashboard/revenue-by-month` | Monthly revenue |
| GET | `/api/v1/dashboard/top-clients` | Top clients by revenue |
| GET | `/api/v1/dashboard/aging-report` | Overdue invoices |

### Settings
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/settings/profile` | Get business profile |
| PUT | `/api/v1/settings/profile` | Update profile |
| POST | `/api/v1/settings/logo` | Upload logo |
| GET | `/api/v1/settings/invoice-settings` | Get invoice settings |
| PUT | `/api/v1/settings/invoice-settings` | Update settings |

### OCR
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/ocr/extract` | Extract data from image |

## 🇸🇦 Saudi VAT & ZATCA Compliance

- **VAT Rate**: 15% (configurable)
- **Currency**: SAR (Saudi Riyal)
- **QR Code**: ZATCA Phase 1 compliant with TLV encoding
  - Seller name
  - VAT registration number
  - Timestamp
  - Invoice total (with VAT)
  - VAT amount

## 🌙 Dark Mode

The app includes full dark mode support:
- Toggle via the moon/sun icon in the sidebar
- Persists across sessions (localStorage)
- Smooth transitions

## 📝 License

MIT License - feel free to use for personal or commercial projects.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
