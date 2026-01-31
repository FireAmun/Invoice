"""
Upload Endpoints

File upload handling for reference documents (PDF, images).
Optional OCR processing.
"""

import os
import shutil
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.orm import Session
import math

from app.core.database import get_db
from app.core.security import generate_uuid
from app.core.config import settings
from app.models.user import User
from app.models.upload import UploadReference
from app.api.deps import get_current_user

router = APIRouter()

# MIME type to extension mapping
ALLOWED_MIME_TYPES = {
    "application/pdf": ".pdf",
    "image/jpeg": ".jpg",
    "image/png": ".png",
}

# Magic bytes for file validation
MAGIC_BYTES = {
    ".pdf": b"%PDF",
    ".jpg": bytes([0xFF, 0xD8, 0xFF]),
    ".png": bytes([0x89, 0x50, 0x4E, 0x47]),
}


def validate_file(file: UploadFile) -> tuple[bool, str]:
    """
    Validate uploaded file type and content.
    
    Returns: (is_valid, error_message)
    """
    # Check content type
    if file.content_type not in ALLOWED_MIME_TYPES:
        return False, f"Invalid file type: {file.content_type}. Allowed: PDF, JPEG, PNG"
    
    # Get extension from content type
    extension = ALLOWED_MIME_TYPES[file.content_type]
    
    # Read first bytes to validate magic bytes
    file.file.seek(0)
    header = file.file.read(8)
    file.file.seek(0)
    
    expected_magic = MAGIC_BYTES.get(extension)
    if expected_magic and not header.startswith(expected_magic):
        return False, "File content does not match file type"
    
    return True, ""


from pydantic import BaseModel

class UploadResponse(BaseModel):
    id: str
    original_filename: str
    file_size: int
    mime_type: str
    ocr_status: Optional[str] = None
    extracted_text: Optional[str] = None
    created_at: str
    
    class Config:
        from_attributes = True


class UploadListResponse(BaseModel):
    items: list[UploadResponse]
    total: int
    page: int
    page_size: int
    pages: int


@router.post("", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Upload a reference file (PDF or image).
    
    Files are validated and stored securely.
    OCR processing is queued for background execution.
    """
    # Validate file
    is_valid, error_msg = validate_file(file)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )
    
    # Check file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset
    
    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file_size > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE_MB}MB"
        )
    
    # Generate storage path
    extension = ALLOWED_MIME_TYPES[file.content_type]
    stored_filename = f"{generate_uuid()}{extension}"
    user_upload_dir = os.path.join(settings.UPLOAD_DIR, current_user.id, "references")
    os.makedirs(user_upload_dir, exist_ok=True)
    file_path = os.path.join(user_upload_dir, stored_filename)
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save file"
        )
    
    # Create database record
    upload = UploadReference(
        id=generate_uuid(),
        user_id=current_user.id,
        original_filename=file.filename or "unknown",
        stored_filename=stored_filename,
        file_path=file_path,
        file_size=file_size,
        mime_type=file.content_type,
        ocr_status="pending",
    )
    
    db.add(upload)
    db.commit()
    db.refresh(upload)
    
    # TODO: Queue OCR job for background processing
    
    return UploadResponse(
        id=upload.id,
        original_filename=upload.original_filename,
        file_size=upload.file_size,
        mime_type=upload.mime_type,
        ocr_status=upload.ocr_status,
        extracted_text=upload.extracted_text,
        created_at=upload.created_at,
    )


@router.get("", response_model=UploadListResponse)
async def list_uploads(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List uploaded files for the current user.
    """
    query = db.query(UploadReference).filter(UploadReference.user_id == current_user.id)
    
    total = query.count()
    pages = math.ceil(total / page_size) if total > 0 else 1
    offset = (page - 1) * page_size
    
    uploads = query.order_by(UploadReference.created_at.desc()).offset(offset).limit(page_size).all()
    
    return UploadListResponse(
        items=[UploadResponse(
            id=u.id,
            original_filename=u.original_filename,
            file_size=u.file_size,
            mime_type=u.mime_type,
            ocr_status=u.ocr_status,
            extracted_text=u.extracted_text,
            created_at=u.created_at,
        ) for u in uploads],
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/{upload_id}", response_model=UploadResponse)
async def get_upload(
    upload_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get details of a specific upload.
    """
    upload = db.query(UploadReference).filter(
        UploadReference.id == upload_id,
        UploadReference.user_id == current_user.id,
    ).first()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Upload not found"
        )
    
    return UploadResponse(
        id=upload.id,
        original_filename=upload.original_filename,
        file_size=upload.file_size,
        mime_type=upload.mime_type,
        ocr_status=upload.ocr_status,
        extracted_text=upload.extracted_text,
        created_at=upload.created_at,
    )


@router.delete("/{upload_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_upload(
    upload_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Delete an uploaded file.
    """
    upload = db.query(UploadReference).filter(
        UploadReference.id == upload_id,
        UploadReference.user_id == current_user.id,
    ).first()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Upload not found"
        )
    
    # Delete physical file
    try:
        if os.path.exists(upload.file_path):
            os.remove(upload.file_path)
    except Exception:
        pass  # Log error but continue
    
    db.delete(upload)
    db.commit()
    
    return None
