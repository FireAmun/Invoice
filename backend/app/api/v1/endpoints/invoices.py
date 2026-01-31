"""
Invoice Endpoints

CRUD operations and business logic for invoice management.
"""

from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
import math

from app.core.database import get_db
from app.core.security import generate_uuid
from app.models.user import User, UserSettings
from app.models.client import Client
from app.models.invoice import Invoice, InvoiceItem
from app.models.audit import AuditLog
from app.schemas.invoice import (
    InvoiceCreate,
    InvoiceUpdate,
    InvoiceResponse,
    InvoiceListResponse,
    InvoiceListItem,
    InvoiceStatusUpdate,
    PaymentRecord,
    InvoiceItemResponse,
    ClientInfo,
)
from app.api.deps import get_current_user

router = APIRouter()


def generate_invoice_number(db: Session, user_id: str) -> str:
    """
    Generate the next invoice number for a user.
    
    Format: {prefix}-{year}-{sequential_number}
    Example: INV-2026-0001
    """
    settings = db.query(UserSettings).filter(UserSettings.user_id == user_id).first()
    
    prefix = settings.invoice_prefix if settings else "INV"
    next_number = settings.next_invoice_number if settings else 1
    year = datetime.utcnow().year
    
    invoice_number = f"{prefix}-{year}-{next_number:04d}"
    
    # Increment the counter
    if settings:
        settings.next_invoice_number = next_number + 1
        db.commit()
    
    return invoice_number


def log_audit(
    db: Session,
    action: str,
    user_id: str,
    entity_type: str,
    entity_id: str,
    details: str = None,
):
    """Create an audit log entry."""
    audit = AuditLog(
        id=generate_uuid(),
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
    )
    db.add(audit)


@router.post("", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
async def create_invoice(
    invoice_data: InvoiceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Create a new invoice with line items.
    
    Invoice is created in 'draft' status.
    Totals are calculated automatically from line items.
    """
    # Validate client if provided
    client = None
    if invoice_data.client_id:
        client = db.query(Client).filter(
            Client.id == invoice_data.client_id,
            Client.user_id == current_user.id,
        ).first()
        if not client:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Client not found"
            )
    
    # Generate invoice number
    invoice_number = generate_invoice_number(db, current_user.id)
    
    # Create invoice
    invoice_id = generate_uuid()
    invoice = Invoice(
        id=invoice_id,
        user_id=current_user.id,
        client_id=invoice_data.client_id,
        reference_upload_id=invoice_data.reference_upload_id,
        invoice_number=invoice_number,
        issue_date=invoice_data.issue_date,
        due_date=invoice_data.due_date,
        status="draft",
        currency=invoice_data.currency,
        vat_rate=invoice_data.vat_rate,
        discount_amount=invoice_data.discount_amount,
        notes=invoice_data.notes,
        internal_notes=invoice_data.internal_notes,
        zatca_uuid=generate_uuid(),  # For ZATCA compliance
    )
    
    db.add(invoice)
    
    # Create line items
    subtotal = 0.0
    for i, item_data in enumerate(invoice_data.items):
        # Calculate line total
        base_total = item_data.quantity * item_data.unit_price
        discount = base_total * (item_data.discount_percent / 100)
        line_total = base_total - discount
        subtotal += line_total
        
        item = InvoiceItem(
            id=generate_uuid(),
            invoice_id=invoice_id,
            description=item_data.description,
            description_ar=item_data.description_ar,
            quantity=item_data.quantity,
            unit=item_data.unit,
            unit_price=item_data.unit_price,
            discount_percent=item_data.discount_percent,
            vat_rate=item_data.vat_rate,
            line_total=line_total,
            sort_order=i,
        )
        db.add(item)
    
    # Calculate totals
    invoice.subtotal = subtotal
    invoice.vat_amount = subtotal * (invoice.vat_rate / 100)
    invoice.total = subtotal + invoice.vat_amount - invoice.discount_amount
    
    # Audit log
    log_audit(
        db,
        action="create_invoice",
        user_id=current_user.id,
        entity_type="invoice",
        entity_id=invoice_id,
    )
    
    db.commit()
    db.refresh(invoice)
    
    # Build response with nested objects
    response = InvoiceResponse(
        id=invoice.id,
        invoice_number=invoice.invoice_number,
        client_id=invoice.client_id,
        client=ClientInfo.model_validate(client) if client else None,
        issue_date=invoice.issue_date,
        due_date=invoice.due_date,
        status=invoice.status,
        currency=invoice.currency,
        subtotal=invoice.subtotal,
        vat_rate=invoice.vat_rate,
        vat_amount=invoice.vat_amount,
        discount_amount=invoice.discount_amount,
        total=invoice.total,
        notes=invoice.notes,
        internal_notes=invoice.internal_notes,
        pdf_path=invoice.pdf_path,
        pdf_status=invoice.pdf_status,
        paid_amount=invoice.paid_amount,
        paid_at=invoice.paid_at,
        payment_method=invoice.payment_method,
        items=[InvoiceItemResponse.model_validate(item) for item in invoice.items],
        created_at=invoice.created_at,
        updated_at=invoice.updated_at,
        sent_at=invoice.sent_at,
    )
    
    return response


@router.get("", response_model=InvoiceListResponse)
async def list_invoices(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, max_length=100),
    status: Optional[str] = Query(None),
    client_id: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None, pattern=r"^\d{4}-\d{2}-\d{2}$"),
    date_to: Optional[str] = Query(None, pattern=r"^\d{4}-\d{2}-\d{2}$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List invoices with filtering and pagination.
    """
    # Base query
    query = db.query(Invoice).filter(Invoice.user_id == current_user.id)
    
    # Apply filters
    if status:
        query = query.filter(Invoice.status == status)
    
    if client_id:
        query = query.filter(Invoice.client_id == client_id)
    
    if date_from:
        query = query.filter(Invoice.issue_date >= date_from)
    
    if date_to:
        query = query.filter(Invoice.issue_date <= date_to)
    
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                Invoice.invoice_number.ilike(search_pattern),
                Invoice.notes.ilike(search_pattern),
            )
        )
    
    # Get total count
    total = query.count()
    
    # Calculate pagination
    pages = math.ceil(total / page_size) if total > 0 else 1
    offset = (page - 1) * page_size
    
    # Get paginated results with client info
    invoices = query.options(
        joinedload(Invoice.client)
    ).order_by(Invoice.created_at.desc()).offset(offset).limit(page_size).all()
    
    # Build response
    items = []
    for inv in invoices:
        items.append(InvoiceListItem(
            id=inv.id,
            invoice_number=inv.invoice_number,
            client_name=inv.client.name if inv.client else None,
            issue_date=inv.issue_date,
            due_date=inv.due_date,
            status=inv.status,
            total=inv.total,
            currency=inv.currency,
            paid_amount=inv.paid_amount,
        ))
    
    return InvoiceListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(
    invoice_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get a specific invoice with all details.
    """
    invoice = db.query(Invoice).options(
        joinedload(Invoice.client),
        joinedload(Invoice.items),
    ).filter(
        Invoice.id == invoice_id,
        Invoice.user_id == current_user.id,
    ).first()
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    return InvoiceResponse(
        id=invoice.id,
        invoice_number=invoice.invoice_number,
        client_id=invoice.client_id,
        client=ClientInfo.model_validate(invoice.client) if invoice.client else None,
        issue_date=invoice.issue_date,
        due_date=invoice.due_date,
        status=invoice.status,
        currency=invoice.currency,
        subtotal=invoice.subtotal,
        vat_rate=invoice.vat_rate,
        vat_amount=invoice.vat_amount,
        discount_amount=invoice.discount_amount,
        total=invoice.total,
        notes=invoice.notes,
        internal_notes=invoice.internal_notes,
        pdf_path=invoice.pdf_path,
        pdf_status=invoice.pdf_status,
        paid_amount=invoice.paid_amount,
        paid_at=invoice.paid_at,
        payment_method=invoice.payment_method,
        items=[InvoiceItemResponse.model_validate(item) for item in invoice.items],
        created_at=invoice.created_at,
        updated_at=invoice.updated_at,
        sent_at=invoice.sent_at,
    )


@router.put("/{invoice_id}", response_model=InvoiceResponse)
async def update_invoice(
    invoice_id: str,
    invoice_data: InvoiceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update an invoice (only drafts can be updated).
    """
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.user_id == current_user.id,
    ).first()
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    if invoice.status != "draft":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only draft invoices can be updated"
        )
    
    # Update basic fields
    update_data = invoice_data.model_dump(exclude_unset=True, exclude={"items"})
    for field, value in update_data.items():
        setattr(invoice, field, value)
    
    # Update items if provided
    if invoice_data.items is not None:
        # Delete existing items
        db.query(InvoiceItem).filter(InvoiceItem.invoice_id == invoice_id).delete()
        
        # Create new items
        subtotal = 0.0
        for i, item_data in enumerate(invoice_data.items):
            base_total = item_data.quantity * item_data.unit_price
            discount = base_total * (item_data.discount_percent / 100)
            line_total = base_total - discount
            subtotal += line_total
            
            item = InvoiceItem(
                id=generate_uuid(),
                invoice_id=invoice_id,
                description=item_data.description,
                description_ar=item_data.description_ar,
                quantity=item_data.quantity,
                unit=item_data.unit,
                unit_price=item_data.unit_price,
                discount_percent=item_data.discount_percent,
                vat_rate=item_data.vat_rate,
                line_total=line_total,
                sort_order=i,
            )
            db.add(item)
        
        # Recalculate totals
        invoice.subtotal = subtotal
        invoice.vat_amount = subtotal * (invoice.vat_rate / 100)
        invoice.total = subtotal + invoice.vat_amount - invoice.discount_amount
    
    invoice.updated_at = datetime.utcnow().isoformat()
    
    # Audit log
    log_audit(
        db,
        action="update_invoice",
        user_id=current_user.id,
        entity_type="invoice",
        entity_id=invoice_id,
    )
    
    db.commit()
    db.refresh(invoice)
    
    # Reload with relationships
    invoice = db.query(Invoice).options(
        joinedload(Invoice.client),
        joinedload(Invoice.items),
    ).filter(Invoice.id == invoice_id).first()
    
    return InvoiceResponse(
        id=invoice.id,
        invoice_number=invoice.invoice_number,
        client_id=invoice.client_id,
        client=ClientInfo.model_validate(invoice.client) if invoice.client else None,
        issue_date=invoice.issue_date,
        due_date=invoice.due_date,
        status=invoice.status,
        currency=invoice.currency,
        subtotal=invoice.subtotal,
        vat_rate=invoice.vat_rate,
        vat_amount=invoice.vat_amount,
        discount_amount=invoice.discount_amount,
        total=invoice.total,
        notes=invoice.notes,
        internal_notes=invoice.internal_notes,
        pdf_path=invoice.pdf_path,
        pdf_status=invoice.pdf_status,
        paid_amount=invoice.paid_amount,
        paid_at=invoice.paid_at,
        payment_method=invoice.payment_method,
        items=[InvoiceItemResponse.model_validate(item) for item in invoice.items],
        created_at=invoice.created_at,
        updated_at=invoice.updated_at,
        sent_at=invoice.sent_at,
    )


@router.post("/{invoice_id}/status", response_model=InvoiceResponse)
async def update_invoice_status(
    invoice_id: str,
    status_data: InvoiceStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update invoice status (send, mark as viewed, cancel, etc.)
    """
    invoice = db.query(Invoice).options(
        joinedload(Invoice.client),
        joinedload(Invoice.items),
    ).filter(
        Invoice.id == invoice_id,
        Invoice.user_id == current_user.id,
    ).first()
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    # Validate status transitions
    valid_transitions = {
        "draft": ["sent", "cancelled"],
        "sent": ["viewed", "paid", "partially_paid", "overdue", "cancelled"],
        "viewed": ["paid", "partially_paid", "overdue", "cancelled"],
        "partially_paid": ["paid", "overdue", "cancelled"],
        "overdue": ["paid", "partially_paid", "cancelled"],
        "paid": [],  # Final state
        "cancelled": [],  # Final state
    }
    
    current_status = invoice.status
    new_status = status_data.status.value
    
    if new_status not in valid_transitions.get(current_status, []):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot transition from '{current_status}' to '{new_status}'"
        )
    
    invoice.status = new_status
    invoice.updated_at = datetime.utcnow().isoformat()
    
    if new_status == "sent":
        invoice.sent_at = datetime.utcnow().isoformat()
    elif new_status == "viewed":
        invoice.viewed_at = datetime.utcnow().isoformat()
    
    # Audit log
    log_audit(
        db,
        action=f"invoice_status_{new_status}",
        user_id=current_user.id,
        entity_type="invoice",
        entity_id=invoice_id,
        details=f"from: {current_status}",
    )
    
    db.commit()
    db.refresh(invoice)
    
    return InvoiceResponse(
        id=invoice.id,
        invoice_number=invoice.invoice_number,
        client_id=invoice.client_id,
        client=ClientInfo.model_validate(invoice.client) if invoice.client else None,
        issue_date=invoice.issue_date,
        due_date=invoice.due_date,
        status=invoice.status,
        currency=invoice.currency,
        subtotal=invoice.subtotal,
        vat_rate=invoice.vat_rate,
        vat_amount=invoice.vat_amount,
        discount_amount=invoice.discount_amount,
        total=invoice.total,
        notes=invoice.notes,
        internal_notes=invoice.internal_notes,
        pdf_path=invoice.pdf_path,
        pdf_status=invoice.pdf_status,
        paid_amount=invoice.paid_amount,
        paid_at=invoice.paid_at,
        payment_method=invoice.payment_method,
        items=[InvoiceItemResponse.model_validate(item) for item in invoice.items],
        created_at=invoice.created_at,
        updated_at=invoice.updated_at,
        sent_at=invoice.sent_at,
    )


@router.post("/{invoice_id}/payment", response_model=InvoiceResponse)
async def record_payment(
    invoice_id: str,
    payment_data: PaymentRecord,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Record a payment against an invoice.
    """
    invoice = db.query(Invoice).options(
        joinedload(Invoice.client),
        joinedload(Invoice.items),
    ).filter(
        Invoice.id == invoice_id,
        Invoice.user_id == current_user.id,
    ).first()
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    if invoice.status in ["draft", "cancelled"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot record payment for draft or cancelled invoices"
        )
    
    # Update payment info
    invoice.paid_amount += payment_data.amount
    invoice.payment_method = payment_data.payment_method
    invoice.paid_at = datetime.utcnow().isoformat()
    invoice.updated_at = datetime.utcnow().isoformat()
    
    # Update status based on payment
    if invoice.paid_amount >= invoice.total:
        invoice.status = "paid"
        invoice.paid_amount = invoice.total  # Cap at total
    else:
        invoice.status = "partially_paid"
    
    # Audit log
    log_audit(
        db,
        action="record_payment",
        user_id=current_user.id,
        entity_type="invoice",
        entity_id=invoice_id,
        details=f"amount: {payment_data.amount}",
    )
    
    db.commit()
    db.refresh(invoice)
    
    return InvoiceResponse(
        id=invoice.id,
        invoice_number=invoice.invoice_number,
        client_id=invoice.client_id,
        client=ClientInfo.model_validate(invoice.client) if invoice.client else None,
        issue_date=invoice.issue_date,
        due_date=invoice.due_date,
        status=invoice.status,
        currency=invoice.currency,
        subtotal=invoice.subtotal,
        vat_rate=invoice.vat_rate,
        vat_amount=invoice.vat_amount,
        discount_amount=invoice.discount_amount,
        total=invoice.total,
        notes=invoice.notes,
        internal_notes=invoice.internal_notes,
        pdf_path=invoice.pdf_path,
        pdf_status=invoice.pdf_status,
        paid_amount=invoice.paid_amount,
        paid_at=invoice.paid_at,
        payment_method=invoice.payment_method,
        items=[InvoiceItemResponse.model_validate(item) for item in invoice.items],
        created_at=invoice.created_at,
        updated_at=invoice.updated_at,
        sent_at=invoice.sent_at,
    )


@router.delete("/{invoice_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_invoice(
    invoice_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Delete an invoice (only drafts can be deleted).
    """
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.user_id == current_user.id,
    ).first()
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    if invoice.status != "draft":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only draft invoices can be deleted"
        )
    
    # Audit log before deletion
    log_audit(
        db,
        action="delete_invoice",
        user_id=current_user.id,
        entity_type="invoice",
        entity_id=invoice_id,
        details=f"invoice_number: {invoice.invoice_number}",
    )
    
    db.delete(invoice)
    db.commit()
    
    return None
