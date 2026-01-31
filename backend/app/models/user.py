"""
User Model

Stores user accounts and business information.
Business info is used on generated invoices.
"""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.security import generate_uuid


class User(Base):
    """
    User account model.
    
    Stores authentication credentials and business information
    that appears on generated invoices.
    """
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    # Business Information (appears on invoices)
    business_name = Column(String(255), nullable=False)
    business_name_ar = Column(String(255), nullable=True)  # Arabic name
    vat_number = Column(String(20), nullable=True)  # Saudi VAT registration
    address = Column(Text, nullable=True)
    address_ar = Column(Text, nullable=True)  # Arabic address
    phone = Column(String(20), nullable=True)
    logo_path = Column(String(500), nullable=True)  # Path to uploaded logo
    
    # Account Status
    is_active = Column(Integer, nullable=False, default=1)  # 0=disabled, 1=active
    
    # Timestamps
    created_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    updated_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    
    # Relationships
    settings = relationship("UserSettings", back_populates="user", uselist=False, cascade="all, delete-orphan")
    clients = relationship("Client", back_populates="user", cascade="all, delete-orphan")
    invoices = relationship("Invoice", back_populates="user", cascade="all, delete-orphan")
    uploads = relationship("UploadReference", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")
    
    def __repr__(self):
        return f"<User {self.email}>"


class UserSettings(Base):
    """
    User settings model.
    
    Stores user-specific preferences for invoice generation
    and display. Separated from User table to keep it focused.
    """
    __tablename__ = "user_settings"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Invoice Preferences
    invoice_prefix = Column(String(10), nullable=False, default="INV")
    next_invoice_number = Column(Integer, nullable=False, default=1)
    default_vat_rate = Column(String(10), nullable=False, default="15.0")  # Stored as string for precision
    default_currency = Column(String(3), nullable=False, default="SAR")
    default_payment_terms = Column(Integer, nullable=True, default=30)  # Days
    
    # Display Preferences
    language = Column(String(5), nullable=False, default="en")  # en, ar
    date_format = Column(String(20), nullable=False, default="YYYY-MM-DD")
    
    # Timestamps
    created_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    updated_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    
    # Relationships
    user = relationship("User", back_populates="settings")
    
    def __repr__(self):
        return f"<UserSettings for user {self.user_id}>"
