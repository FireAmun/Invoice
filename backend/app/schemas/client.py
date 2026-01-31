"""
Client Schemas

Pydantic models for client-related requests and responses.
"""

from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


class ClientCreate(BaseModel):
    """Schema for creating a new client."""
    name: str = Field(..., min_length=1, max_length=255)
    name_ar: Optional[str] = Field(None, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    vat_number: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = None
    address_ar: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    country: Optional[str] = Field("Saudi Arabia", max_length=100)


class ClientUpdate(BaseModel):
    """Schema for updating a client."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    name_ar: Optional[str] = Field(None, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    vat_number: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = None
    address_ar: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    country: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None


class ClientResponse(BaseModel):
    """Schema for client response."""
    id: str
    name: str
    name_ar: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    vat_number: Optional[str] = None
    address: Optional[str] = None
    address_ar: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    is_active: bool
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True


class ClientListResponse(BaseModel):
    """Schema for paginated client list response."""
    items: List[ClientResponse]
    total: int
    page: int
    page_size: int
    pages: int
