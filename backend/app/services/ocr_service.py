"""
OCR Service for Invoice/Receipt Processing
Sprint 5: Extract text from images using EasyOCR
"""
import re
import os
from typing import Optional, List, Dict, Any
from datetime import datetime


class OCRService:
    """
    OCR service using EasyOCR for extracting invoice data from images
    Supports Arabic and English text recognition
    """
    
    def __init__(self):
        self._reader = None
    
    @property
    def reader(self):
        """Lazy load EasyOCR reader (heavy initialization)"""
        if self._reader is None:
            import easyocr
            # Support both Arabic and English
            self._reader = easyocr.Reader(['ar', 'en'], gpu=False)
        return self._reader
    
    def extract_text(self, image_path: str) -> List[Dict[str, Any]]:
        """
        Extract text from image
        
        Args:
            image_path: Path to the image file
        
        Returns:
            List of detected text with bounding boxes and confidence
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        results = self.reader.readtext(image_path)
        
        extracted = []
        for (bbox, text, confidence) in results:
            extracted.append({
                'text': text,
                'confidence': round(confidence, 3),
                'bbox': bbox,
            })
        
        return extracted
    
    def extract_invoice_data(self, image_path: str) -> Dict[str, Any]:
        """
        Extract and parse invoice data from image
        
        Args:
            image_path: Path to the image file
        
        Returns:
            Parsed invoice data with potential fields
        """
        raw_results = self.extract_text(image_path)
        
        # Combine all text
        all_text = ' '.join([r['text'] for r in raw_results])
        
        # Extract potential fields using patterns
        invoice_data = {
            'raw_text': all_text,
            'detected_items': [],
            'potential_total': None,
            'potential_vat': None,
            'potential_date': None,
            'potential_invoice_number': None,
            'confidence_score': 0,
        }
        
        # Try to find amounts (numbers with decimals)
        amounts = re.findall(r'\d{1,3}(?:,\d{3})*(?:\.\d{2})?', all_text)
        if amounts:
            # Assume largest amount might be total
            numeric_amounts = [float(a.replace(',', '')) for a in amounts]
            if numeric_amounts:
                invoice_data['potential_total'] = max(numeric_amounts)
        
        # Try to find dates
        date_patterns = [
            r'\d{4}[-/]\d{2}[-/]\d{2}',  # 2024-01-15
            r'\d{2}[-/]\d{2}[-/]\d{4}',  # 15-01-2024
            r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}',
        ]
        for pattern in date_patterns:
            match = re.search(pattern, all_text, re.IGNORECASE)
            if match:
                invoice_data['potential_date'] = match.group()
                break
        
        # Try to find invoice number
        inv_patterns = [
            r'(?:Invoice|Inv|INV)[#:\s]*(\w+[-/]?\d+)',
            r'(?:فاتورة)[#:\s]*(\w+[-/]?\d+)',
        ]
        for pattern in inv_patterns:
            match = re.search(pattern, all_text, re.IGNORECASE)
            if match:
                invoice_data['potential_invoice_number'] = match.group(1)
                break
        
        # Try to find VAT amount
        vat_patterns = [
            r'(?:VAT|ضريبة)[:\s]*(\d+(?:\.\d{2})?)',
            r'(?:Tax|الضريبة)[:\s]*(\d+(?:\.\d{2})?)',
        ]
        for pattern in vat_patterns:
            match = re.search(pattern, all_text, re.IGNORECASE)
            if match:
                invoice_data['potential_vat'] = float(match.group(1))
                break
        
        # Extract potential line items (lines with amounts)
        lines = all_text.split('\n')
        for line in lines:
            amount_match = re.search(r'(\d+(?:,\d{3})*(?:\.\d{2})?)\s*$', line)
            if amount_match:
                description = line[:amount_match.start()].strip()
                if description:
                    invoice_data['detected_items'].append({
                        'description': description,
                        'amount': float(amount_match.group(1).replace(',', '')),
                    })
        
        # Calculate confidence score
        fields_found = sum([
            1 if invoice_data['potential_total'] else 0,
            1 if invoice_data['potential_date'] else 0,
            1 if invoice_data['potential_invoice_number'] else 0,
            1 if invoice_data['potential_vat'] else 0,
            1 if invoice_data['detected_items'] else 0,
        ])
        invoice_data['confidence_score'] = fields_found / 5
        
        return invoice_data


# Singleton instance (lazy loaded)
ocr_service = OCRService()
