"""
Invoice Schemas

Pydantic models for invoice-related requests and responses.
"""

from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class InvoiceStatus(str, Enum):
    """Invoice status enum."""
    DRAFT = "draft"
    SENT = "sent"
    VIEWED = "viewed"
    PAID = "paid"
    PARTIALLY_PAID = "partially_paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class InvoiceItemCreate(BaseModel):
    """Schema for creating an invoice line item."""
    description: str = Field(..., min_length=1, max_length=500)
    description_ar: Optional[str] = Field(None, max_length=500)
    quantity: float = Field(1.0, gt=0)
    unit: Optional[str] = Field("unit", max_length=20)
    unit_price: float = Field(..., ge=0)
    discount_percent: float = Field(0.0, ge=0, le=100)
    vat_rate: float = Field(15.0, ge=0, le=100)


class InvoiceItemResponse(BaseModel):
    """Schema for invoice item response."""
    id: str
    description: str
    description_ar: Optional[str] = None
    quantity: float
    unit: Optional[str] = None
    unit_price: float
    discount_percent: float
    vat_rate: float
    line_total: float
    sort_order: int
    
    class Config:
        from_attributes = True


class InvoiceCreate(BaseModel):
    """Schema for creating a new invoice."""
    client_id: Optional[str] = None
    reference_upload_id: Optional[str] = None
    issue_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    due_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    currency: str = Field("SAR", max_length=3)
    vat_rate: float = Field(15.0, ge=0, le=100)
    discount_amount: float = Field(0.0, ge=0)
    notes: Optional[str] = None
    internal_notes: Optional[str] = None
    items: List[InvoiceItemCreate] = Field(..., min_length=1)


class InvoiceUpdate(BaseModel):
    """Schema for updating an invoice (only draft invoices)."""
    client_id: Optional[str] = None
    issue_date: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    due_date: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    currency: Optional[str] = Field(None, max_length=3)
    vat_rate: Optional[float] = Field(None, ge=0, le=100)
    discount_amount: Optional[float] = Field(None, ge=0)
    notes: Optional[str] = None
    internal_notes: Optional[str] = None
    items: Optional[List[InvoiceItemCreate]] = None


class InvoiceStatusUpdate(BaseModel):
    """Schema for updating invoice status."""
    status: InvoiceStatus


class PaymentRecord(BaseModel):
    """Schema for recording a payment."""
    amount: float = Field(..., gt=0)
    payment_method: Optional[str] = Field(None, max_length=50)
    notes: Optional[str] = None


class ClientInfo(BaseModel):
    """Embedded client info in invoice response."""
    id: str
    name: str
    email: Optional[str] = None
    vat_number: Optional[str] = None
    
    class Config:
        from_attributes = True


class InvoiceResponse(BaseModel):
    """Schema for invoice response."""
    id: str
    invoice_number: str
    client_id: Optional[str] = None
    client: Optional[ClientInfo] = None
    issue_date: str
    due_date: str
    status: str
    currency: str
    subtotal: float
    vat_rate: float
    vat_amount: float
    discount_amount: float
    total: float
    notes: Optional[str] = None
    internal_notes: Optional[str] = None
    pdf_path: Optional[str] = None
    pdf_status: Optional[str] = None
    paid_amount: float
    paid_at: Optional[str] = None
    payment_method: Optional[str] = None
    items: List[InvoiceItemResponse] = []
    created_at: str
    updated_at: str
    sent_at: Optional[str] = None
    
    class Config:
        from_attributes = True


class InvoiceListItem(BaseModel):
    """Schema for invoice in list view (minimal data)."""
    id: str
    invoice_number: str
    client_name: Optional[str] = None
    issue_date: str
    due_date: str
    status: str
    total: float
    currency: str
    paid_amount: float
    
    class Config:
        from_attributes = True


class InvoiceListResponse(BaseModel):
    """Schema for paginated invoice list response."""
    items: List[InvoiceListItem]
    total: int
    page: int
    page_size: int
    pages: int
