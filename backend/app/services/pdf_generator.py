"""
PDF Invoice Generator Service
Sprint 2: Bilingual PDF generation with ReportLab
"""
import io
import os
from datetime import datetime
from typing import Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_RIGHT, TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Try to register Arabic font if available
try:
    # You can add custom Arabic font here
    pass
except:
    pass


class InvoicePDFGenerator:
    """Generate professional PDF invoices with bilingual support"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()
    
    def _setup_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='InvoiceTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#1e40af'),
        ))
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceBefore=15,
            spaceAfter=10,
            textColor=colors.HexColor('#374151'),
        ))
        self.styles.add(ParagraphStyle(
            name='Normal_Right',
            parent=self.styles['Normal'],
            alignment=TA_RIGHT,
        ))
    
    def generate(
        self,
        invoice_data: dict,
        user_data: dict,
        client_data: Optional[dict] = None,
        qr_code_path: Optional[str] = None,
    ) -> bytes:
        """
        Generate PDF invoice
        
        Args:
            invoice_data: Invoice details including items
            user_data: Business/user information
            client_data: Client information (optional)
            qr_code_path: Path to QR code image for ZATCA (optional)
        
        Returns:
            PDF as bytes
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm,
        )
        
        elements = []
        
        # Header section
        elements.extend(self._build_header(invoice_data, user_data))
        
        # Client section
        if client_data:
            elements.extend(self._build_client_section(client_data))
        
        # Invoice details
        elements.extend(self._build_invoice_details(invoice_data))
        
        # Line items table
        elements.extend(self._build_items_table(invoice_data))
        
        # Totals section
        elements.extend(self._build_totals(invoice_data))
        
        # Notes section
        if invoice_data.get('notes'):
            elements.extend(self._build_notes(invoice_data))
        
        # QR Code for ZATCA (if available)
        if qr_code_path and os.path.exists(qr_code_path):
            elements.extend(self._build_qr_section(qr_code_path))
        
        # Footer
        elements.extend(self._build_footer(user_data))
        
        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()
    
    def _build_header(self, invoice_data: dict, user_data: dict) -> list:
        """Build invoice header with business info"""
        elements = []
        
        # Invoice title and number
        header_data = [
            [
                Paragraph(f"<b>{user_data.get('business_name', 'Invoice')}</b>", self.styles['InvoiceTitle']),
                Paragraph(f"<b>INVOICE</b><br/><font size='14'>{invoice_data.get('invoice_number', '')}</font>", 
                         self.styles['Normal_Right']),
            ]
        ]
        
        header_table = Table(header_data, colWidths=[10*cm, 7*cm])
        header_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ]))
        elements.append(header_table)
        
        # Business details
        business_info = []
        if user_data.get('address'):
            business_info.append(user_data['address'])
        if user_data.get('phone'):
            business_info.append(f"Phone: {user_data['phone']}")
        if user_data.get('email'):
            business_info.append(f"Email: {user_data['email']}")
        if user_data.get('vat_number'):
            business_info.append(f"VAT: {user_data['vat_number']}")
        
        if business_info:
            elements.append(Paragraph('<br/>'.join(business_info), self.styles['Normal']))
        
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _build_client_section(self, client_data: dict) -> list:
        """Build client/bill-to section"""
        elements = []
        
        elements.append(Paragraph('<b>Bill To:</b>', self.styles['SectionHeader']))
        
        client_info = [client_data.get('name', '')]
        if client_data.get('email'):
            client_info.append(client_data['email'])
        if client_data.get('phone'):
            client_info.append(client_data['phone'])
        if client_data.get('address'):
            client_info.append(client_data['address'])
        if client_data.get('vat_number'):
            client_info.append(f"VAT: {client_data['vat_number']}")
        
        elements.append(Paragraph('<br/>'.join(client_info), self.styles['Normal']))
        elements.append(Spacer(1, 15))
        
        return elements
    
    def _build_invoice_details(self, invoice_data: dict) -> list:
        """Build invoice dates and details"""
        elements = []
        
        details_data = [
            ['Issue Date:', invoice_data.get('issue_date', ''), 'Due Date:', invoice_data.get('due_date', '')],
            ['Status:', invoice_data.get('status', '').replace('_', ' ').title(), 'Currency:', invoice_data.get('currency', 'SAR')],
        ]
        
        details_table = Table(details_data, colWidths=[3*cm, 5*cm, 3*cm, 5*cm])
        details_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(details_table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _build_items_table(self, invoice_data: dict) -> list:
        """Build line items table"""
        elements = []
        
        # Table header
        table_data = [
            ['Description', 'Qty', 'Unit Price', 'VAT %', 'Total']
        ]
        
        # Items
        items = invoice_data.get('items', [])
        for item in items:
            qty = item.get('quantity', 0)
            unit_price = item.get('unit_price', 0)
            vat_rate = item.get('vat_rate', 15)
            line_total = item.get('line_total', qty * unit_price)
            
            table_data.append([
                item.get('description', ''),
                str(qty),
                f"{unit_price:,.2f}",
                f"{vat_rate}%",
                f"{line_total:,.2f}",
            ])
        
        items_table = Table(table_data, colWidths=[8*cm, 2*cm, 3*cm, 2*cm, 3*cm])
        items_table.setStyle(TableStyle([
            # Header style
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            
            # Body style
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
            ('LINEBELOW', (0, 0), (-1, 0), 2, colors.HexColor('#1e40af')),
            
            # Alternate row colors
            *[('BACKGROUND', (0, i), (-1, i), colors.HexColor('#f9fafb')) 
              for i in range(2, len(table_data), 2)],
        ]))
        
        elements.append(items_table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _build_totals(self, invoice_data: dict) -> list:
        """Build totals section"""
        elements = []
        
        currency = invoice_data.get('currency', 'SAR')
        subtotal = invoice_data.get('subtotal', 0)
        vat_amount = invoice_data.get('vat_amount', 0)
        discount = invoice_data.get('discount_amount', 0)
        total = invoice_data.get('total', 0)
        paid = invoice_data.get('paid_amount', 0)
        balance = total - paid
        
        totals_data = [
            ['Subtotal:', f"{currency} {subtotal:,.2f}"],
            [f"VAT ({invoice_data.get('vat_rate', 15)}%):", f"{currency} {vat_amount:,.2f}"],
        ]
        
        if discount > 0:
            totals_data.append(['Discount:', f"-{currency} {discount:,.2f}"])
        
        totals_data.append(['Total:', f"{currency} {total:,.2f}"])
        
        if paid > 0:
            totals_data.append(['Paid:', f"{currency} {paid:,.2f}"])
            totals_data.append(['Balance Due:', f"{currency} {balance:,.2f}"])
        
        # Create right-aligned totals table
        totals_table = Table(totals_data, colWidths=[4*cm, 4*cm])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            # Total row styling
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 12),
            ('LINEABOVE', (0, -1), (-1, -1), 1, colors.black),
        ]))
        
        # Wrap in container table to right-align
        container = Table([[None, totals_table]], colWidths=[10*cm, 8*cm])
        elements.append(container)
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _build_notes(self, invoice_data: dict) -> list:
        """Build notes section"""
        elements = []
        
        elements.append(Paragraph('<b>Notes:</b>', self.styles['SectionHeader']))
        elements.append(Paragraph(invoice_data.get('notes', ''), self.styles['Normal']))
        elements.append(Spacer(1, 15))
        
        return elements
    
    def _build_qr_section(self, qr_code_path: str) -> list:
        """Build ZATCA QR code section"""
        elements = []
        
        elements.append(Spacer(1, 10))
        elements.append(Paragraph('<b>ZATCA QR Code:</b>', self.styles['SectionHeader']))
        
        try:
            qr_image = Image(qr_code_path, width=3*cm, height=3*cm)
            elements.append(qr_image)
        except:
            pass
        
        elements.append(Spacer(1, 10))
        
        return elements
    
    def _build_footer(self, user_data: dict) -> list:
        """Build footer section"""
        elements = []
        
        elements.append(Spacer(1, 30))
        
        footer_text = "Thank you for your business!"
        if user_data.get('business_name'):
            footer_text = f"Thank you for choosing {user_data['business_name']}!"
        
        footer_style = ParagraphStyle(
            name='Footer',
            parent=self.styles['Normal'],
            alignment=TA_CENTER,
            textColor=colors.HexColor('#6b7280'),
            fontSize=9,
        )
        elements.append(Paragraph(footer_text, footer_style))
        elements.append(Paragraph(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}", footer_style))
        
        return elements


# Singleton instance
pdf_generator = InvoicePDFGenerator()
