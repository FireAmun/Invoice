"""
Client Model

Stores customer/client information for invoices.
Clients are reusable across multiple invoices for auto-fill.
"""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Text, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.security import generate_uuid


class Client(Base):
    """
    Client/Customer model.
    
    Stores information about invoice recipients.
    Clients belong to a user and can be used across multiple invoices.
    """
    __tablename__ = "clients"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Client Information
    name = Column(String(255), nullable=False)
    name_ar = Column(String(255), nullable=True)  # Arabic name
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    vat_number = Column(String(20), nullable=True)  # Client's VAT number (B2B)
    
    # Address
    address = Column(Text, nullable=True)
    address_ar = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True, default="Saudi Arabia")
    
    # Status
    is_active = Column(Integer, nullable=False, default=1)
    
    # Timestamps
    created_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    updated_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    
    # Relationships
    user = relationship("User", back_populates="clients")
    invoices = relationship("Invoice", back_populates="client")
    
    # Indexes for common queries
    __table_args__ = (
        Index("idx_clients_user_id", "user_id"),
        Index("idx_clients_name", "user_id", "name"),
    )
    
    def __repr__(self):
        return f"<Client {self.name}>"
