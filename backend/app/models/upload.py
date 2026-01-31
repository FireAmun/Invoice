"""
Upload Reference Model

Stores uploaded PDF/image reference files.
Supports optional OCR text extraction for manual review.
"""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Text, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.security import generate_uuid


class UploadReference(Base):
    """
    Upload reference model.
    
    Stores metadata about uploaded files (PDF, images)
    that can be used as reference when creating invoices.
    Supports optional OCR text extraction.
    """
    __tablename__ = "upload_references"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # File Information
    original_filename = Column(String(255), nullable=False)  # Original upload name
    stored_filename = Column(String(255), nullable=False)  # UUID-based filename
    file_path = Column(String(500), nullable=False)  # Full storage path
    file_size = Column(Integer, nullable=False)  # Bytes
    mime_type = Column(String(100), nullable=False)  # application/pdf, image/jpeg
    
    # OCR Extraction (optional)
    extracted_text = Column(Text, nullable=True)  # Raw OCR output
    ocr_status = Column(String(20), nullable=True, default="pending")  # pending, processing, completed, failed, skipped
    ocr_processed_at = Column(String(26), nullable=True)
    
    # Timestamps
    created_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    
    # Relationships
    user = relationship("User", back_populates="uploads")
    invoices = relationship("Invoice", back_populates="reference_upload")
    
    # Indexes
    __table_args__ = (
        Index("idx_upload_references_user_id", "user_id"),
    )
    
    def __repr__(self):
        return f"<UploadReference {self.original_filename}>"
