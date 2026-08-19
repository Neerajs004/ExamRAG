from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class DocumentChunkMetadata(BaseModel):
    """Metadata schema attached to every text chunk."""
    document_id: str
    document_name: str
    page_number: int
    chunk_id: str
    source_type: str = "pdf"
    section: Optional[str] = None


class DocumentChunk(BaseModel):
    """Schema representing an extracted document chunk."""
    chunk_id: str
    text: str
    metadata: DocumentChunkMetadata


class DocumentUploadResponse(BaseModel):
    """Response returned after uploading and processing a PDF document."""
    document_id: str
    filename: str
    file_size_bytes: int
    page_count: int
    chunk_count: int
    indexed: bool = True
    created_at: datetime
    message: str = "Document successfully ingested and indexed."


class DocumentInfo(BaseModel):
    """Document summary info model."""
    document_id: str
    filename: str
    file_size_bytes: int
    page_count: int
    chunk_count: int
    indexed: bool
    created_at: datetime


class DocumentListResponse(BaseModel):
    """Response returned when fetching documents list."""
    total_documents: int
    total_chunks: int
    documents: List[DocumentInfo]
