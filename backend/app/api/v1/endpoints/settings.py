"""
User Settings API Endpoints
Sprint 4: User profile and invoice settings
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
import os
import uuid

from app.api.deps import get_db, get_current_user
from app.models.user import User, UserSettings
from app.core.config import settings

router = APIRouter()


class UserProfileUpdate(BaseModel):
    business_name: Optional[str] = None
    business_name_ar: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    address_ar: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    vat_number: Optional[str] = None
    website: Optional[str] = None


class UserSettingsUpdate(BaseModel):
    invoice_prefix: Optional[str] = None
    next_invoice_number: Optional[int] = None
    default_currency: Optional[str] = None
    default_vat_rate: Optional[float] = None
    default_payment_terms_days: Optional[int] = None
    default_notes: Optional[str] = None


class UserProfileResponse(BaseModel):
    id: str
    email: str
    business_name: Optional[str]
    business_name_ar: Optional[str]
    phone: Optional[str]
    address: Optional[str]
    address_ar: Optional[str]
    city: Optional[str]
    country: Optional[str]
    vat_number: Optional[str]
    website: Optional[str]
    logo_path: Optional[str]
    
    class Config:
        from_attributes = True


class UserSettingsResponse(BaseModel):
    invoice_prefix: str
    next_invoice_number: int
    default_currency: str
    default_vat_rate: float
    default_payment_terms_days: int
    default_notes: Optional[str]
    
    class Config:
        from_attributes = True


@router.get("/profile", response_model=UserProfileResponse)
async def get_profile(
    current_user: User = Depends(get_current_user),
):
    """Get current user profile"""
    return current_user


@router.put("/profile", response_model=UserProfileResponse)
async def update_profile(
    profile_data: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update user profile"""
    update_data = profile_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    db.commit()
    db.refresh(current_user)
    
    return current_user


@router.post("/logo")
async def upload_logo(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload business logo"""
    # Validate file type
    allowed_types = ['image/png', 'image/jpeg', 'image/jpg', 'image/svg+xml']
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PNG, JPEG, and SVG images are allowed",
        )
    
    # Validate size (max 2MB)
    content = await file.read()
    if len(content) > 2 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File too large. Maximum size is 2MB.",
        )
    
    # Save logo
    upload_dir = os.path.join(settings.UPLOAD_DIR, 'logos')
    os.makedirs(upload_dir, exist_ok=True)
    
    ext = os.path.splitext(file.filename)[1]
    filename = f"{current_user.id}_{uuid.uuid4().hex[:8]}{ext}"
    filepath = os.path.join(upload_dir, filename)
    
    with open(filepath, 'wb') as f:
        f.write(content)
    
    # Update user
    current_user.logo_path = filepath
    db.commit()
    
    return {"message": "Logo uploaded successfully", "path": filepath}


@router.delete("/logo")
async def delete_logo(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete business logo"""
    if current_user.logo_path and os.path.exists(current_user.logo_path):
        os.remove(current_user.logo_path)
    
    current_user.logo_path = None
    db.commit()
    
    return {"message": "Logo deleted successfully"}


@router.get("/invoice-settings", response_model=UserSettingsResponse)
async def get_invoice_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get invoice settings"""
    user_settings = db.query(UserSettings).filter(
        UserSettings.user_id == current_user.id
    ).first()
    
    if not user_settings:
        # Create default settings
        user_settings = UserSettings(
            user_id=current_user.id,
            invoice_prefix="INV-",
            next_invoice_number=1,
            default_currency="SAR",
            default_vat_rate=15.0,
            default_payment_terms_days=30,
        )
        db.add(user_settings)
        db.commit()
        db.refresh(user_settings)
    
    return user_settings


@router.put("/invoice-settings", response_model=UserSettingsResponse)
async def update_invoice_settings(
    settings_data: UserSettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update invoice settings"""
    user_settings = db.query(UserSettings).filter(
        UserSettings.user_id == current_user.id
    ).first()
    
    if not user_settings:
        user_settings = UserSettings(user_id=current_user.id)
        db.add(user_settings)
    
    update_data = settings_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user_settings, field, value)
    
    db.commit()
    db.refresh(user_settings)
    
    return user_settings
