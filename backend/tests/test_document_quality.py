
"""
Tests for document quality assessment.

Covers clean documents, replacement characters, unexpected
control characters, empty content and PDF extraction warnings.
"""

import pytest

from app.documents.schemas import (
    DocumentFormat,
    ExtractedDocument,
    ExtractedSection,
)
from app.documents.services.quality import DocumentQualityAnalyzer


@pytest.fixture
def analyzer() -> DocumentQualityAnalyzer:
    """Provide a document quality analyzer."""
    return DocumentQualityAnalyzer()


def create_document(
    text: str,
    metadata: dict | None = None,
) -> ExtractedDocument:
    """Create a document for quality assessment tests."""

    return ExtractedDocument(
        source_name="test-policy.md",
        source_format=DocumentFormat.MARKDOWN,
        sections=[
            ExtractedSection(text=text)
        ],
        metadata=metadata or {},
    )


def test_analyze_clean_document(analyzer: DocumentQualityAnalyzer):
    """Verify a clean document produces no warnings."""

    document = create_document(
        "# Refund Policy\n\nRefunds take 5 business days."
    )

    report = analyzer.analyze(document)

    assert report.is_usable is True
    assert report.character_count == len(
        document.sections[0].text
    )
    assert report.section_count == 1
    assert report.replacement_character_count == 0
    assert report.pages_without_text == 0
    assert report.warnings == []


def test_detects_unicode_replacement_characters(
    analyzer: DocumentQualityAnalyzer,
):
    """Verify corrupted Unicode replacement characters are detected."""

    document = create_document("Refund�Policy")

    report = analyzer.analyze(document)

    assert report.is_usable is True
    assert report.replacement_character_count == 1

    assert any(
        "Unicode replacement characters" in warning
        for warning in report.warnings
    )


def test_detects_unexpected_control_characters(
    analyzer: DocumentQualityAnalyzer,
):
    """Verify unexpected control characters are reported."""

    document = create_document("Policy\x01 content")

    report = analyzer.analyze(document)

    assert any(
        "unexpected control characters" in warning
        for warning in report.warnings
    )


def test_detects_pdf_pages_without_extracted_text(
    analyzer: DocumentQualityAnalyzer,
):
    """Verify PDF extraction problems are reported."""

    document = ExtractedDocument(
        source_name="policy.pdf",
        source_format=DocumentFormat.PDF,
        sections=[
            ExtractedSection(
                text="Cancellation policy information.",
                page_number=1,
            )
        ],
        metadata={
            "page_count": 3,
            "pages_without_text": 2,
        },
    )

    report = analyzer.analyze(document)

    assert report.is_usable is True
    assert report.pages_without_text == 2

    assert any(
        "2 PDF pages" in warning
        for warning in report.warnings
    )


def test_empty_extracted_content_is_not_usable(
    analyzer: DocumentQualityAnalyzer,
):
    """Verify whitespace-only content is considered unusable."""

    document = create_document("   \n\n   ")

    report = analyzer.analyze(document)

    assert report.is_usable is False
    assert report.character_count == 0

    assert any(
        "no usable extracted text" in warning
        for warning in report.warnings
    )


def test_analyze_preserves_section_count(
    analyzer: DocumentQualityAnalyzer,
):
    """Verify all extracted sections are included in the report."""

    document = ExtractedDocument(
        source_name="policy.md",
        source_format=DocumentFormat.MARKDOWN,
        sections=[
            ExtractedSection(text="# Cancellation Policy"),
            ExtractedSection(text="Refunds take five days."),
            ExtractedSection(text="Contact customer support."),
        ],
    )

    report = analyzer.analyze(document)

    assert report.section_count == 3
    assert report.is_usable is True


def test_valid_extraction_with_warning_remains_usable(
    analyzer: DocumentQualityAnalyzer,
):
    """Verify warnings do not automatically reject readable documents."""

    document = create_document(
        "Cancellation�Policy"
    )

    report = analyzer.analyze(document)

    assert report.is_usable is True
    assert len(report.warnings) > 0
