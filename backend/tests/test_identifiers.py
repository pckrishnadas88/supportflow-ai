
"""
Tests for deterministic document and chunk identifiers.

Verifies identical content produces identical identifiers
and modified content produces different identifiers.
"""

from app.documents.schemas import (
    DocumentFormat,
    ExtractedDocument,
    ExtractedSection,
)
from app.documents.services.identifiers import (
    generate_chunk_id,
    generate_document_fingerprint,
)


def create_document(
    filename: str = "policy.md",
    content: str = "Customers can cancel within 24 hours.",
) -> ExtractedDocument:
    """Create a document for identifier tests."""

    return ExtractedDocument(
        source_name=filename,
        source_format=DocumentFormat.MARKDOWN,
        sections=[
            ExtractedSection(text=content)
        ],
    )


def test_identical_content_produces_same_fingerprint():
    """Repeated processing of identical content gives the same ID."""

    first = create_document("policy.md")
    second = create_document("policy.md")

    assert (
        generate_document_fingerprint(first)
        == generate_document_fingerprint(second)
    )


def test_filename_does_not_change_fingerprint():
    """Renaming a document does not change its content fingerprint."""

    first = create_document("policy.md")
    second = create_document("policy-copy.md")

    assert (
        generate_document_fingerprint(first)
        == generate_document_fingerprint(second)
    )


def test_modified_content_produces_different_fingerprint():
    """Changing document content produces a different fingerprint."""

    original = create_document(
        content="Customers can cancel within 24 hours."
    )

    updated = create_document(
        content="Customers can cancel within 48 hours."
    )

    assert (
        generate_document_fingerprint(original)
        != generate_document_fingerprint(updated)
    )


def test_same_chunk_inputs_produce_same_id():
    """Identical chunk inputs produce identical IDs."""

    first_id = generate_chunk_id(
        document_fingerprint="doc_example123",
        chunk_index=0,
        text="Cancellation is allowed within 24 hours.",
        page_number=3,
    )

    second_id = generate_chunk_id(
        document_fingerprint="doc_example123",
        chunk_index=0,
        text="Cancellation is allowed within 24 hours.",
        page_number=3,
    )

    assert first_id == second_id


def test_different_chunk_content_produces_different_id():
    """Changing chunk text produces a different ID."""

    first_id = generate_chunk_id(
        document_fingerprint="doc_example123",
        chunk_index=0,
        text="Cancellation is allowed within 24 hours.",
    )

    second_id = generate_chunk_id(
        document_fingerprint="doc_example123",
        chunk_index=0,
        text="Cancellation is allowed within 48 hours.",
    )

    assert first_id != second_id


def test_different_chunk_index_produces_different_id():
    """Different positions within a document produce different IDs."""

    first_id = generate_chunk_id(
        document_fingerprint="doc_example123",
        chunk_index=0,
        text="Cancellation policy information.",
    )

    second_id = generate_chunk_id(
        document_fingerprint="doc_example123",
        chunk_index=1,
        text="Cancellation policy information.",
    )

    assert first_id != second_id


def test_different_page_number_produces_different_chunk_id():
    """Source page is part of the chunk identity."""

    first_id = generate_chunk_id(
        document_fingerprint="doc_example123",
        chunk_index=0,
        text="Refund information.",
        page_number=2,
    )

    second_id = generate_chunk_id(
        document_fingerprint="doc_example123",
        chunk_index=0,
        text="Refund information.",
        page_number=3,
    )

    assert first_id != second_id
