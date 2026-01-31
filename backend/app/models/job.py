"""
Background Job Model

Simple job queue for async processing using SQLite.
Used for PDF generation, OCR processing, and bulk exports.
"""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Text, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.security import generate_uuid


class BackgroundJob(Base):
    """
    Background job model.
    
    Implements a simple job queue backed by SQLite.
    Suitable for single-server deployments.
    """
    __tablename__ = "background_jobs"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    
    # Job Definition
    job_type = Column(String(50), nullable=False)  # generate_pdf, run_ocr, bulk_export
    payload = Column(Text, nullable=False)  # JSON with job parameters
    
    # Status
    status = Column(String(20), nullable=False, default="pending")  # pending, processing, completed, failed
    attempts = Column(Integer, nullable=False, default=0)
    max_attempts = Column(Integer, nullable=False, default=3)
    
    # Results
    result = Column(Text, nullable=True)  # JSON with result or error
    error_message = Column(Text, nullable=True)
    
    # Scheduling
    scheduled_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    started_at = Column(String(26), nullable=True)
    completed_at = Column(String(26), nullable=True)
    
    # Context
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    
    # Timestamps
    created_at = Column(String(26), nullable=False, default=lambda: datetime.utcnow().isoformat())
    
    # Indexes
    __table_args__ = (
        Index("idx_background_jobs_status", "status", "scheduled_at"),
        Index("idx_background_jobs_user_id", "user_id"),
    )
    
    def __repr__(self):
        return f"<BackgroundJob {self.job_type} - {self.status}>"
