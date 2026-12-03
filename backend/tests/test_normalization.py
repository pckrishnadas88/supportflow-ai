
"""
Tests for document text normalization.

Verifies Unicode handling, whitespace cleanup, formatting
preservation and document metadata integrity.
"""

import pytest

from app.documents.schemas import (
    DocumentFormat,
    ExtractedDocument,
    ExtractedSection,
)
from app.documents.services.normalization import DocumentNormalizer


@pytest.fixture
def normalizer() -> DocumentNormalizer:
    """Provide a document normalizer."""
    return DocumentNormalizer()


def test_normalize_unicode_characters(
    normalizer: DocumentNormalizer,
):
    """Verify Unicode characters are normalized to NFC."""

    text = "Cafe\u0301"

    result = normalizer.normalize_text(text)

    assert result == "Café"


def test_normalize_line_endings_and_whitespace(
    normalizer: DocumentNormalizer,
):
    """Verify inconsistent line endings and excessive blank lines."""

    text = (
        "  # Cancellation Policy  \r\n"
        "\r\n"
        "\r\n"
        "Customers can cancel.\f"
        "\n\n\n"
    )

    result = normalizer.normalize_text(text)

    assert result == (
        "# Cancellation Policy\n\n"
        "Customers can cancel."
    )


def test_normalize_non_breaking_spaces(
    normalizer: DocumentNormalizer,
):
    """Verify non-breaking spaces become ordinary spaces."""

    text = "Customers\u00a0can cancel."

    result = normalizer.normalize_text(text)

    assert result == "Customers can cancel."


def test_normalize_removes_unexpected_control_characters(
    normalizer: DocumentNormalizer,
):
    """Verify unwanted control characters are removed."""

    text = "Hello\x00World\nKeep\tTab"

    result = normalizer.normalize_text(text)

    assert result == "HelloWorld\nKeep\tTab"


def test_normalize_preserves_markdown_structure(
    normalizer: DocumentNormalizer,
):
    """Verify headings, lists and paragraph boundaries survive."""

    text = (
        "# Refund Policy\n\n"
        "Refunds are processed within 5 days.\n\n"
        "- Approved refunds\n"
        "- Cancelled bookings"
    )

    result = normalizer.normalize_text(text)

    assert result == text


def test_normalize_document_preserves_metadata_and_page_numbers(
    normalizer: DocumentNormalizer,
):
    """Verify document metadata and PDF page references survive."""

    document = ExtractedDocument(
        source_name="refund-policy.pdf",
        source_format=DocumentFormat.PDF,
        sections=[
            ExtractedSection(
                text="  Refunds are processed.\n\n\n",
                page_number=4,
            )
        ],
        metadata={
            "page_count": 5,
            "file_extension": ".pdf",
        },
    )

    normalized = normalizer.normalize_document(document)

    assert normalized.sections[0].text == "Refunds are processed."
    assert normalized.sections[0].page_number == 4

    assert normalized.source_name == document.source_name
    assert normalized.source_format == document.source_format
    assert normalized.metadata == document.metadata


def test_normalize_document_does_not_modify_original(
    normalizer: DocumentNormalizer,
):
    """Verify normalization creates a new document instance."""

    document = ExtractedDocument(
        source_name="policy.md",
        source_format=DocumentFormat.MARKDOWN,
        sections=[
            ExtractedSection(
                text="  Cancellation Policy  ",
            )
        ],
    )

    normalized = normalizer.normalize_document(document)

    assert document.sections[0].text == "  Cancellation Policy  "
    assert normalized.sections[0].text == "Cancellation Policy"

    assert normalized is not document


def test_normalize_document_rejects_empty_content(
    normalizer: DocumentNormalizer,
):
    """Verify documents without usable text are rejected."""

    document = ExtractedDocument(
        source_name="empty.md",
        source_format=DocumentFormat.MARKDOWN,
        sections=[
            ExtractedSection(text="   \n\n   ")
        ],
    )

    with pytest.raises(ValueError, match="no usable text"):
        normalizer.normalize_document(document)
