"""
QR Code Generator Service for ZATCA Compliance
Sprint 6: Generate ZATCA-compliant QR codes
"""
import io
import os
import base64
from datetime import datetime
from typing import Optional
import qrcode
from qrcode.constants import ERROR_CORRECT_M


class ZATCAQRGenerator:
    """
    Generate ZATCA-compliant QR codes for Saudi e-invoicing
    
    ZATCA QR code contains TLV (Tag-Length-Value) encoded data:
    - Tag 1: Seller's Name
    - Tag 2: VAT Registration Number
    - Tag 3: Invoice Timestamp (ISO 8601)
    - Tag 4: Invoice Total (with VAT)
    - Tag 5: VAT Amount
    """
    
    @staticmethod
    def _encode_tlv(tag: int, value: str) -> bytes:
        """Encode a single TLV field"""
        value_bytes = value.encode('utf-8')
        return bytes([tag, len(value_bytes)]) + value_bytes
    
    def generate_zatca_data(
        self,
        seller_name: str,
        vat_number: str,
        timestamp: datetime,
        total_with_vat: float,
        vat_amount: float,
    ) -> str:
        """
        Generate ZATCA-compliant TLV-encoded data as Base64 string
        
        Args:
            seller_name: Business name
            vat_number: 15-digit VAT registration number
            timestamp: Invoice timestamp
            total_with_vat: Total amount including VAT
            vat_amount: VAT amount
        
        Returns:
            Base64-encoded TLV data string
        """
        tlv_data = b''
        
        # Tag 1: Seller Name
        tlv_data += self._encode_tlv(1, seller_name)
        
        # Tag 2: VAT Registration Number
        tlv_data += self._encode_tlv(2, vat_number)
        
        # Tag 3: Timestamp (ISO 8601 format)
        tlv_data += self._encode_tlv(3, timestamp.isoformat())
        
        # Tag 4: Total with VAT
        tlv_data += self._encode_tlv(4, f"{total_with_vat:.2f}")
        
        # Tag 5: VAT Amount
        tlv_data += self._encode_tlv(5, f"{vat_amount:.2f}")
        
        return base64.b64encode(tlv_data).decode('utf-8')
    
    def generate_qr_code(
        self,
        seller_name: str,
        vat_number: str,
        timestamp: datetime,
        total_with_vat: float,
        vat_amount: float,
        output_path: Optional[str] = None,
    ) -> bytes:
        """
        Generate ZATCA QR code image
        
        Args:
            seller_name: Business name
            vat_number: 15-digit VAT registration number
            timestamp: Invoice timestamp
            total_with_vat: Total amount including VAT
            vat_amount: VAT amount
            output_path: Optional path to save the QR code image
        
        Returns:
            PNG image as bytes
        """
        # Generate ZATCA data
        zatca_data = self.generate_zatca_data(
            seller_name=seller_name,
            vat_number=vat_number,
            timestamp=timestamp,
            total_with_vat=total_with_vat,
            vat_amount=vat_amount,
        )
        
        # Create QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=ERROR_CORRECT_M,
            box_size=10,
            border=4,
        )
        qr.add_data(zatca_data)
        qr.make(fit=True)
        
        # Generate image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save to bytes
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        image_bytes = buffer.getvalue()
        
        # Optionally save to file
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'wb') as f:
                f.write(image_bytes)
        
        return image_bytes
    
    def generate_qr_base64(
        self,
        seller_name: str,
        vat_number: str,
        timestamp: datetime,
        total_with_vat: float,
        vat_amount: float,
    ) -> str:
        """
        Generate ZATCA QR code as Base64 string for embedding in HTML/JSON
        
        Returns:
            Base64-encoded PNG image string
        """
        image_bytes = self.generate_qr_code(
            seller_name=seller_name,
            vat_number=vat_number,
            timestamp=timestamp,
            total_with_vat=total_with_vat,
            vat_amount=vat_amount,
        )
        return base64.b64encode(image_bytes).decode('utf-8')


# Singleton instance
qr_generator = ZATCAQRGenerator()
