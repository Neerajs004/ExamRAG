from datetime import datetime
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text
from app.models.database import Base


class DocumentModel(Base):
    """PostgreSQL model for uploaded PDF metadata."""
    __tablename__ = "documents"

    id = Column(String, primary_key=True, index=True)
    filename = Column(String, nullable=False, index=True)
    file_path = Column(String, nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    page_count = Column(Integer, nullable=False, default=0)
    chunk_count = Column(Integer, nullable=False, default=0)
    indexed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
