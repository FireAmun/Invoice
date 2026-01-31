"""
OCR Processing API Endpoints
Sprint 5: Image upload and text extraction
"""
import os
import shutil
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.core.config import settings

router = APIRouter()


class OCRResult(BaseModel):
    raw_text: str
    potential_total: Optional[float]
    potential_vat: Optional[float]
    potential_date: Optional[str]
    potential_invoice_number: Optional[str]
    detected_items: list
    confidence_score: float


@router.post("/extract", response_model=OCRResult)
async def extract_from_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Extract invoice data from an uploaded image
    
    Supported formats: PNG, JPG, JPEG
    """
    # Validate file type
    allowed_types = ['image/png', 'image/jpeg', 'image/jpg']
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type {file.content_type} not supported. Use PNG or JPEG.",
        )
    
    # Validate file size (max 10MB)
    max_size = 10 * 1024 * 1024
    content = await file.read()
    if len(content) > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File too large. Maximum size is 10MB.",
        )
    
    # Save file temporarily
    upload_dir = os.path.join(settings.UPLOAD_DIR, 'ocr_temp')
    os.makedirs(upload_dir, exist_ok=True)
    
    temp_path = os.path.join(upload_dir, f"{current_user.id}_{file.filename}")
    
    try:
        with open(temp_path, 'wb') as f:
            f.write(content)
        
        # Import OCR service (lazy load due to heavy dependencies)
        from app.services.ocr_service import ocr_service
        
        # Extract data
        result = ocr_service.extract_invoice_data(temp_path)
        
        return OCRResult(
            raw_text=result.get('raw_text', ''),
            potential_total=result.get('potential_total'),
            potential_vat=result.get('potential_vat'),
            potential_date=result.get('potential_date'),
            potential_invoice_number=result.get('potential_invoice_number'),
            detected_items=result.get('detected_items', []),
            confidence_score=result.get('confidence_score', 0),
        )
    
    finally:
        # Cleanup temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
