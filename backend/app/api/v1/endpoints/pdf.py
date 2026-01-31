"""
PDF Generation API Endpoints
Sprint 2: Download PDF invoices
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.invoice import Invoice
from app.models.client import Client
from app.services.pdf_generator import pdf_generator
from app.services.qr_generator import qr_generator

router = APIRouter()


@router.get("/{invoice_id}/pdf")
async def download_invoice_pdf(
    invoice_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate and download invoice as PDF
    """
    # Get invoice with items
    invoice = db.query(Invoice).options(
        joinedload(Invoice.items)
    ).filter(
        Invoice.id == invoice_id,
        Invoice.user_id == current_user.id,
    ).first()
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )
    
    # Get client if exists
    client = None
    if invoice.client_id:
        client = db.query(Client).filter(Client.id == invoice.client_id).first()
    
    # Prepare invoice data
    invoice_data = {
        'invoice_number': invoice.invoice_number,
        'issue_date': invoice.issue_date,
        'due_date': invoice.due_date,
        'status': invoice.status,
        'currency': invoice.currency,
        'subtotal': invoice.subtotal,
        'vat_rate': invoice.vat_rate,
        'vat_amount': invoice.vat_amount,
        'discount_amount': invoice.discount_amount,
        'total': invoice.total,
        'paid_amount': invoice.paid_amount,
        'notes': invoice.notes,
        'items': [
            {
                'description': item.description,
                'quantity': item.quantity,
                'unit_price': item.unit_price,
                'vat_rate': item.vat_rate,
                'line_total': item.line_total,
            }
            for item in invoice.items
        ],
    }
    
    # Prepare user/business data
    user_data = {
        'business_name': current_user.business_name or 'Invoice',
        'email': current_user.email,
        'phone': current_user.phone,
        'address': current_user.address,
        'vat_number': current_user.vat_number,
    }
    
    # Prepare client data
    client_data = None
    if client:
        client_data = {
            'name': client.name,
            'email': client.email,
            'phone': client.phone,
            'address': client.address,
            'vat_number': client.vat_number,
        }
    
    # Generate PDF
    pdf_bytes = pdf_generator.generate(
        invoice_data=invoice_data,
        user_data=user_data,
        client_data=client_data,
    )
    
    # Return PDF response
    filename = f"invoice_{invoice.invoice_number}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
        },
    )


@router.get("/{invoice_id}/qr")
async def get_invoice_qr_code(
    invoice_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate ZATCA-compliant QR code for invoice
    """
    # Get invoice
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.user_id == current_user.id,
    ).first()
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )
    
    # Check if user has VAT number
    if not current_user.vat_number:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="VAT number required for ZATCA QR code generation",
        )
    
    # Generate QR code
    qr_bytes = qr_generator.generate_qr_code(
        seller_name=current_user.business_name or "Business",
        vat_number=current_user.vat_number,
        timestamp=datetime.fromisoformat(invoice.created_at) if isinstance(invoice.created_at, str) else invoice.created_at,
        total_with_vat=invoice.total,
        vat_amount=invoice.vat_amount,
    )
    
    return Response(
        content=qr_bytes,
        media_type="image/png",
        headers={
            "Content-Disposition": f'inline; filename="qr_{invoice.invoice_number}.png"',
        },
    )
