
"""
Pydantic schemas for the SupportFlow HTTP API.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.documents.schemas import (
    DocumentFormat,
    DocumentQualityReport,
)
from app.rag.schemas import RAGAnswer


class DocumentUploadResponse(BaseModel):
    """Response returned after a document is successfully indexed."""

    source_name: str
    source_format: DocumentFormat
    document_fingerprint: str
    indexed_chunk_count: int = Field(ge=0)
    quality_report: DocumentQualityReport


class DocumentListItem(BaseModel):
    """Metadata for a document displayed in the dashboard."""

    id: UUID
    original_filename: str
    file_format: str
    content_type: str | None
    file_size_bytes: int
    indexing_status: str
    indexed_chunk_count: int
    indexing_error: str | None
    indexed_at: datetime | None
    created_at: datetime


class DocumentListResponse(BaseModel):
    """Collection of documents belonging to a workspace."""

    documents: list[DocumentListItem]
    total: int


class DocumentDeleteResponse(BaseModel):
    """Result of deleting a document and its indexed chunks."""

    id: UUID
    original_filename: str
    deleted_chunk_count: int
    message: str


class ChatRequest(BaseModel):
    """Request containing a customer's question."""

    question: str = Field(min_length=1, max_length=4000)


class ChatResponse(RAGAnswer):
    """Response containing an answer and its source references."""
