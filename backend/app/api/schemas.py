"""
Pydantic schemas for the SupportFlow HTTP API.

These schemas define the data exchanged between the frontend
and backend. They are separate from internal document schemas.
"""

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


class ChatRequest(BaseModel):
    """Request containing a customer's question."""

    question: str = Field(min_length=1, max_length=4000)


class ChatResponse(RAGAnswer):
    """Response containing an answer and its source references."""