
"""
Document processing data structures.

These schemas define the common input and output contracts
used by all document loaders and ingestion services.

They are intentionally independent of databases and AI providers.
"""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class DocumentFormat(StrEnum):
    """Supported document formats."""

    MARKDOWN = "markdown"
    PDF = "pdf"


class ExtractedSection(BaseModel):
    """
    A section of extracted document content.

    PDF sections retain their original page number so that
    downstream RAG chunks can provide accurate citations.
    """

    text: str = Field(min_length=1)

    page_number: int | None = Field(
        default=None,
        ge=1,
    )

    heading: str | None = None


class ExtractedDocument(BaseModel):
    """
    Standardized output produced by a document loader.

    Different loaders must return this common structure,
    regardless of the original file format.
    """

    model_config = ConfigDict(extra="forbid")

    source_name: str

    source_format: DocumentFormat

    sections: list[ExtractedSection] = Field(
        min_length=1,
    )

    metadata: dict[str, str | int | float | bool] = Field(
        default_factory=dict,
    )



class DocumentChunk(BaseModel):
    """
    A processed document chunk ready for embedding and retrieval.

    Contains deterministic identifiers and source references
    to support duplicate detection and future RAG citations.
    """

    model_config = ConfigDict(extra="forbid")

    chunk_id: str

    document_fingerprint: str

    text: str = Field(min_length=1)

    chunk_index: int = Field(ge=0)

    source_name: str

    source_format: DocumentFormat

    page_number: int | None = Field(
        default=None,
        ge=1,
    )

    heading: str | None = None

    metadata: dict[str, str | int | float | bool] = Field(
        default_factory=dict,
    )


class DocumentQualityReport(BaseModel):
    """
    Describes the quality of extracted document content.

    Warnings identify potential extraction problems without
    automatically rejecting otherwise readable documents.
    """

    model_config = ConfigDict(extra="forbid")

    is_usable: bool

    character_count: int = Field(ge=0)

    section_count: int = Field(ge=0)

    replacement_character_count: int = Field(ge=0)

    pages_without_text: int = Field(ge=0)

    warnings: list[str] = Field(default_factory=list)


class DocumentIngestionResult(BaseModel):
    """
    Result of processing a document through the ingestion pipeline.

    Contains the document fingerprint, quality assessment
    and generated chunks ready for embedding.
    """

    model_config = ConfigDict(extra="forbid")

    source_name: str

    source_format: DocumentFormat

    document_fingerprint: str

    quality_report: DocumentQualityReport

    chunks: list[DocumentChunk] = Field(min_length=1)
