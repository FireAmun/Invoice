"""
Invoice and Invoice Item Models

Core invoice data structure with line items.
Supports Saudi VAT (ZATCA) requirements.
"""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Text, ForeignKey, Index, Float
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.security import generate_uuid


class Invoice(Base):
    """
    Invoice header model.
    
    Stores invoice metadata, financial totals, and status.
    Totals are denormalized for query efficiency but recalculated on item changes.
    """
    __tablename__ = "invoices"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    client_id = Column(String(36), ForeignKey("clients.id", ondelete="SET NULL"), nullable=True)
    reference_upload_id = Column(String(36), ForeignKey("upload_references.id", ondelete="SET NULL"), nullable=True)
    
    # Invoice Identification
    invoice_number = Column(String(50), nullable=False)  # User-visible: INV-2026-0001
    
    # Dates
    issue_date = Column(String(10), nullable=False)  # YYYY-MM-DD
    due_date = Column(String(10), nullable=False)
    
    # Status Workflow
    # draft, sent, viewed, paid, partially_paid, overdue, cancelled
    status = Column(String(20), nullable=False, default="draft")
    
    # Financial (denormalized for query efficiency)
    currency = Column(String(3), nullable=False, default="SAR")
    subtotal = Column(Float, nullable=False, default=0.0)
    vat_rate = Column(Float, nullable=False, default=15.0)  # Percentage
    vat_amount = Column(Float, nullable=False, default=0.0)
    discount_amount = Column(Float, nullable=False, default=0.0)
    total = Column(Float, nullable=False, default=0.0)
    
    # Additional Info
    notes = Column(Text, nullable=True)  # Terms, notes to client
    internal_notes = Column(Text, nullable=True)  # Private notes (not on PDF)
    
    # PDF Generation
    pdf_path = Column(String(500), nullable=True)
    pdf_generated_at = Column(String(26), nullable=True)
    pdf_status = Column(String(20), nullable=True, default="pending")  # pending, generating, completed, failed
    
    # Payment Tracking
    paid_amount = Column(Float, nullable=False, default=0.0)
    paid_at = Column(String(26), nullable=True)
    payment_method = Column(String(50), nullable=True)  # bank_transfer, cash, check
    
    # ZATCA Compliance (Saudi e-invoicing preparation)
    zatca_uuid = Column(String(36), nullable=True)
    zatca_qr_data = Column(Text, nullable=True)  # QR code data (TLV format)
    zatca_hash = Column(String(64), nullable=True)
    
    # Timestamps
    created_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    updated_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    sent_at = Column(String(26), nullable=True)
    viewed_at = Column(String(26), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="invoices")
    client = relationship("Client", back_populates="invoices")
    reference_upload = relationship("UploadReference", back_populates="invoices")
    items = relationship("InvoiceItem", back_populates="invoice", cascade="all, delete-orphan", order_by="InvoiceItem.sort_order")
    
    # Indexes
    __table_args__ = (
        Index("idx_invoices_user_id", "user_id"),
        Index("idx_invoices_client_id", "client_id"),
        Index("idx_invoices_status", "user_id", "status"),
        Index("idx_invoices_issue_date", "user_id", "issue_date"),
        Index("idx_invoices_due_date", "user_id", "due_date"),
        Index("idx_invoices_number", "user_id", "invoice_number", unique=True),
    )
    
    def calculate_totals(self):
        """Recalculate invoice totals from line items."""
        self.subtotal = sum(item.line_total for item in self.items)
        self.vat_amount = self.subtotal * (self.vat_rate / 100)
        self.total = self.subtotal + self.vat_amount - self.discount_amount
    
    def __repr__(self):
        return f"<Invoice {self.invoice_number}>"


class InvoiceItem(Base):
    """
    Invoice line item model.
    
    Represents individual items/services on an invoice.
    Supports per-item VAT rates for flexibility.
    """
    __tablename__ = "invoice_items"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    invoice_id = Column(String(36), ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False)
    
    # Item Details
    description = Column(String(500), nullable=False)
    description_ar = Column(String(500), nullable=True)  # Arabic description
    quantity = Column(Float, nullable=False, default=1.0)
    unit = Column(String(20), nullable=True, default="unit")  # unit, hour, day, item
    unit_price = Column(Float, nullable=False)
    
    # Calculations
    discount_percent = Column(Float, nullable=False, default=0.0)
    vat_rate = Column(Float, nullable=False, default=15.0)  # Can override per-item
    line_total = Column(Float, nullable=False)  # quantity * unit_price - discount
    
    # Ordering
    sort_order = Column(Integer, nullable=False, default=0)
    
    # Timestamps
    created_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    
    # Relationships
    invoice = relationship("Invoice", back_populates="items")
    
    # Indexes
    __table_args__ = (
        Index("idx_invoice_items_invoice_id", "invoice_id"),
    )
    
    def calculate_line_total(self):
        """Calculate line total from quantity, price, and discount."""
        base_total = self.quantity * self.unit_price
        discount = base_total * (self.discount_percent / 100)
        self.line_total = base_total - discount
    
    def __repr__(self):
        return f"<InvoiceItem {self.description[:30]}>"
