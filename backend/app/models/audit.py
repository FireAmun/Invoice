"""
Audit Log Model

Tracks all significant user actions for security and debugging.
Essential for compliance and accountability.
"""

from datetime import datetime
from sqlalchemy import Column, String, Text, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.security import generate_uuid


class AuditLog(Base):
    """
    Audit log model.
    
    Records all significant actions performed in the system.
    Used for security auditing, debugging, and compliance.
    """
    __tablename__ = "audit_logs"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    # Action Details
    action = Column(String(50), nullable=False)  # login, create_invoice, update_invoice, delete_invoice, export_pdf
    entity_type = Column(String(50), nullable=True)  # invoice, client, user
    entity_id = Column(String(36), nullable=True)  # ID of affected entity
    
    # Context
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    user_agent = Column(String(500), nullable=True)
    details = Column(Text, nullable=True)  # JSON with additional context
    
    # Timestamp
    created_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    
    # Indexes
    __table_args__ = (
        Index("idx_audit_logs_user_id", "user_id"),
        Index("idx_audit_logs_created_at", "created_at"),
        Index("idx_audit_logs_entity", "entity_type", "entity_id"),
    )
    
    def __repr__(self):
        return f"<AuditLog {self.action} at {self.created_at}>"
