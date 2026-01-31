# Smart Invoice Generator - Backend

A production-quality invoice management API built with FastAPI.

## Features

- User authentication (JWT)
- Client management
- Invoice creation with line items
- Saudi VAT (15%) support
- File uploads for reference documents
- Audit logging

## Setup

### Prerequisites

- Python 3.11+
- pip

### Installation

1. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file (optional):
```bash
cp .env.example .env
```

4. Run the server:
```bash
uvicorn app.main:app --reload --port 8000
```

5. Open API docs: http://localhost:8000/api/v1/docs

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── deps.py          # Dependencies (auth)
│   │   └── v1/
│   │       ├── endpoints/   # API routes
│   │       └── router.py    # Route aggregation
│   ├── core/
│   │   ├── config.py        # Settings
│   │   ├── database.py      # SQLite setup
│   │   └── security.py      # JWT, password hashing
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   └── main.py              # FastAPI app
├── data/                    # SQLite DB & uploads
├── requirements.txt
└── README.md
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/refresh` - Refresh token
- `GET /api/v1/auth/me` - Get profile
- `PUT /api/v1/auth/me` - Update profile

### Clients
- `POST /api/v1/clients` - Create client
- `GET /api/v1/clients` - List clients
- `GET /api/v1/clients/{id}` - Get client
- `PUT /api/v1/clients/{id}` - Update client
- `DELETE /api/v1/clients/{id}` - Delete client

### Invoices
- `POST /api/v1/invoices` - Create invoice
- `GET /api/v1/invoices` - List invoices
- `GET /api/v1/invoices/{id}` - Get invoice
- `PUT /api/v1/invoices/{id}` - Update invoice
- `DELETE /api/v1/invoices/{id}` - Delete invoice
- `POST /api/v1/invoices/{id}/status` - Update status
- `POST /api/v1/invoices/{id}/payment` - Record payment

### Uploads
- `POST /api/v1/uploads` - Upload file
- `GET /api/v1/uploads` - List uploads
- `GET /api/v1/uploads/{id}` - Get upload
- `DELETE /api/v1/uploads/{id}` - Delete upload
