"""
User Schemas

Pydantic models for user-related requests and responses.
Handles validation and serialization.
"""

from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Schema for user registration."""
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    business_name: str = Field(..., min_length=1, max_length=255)
    business_name_ar: Optional[str] = Field(None, max_length=255)
    vat_number: Optional[str] = Field(None, max_length=20, pattern=r"^[0-9]{15}$")
    address: Optional[str] = None
    address_ar: Optional[str] = None
    phone: Optional[str] = Field(None, max_length=20)


class UserUpdate(BaseModel):
    """Schema for updating user profile."""
    business_name: Optional[str] = Field(None, min_length=1, max_length=255)
    business_name_ar: Optional[str] = Field(None, max_length=255)
    vat_number: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = None
    address_ar: Optional[str] = None
    phone: Optional[str] = Field(None, max_length=20)


class UserResponse(BaseModel):
    """Schema for user response."""
    id: str
    email: str
    business_name: str
    business_name_ar: Optional[str] = None
    vat_number: Optional[str] = None
    address: Optional[str] = None
    address_ar: Optional[str] = None
    phone: Optional[str] = None
    logo_path: Optional[str] = None
    is_active: bool
    created_at: str
    
    class Config:
        from_attributes = True


class UserSettingsResponse(BaseModel):
    """Schema for user settings response."""
    id: str
    invoice_prefix: str
    next_invoice_number: int
    default_vat_rate: str
    default_currency: str
    default_payment_terms: Optional[int] = None
    language: str
    date_format: str
    
    class Config:
        from_attributes = True


class UserSettingsUpdate(BaseModel):
    """Schema for updating user settings."""
    invoice_prefix: Optional[str] = Field(None, max_length=10)
    default_vat_rate: Optional[str] = None
    default_currency: Optional[str] = Field(None, max_length=3)
    default_payment_terms: Optional[int] = Field(None, ge=0, le=365)
    language: Optional[str] = Field(None, pattern=r"^(en|ar)$")
    date_format: Optional[str] = Field(None, max_length=20)
