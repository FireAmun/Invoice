"""
API V1 Router

Aggregates all API endpoints under the v1 prefix.
Each module handles its own sub-routes.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, clients, invoices, uploads, pdf, dashboard, ocr, settings

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(clients.router, prefix="/clients", tags=["Clients"])
api_router.include_router(invoices.router, prefix="/invoices", tags=["Invoices"])
api_router.include_router(uploads.router, prefix="/uploads", tags=["Uploads"])
api_router.include_router(pdf.router, prefix="/invoices", tags=["PDF"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(ocr.router, prefix="/ocr", tags=["OCR"])
api_router.include_router(settings.router, prefix="/settings", tags=["Settings"])
