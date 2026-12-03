
"""
Tests for paragraph-aware document chunking.

Covers paragraph grouping, chunk-size limits, overlap,
oversized paragraphs, PDF page references and invalid settings.
"""

import pytest

from app.documents.chunking.strategies import ParagraphChunker
from app.documents.schemas import (
    DocumentFormat,
    ExtractedDocument,
    ExtractedSection,
)


def create_document(
    text: str,
    page_number: int | None = None,
) -> ExtractedDocument:
    """Create a document for chunking tests."""

    return ExtractedDocument(
        source_name="test-policy.md",
        source_format=DocumentFormat.MARKDOWN,
        sections=[
            ExtractedSection(
                text=text,
                page_number=page_number,
            )
        ],
    )


def test_chunker_groups_paragraphs_that_fit():
    """Verify paragraphs are grouped when they fit within the limit."""

    document = create_document(
        "# Cancellation Policy\n\n"
        "Customers can cancel within 24 hours."
    )

    chunker = ParagraphChunker(
        chunk_size=100,
        chunk_overlap=0,
    )

    chunks = chunker.chunk_document(document)

    assert len(chunks) == 1
    assert chunks[0].text == document.sections[0].text


def test_chunker_splits_paragraphs_when_size_is_exceeded():
    """Verify paragraphs are separated when they don't fit."""

    document = create_document(
        "alpha beta gamma\n\n"
        "delta epsilon zeta"
    )

    chunker = ParagraphChunker(
        chunk_size=30,
        chunk_overlap=0,
    )

    chunks = chunker.chunk_document(document)

    assert len(chunks) == 2
    assert chunks[0].text == "alpha beta gamma"
    assert chunks[1].text == "delta epsilon zeta"

    assert all(
        len(chunk.text) <= 30
        for chunk in chunks
    )


def test_chunker_preserves_overlap_between_chunks():
    """Verify a suffix of the previous chunk appears in the next."""

    document = create_document(
        "alpha beta gamma\n\n"
        "delta epsilon zeta"
    )

    chunker = ParagraphChunker(
        chunk_size=30,
        chunk_overlap=8,
    )

    chunks = chunker.chunk_document(document)

    assert len(chunks) == 2

    # The word 'gamma' is retained from the previous chunk.
    assert chunks[1].text.startswith("gamma\n\n")

    assert all(
        len(chunk.text) <= 30
        for chunk in chunks
    )


def test_chunker_splits_oversized_paragraph():
    """Verify a paragraph larger than the chunk limit is split."""

    words = [
        f"word{index:03d}"
        for index in range(60)
    ]

    document = create_document(" ".join(words))

    chunker = ParagraphChunker(
        chunk_size=50,
        chunk_overlap=10,
    )

    chunks = chunker.chunk_document(document)

    assert len(chunks) > 1

    assert all(
        0 < len(chunk.text) <= 50
        for chunk in chunks
    )

    # Verify that no original word was lost.
    combined_text = " ".join(
        chunk.text for chunk in chunks
    )

    for word in words:
        assert word in combined_text


def test_chunker_preserves_pdf_page_references():
    """Verify chunks retain their original PDF page numbers."""

    document = ExtractedDocument(
        source_name="policy.pdf",
        source_format=DocumentFormat.PDF,
        sections=[
            ExtractedSection(
                text="Cancellation policy details.",
                page_number=2,
            ),
            ExtractedSection(
                text="Refund policy details.",
                page_number=5,
            ),
        ],
    )

    chunker = ParagraphChunker(
        chunk_size=100,
        chunk_overlap=0,
    )

    chunks = chunker.chunk_document(document)

    assert len(chunks) == 2
    assert [chunk.page_number for chunk in chunks] == [2, 5]
    assert [chunk.chunk_index for chunk in chunks] == [0, 1]


def test_chunker_preserves_document_metadata():
    """Verify source metadata is copied to generated chunks."""

    document = ExtractedDocument(
        source_name="policy.pdf",
        source_format=DocumentFormat.PDF,
        sections=[
            ExtractedSection(
                text="Policy details.",
                page_number=3,
            )
        ],
        metadata={
            "page_count": 5,
            "file_extension": ".pdf",
        },
    )

    chunks = ParagraphChunker().chunk_document(document)

    assert chunks[0].metadata == document.metadata
    assert chunks[0].source_name == "policy.pdf"
    assert chunks[0].source_format == DocumentFormat.PDF


def test_chunker_rejects_document_without_usable_text():
    """Verify documents without usable text cannot be chunked."""

    document = create_document("   \n\n   ")

    chunker = ParagraphChunker()

    with pytest.raises(ValueError, match="no content to chunk"):
        chunker.chunk_document(document)


@pytest.mark.parametrize(
    "chunk_size,chunk_overlap",
    [
        (0, 0),
        (100, -1),
        (100, 100),
    ],
)
def test_chunker_rejects_invalid_configuration(
    chunk_size: int,
    chunk_overlap: int,
):
    """Verify invalid chunking configurations are rejected."""

    with pytest.raises(ValueError):
        ParagraphChunker(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )


def test_chunker_generates_document_fingerprint():
    """Verify every chunk receives the document fingerprint."""

    document = create_document(
        "Cancellation is allowed within 24 hours."
    )

    chunker = ParagraphChunker(
        chunk_size=100,
        chunk_overlap=0,
    )

    chunks = chunker.chunk_document(document)

    assert chunks
    assert all(
        chunk.document_fingerprint
        for chunk in chunks
    )


def test_chunker_generates_stable_chunk_ids():
    """Verify processing the same document twice produces identical IDs."""

    document = create_document(
        "Cancellation is allowed within 24 hours.\n\n"
        "Refunds take 5 business days."
    )

    chunker = ParagraphChunker(
        chunk_size=50,
        chunk_overlap=0,
    )

    first_run = chunker.chunk_document(document)
    second_run = chunker.chunk_document(document)

    first_ids = [chunk.chunk_id for chunk in first_run]
    second_ids = [chunk.chunk_id for chunk in second_run]

    assert first_ids == second_ids


def test_same_content_with_different_filename_produces_same_ids():
    """Verify filenames do not affect content-based identifiers."""

    first_document = create_document(
        "Cancellation is allowed within 24 hours."
    )

    second_document = first_document.model_copy(
        update={"source_name": "another-policy.md"}
    )

    chunker = ParagraphChunker(
        chunk_size=100,
        chunk_overlap=0,
    )

    first_chunks = chunker.chunk_document(first_document)
    second_chunks = chunker.chunk_document(second_document)

    assert (
        first_chunks[0].document_fingerprint
        == second_chunks[0].document_fingerprint
    )

    assert first_chunks[0].chunk_id == second_chunks[0].chunk_id


def test_changed_content_produces_new_chunk_ids():
    """Verify document modifications change generated identifiers."""

    original = create_document(
        "Customers can cancel within 24 hours."
    )

    updated = create_document(
        "Customers can cancel within 48 hours."
    )

    chunker = ParagraphChunker(
        chunk_size=100,
        chunk_overlap=0,
    )

    original_chunks = chunker.chunk_document(original)
    updated_chunks = chunker.chunk_document(updated)

    assert (
        original_chunks[0].document_fingerprint
        != updated_chunks[0].document_fingerprint
    )

    assert (
        original_chunks[0].chunk_id
        != updated_chunks[0].chunk_id
    )


def test_chunker_assigns_unique_ids_to_chunks():
    """Verify different chunks within a document have unique IDs."""

    document = create_document(
        "Cancellation is allowed within 24 hours.\n\n"
        "Refunds take 5 business days."
    )

    chunker = ParagraphChunker(
        chunk_size=50,
        chunk_overlap=0,
    )

    chunks = chunker.chunk_document(document)

    chunk_ids = [chunk.chunk_id for chunk in chunks]

    assert len(chunk_ids) == len(set(chunk_ids))
    assert [chunk.chunk_index for chunk in chunks] == list(
        range(len(chunks))
    )
