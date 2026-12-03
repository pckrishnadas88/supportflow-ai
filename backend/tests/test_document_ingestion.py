
"""
End-to-end tests for the document ingestion service.

Tests complete Markdown and PDF ingestion workflows,
including normalization, quality reports, source references
and deterministic identifiers.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest

from app.documents.schemas import DocumentFormat
from app.documents.services.ingestion import DocumentIngestionService
from app.documents.services.validation import DocumentValidationError


def test_ingest_markdown_document(tmp_path: Path):
    """Verify complete Markdown ingestion."""

    content = """# Cancellation Policy

## Within 24 Hours

Customers can cancel without a fee.

## After 24 Hours

Cancellation charges may apply.
"""

    file_path = tmp_path / "cancellation-policy.md"
    file_path.write_text(content, encoding="utf-8")

    service = DocumentIngestionService()

    result = service.ingest(file_path)

    assert result.source_name == "cancellation-policy.md"
    assert result.source_format == DocumentFormat.MARKDOWN

    assert result.quality_report.is_usable is True
    assert result.quality_report.warnings == []

    assert len(result.chunks) == 3

    assert result.chunks[0].heading == "Cancellation Policy"
    assert (
        result.chunks[1].heading
        == "Cancellation Policy > Within 24 Hours"
    )

    assert all(chunk.chunk_id for chunk in result.chunks)

    assert all(
        chunk.document_fingerprint == result.document_fingerprint
        for chunk in result.chunks
    )


def test_identical_markdown_content_produces_stable_identifiers(
    tmp_path: Path,
):
    """Verify repeated ingestion produces identical identifiers."""

    content = (
        "# Refund Policy\n\n"
        "Approved refunds take five business days."
    )

    first_file = tmp_path / "refund-policy.md"
    second_file = tmp_path / "refund-policy-copy.md"

    first_file.write_text(content, encoding="utf-8")
    second_file.write_text(content, encoding="utf-8")

    service = DocumentIngestionService()

    first_result = service.ingest(first_file)
    second_result = service.ingest(second_file)

    assert (
        first_result.document_fingerprint
        == second_result.document_fingerprint
    )

    assert [
        chunk.chunk_id for chunk in first_result.chunks
    ] == [
        chunk.chunk_id for chunk in second_result.chunks
    ]


def test_modified_markdown_content_produces_new_identifiers(
    tmp_path: Path,
):
    """Verify content changes result in new identifiers."""

    first_file = tmp_path / "policy-v1.md"
    second_file = tmp_path / "policy-v2.md"

    first_file.write_text(
        "# Cancellation Policy\n\n"
        "Customers can cancel within 24 hours.",
        encoding="utf-8",
    )

    second_file.write_text(
        "# Cancellation Policy\n\n"
        "Customers can cancel within 48 hours.",
        encoding="utf-8",
    )

    service = DocumentIngestionService()

    first_result = service.ingest(first_file)
    second_result = service.ingest(second_file)

    assert (
        first_result.document_fingerprint
        != second_result.document_fingerprint
    )

    assert first_result.chunks[0].chunk_id != (
        second_result.chunks[0].chunk_id
    )


def test_ingest_pdf_preserves_original_page_numbers(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    """Verify PDF page references survive the complete pipeline."""

    pdf_file = tmp_path / "sample-policy.pdf"
    pdf_file.write_bytes(b"%PDF-test")

    fake_reader = SimpleNamespace(
        is_encrypted=False,
        pages=[
            SimpleNamespace(
                extract_text=lambda: "Cancellation policy information."
            ),
            SimpleNamespace(
                extract_text=lambda: "   "
            ),
            SimpleNamespace(
                extract_text=lambda: "Refund policy information."
            ),
        ],
    )

    monkeypatch.setattr(
        "app.documents.loaders.pdf.PdfReader",
        lambda path, strict=False: fake_reader,
    )

    service = DocumentIngestionService()

    result = service.ingest(pdf_file)

    assert result.source_format == DocumentFormat.PDF
    assert result.quality_report.is_usable is True

    assert result.quality_report.pages_without_text == 1

    assert [
        chunk.page_number for chunk in result.chunks
    ] == [1, 3]

    assert all(chunk.chunk_id for chunk in result.chunks)


def test_ingest_reports_extraction_quality_warnings(
    tmp_path: Path,
):
    """Verify extraction warnings are retained in the result."""

    file_path = tmp_path / "corrupted-policy.md"

    file_path.write_text(
        "# Cancellation Policy\n\n"
        "Customers can cancel their booking.\ufffd",
        encoding="utf-8",
    )

    service = DocumentIngestionService()

    result = service.ingest(file_path)

    assert result.quality_report.is_usable is True
    assert result.quality_report.replacement_character_count == 1
    assert result.quality_report.warnings


def test_ingest_rejects_unsupported_document(
    tmp_path: Path,
):
    """Verify unsupported documents are rejected before loading."""

    file_path = tmp_path / "policy.docx"
    file_path.write_text("Document content", encoding="utf-8")

    service = DocumentIngestionService()

    with pytest.raises(
        DocumentValidationError,
        match="Unsupported document format",
    ):
        service.ingest(file_path)


def test_ingest_rejects_empty_document(
    tmp_path: Path,
):
    """Verify empty documents cannot enter the ingestion pipeline."""

    file_path = tmp_path / "empty.md"
    file_path.write_text("   \n\n   ", encoding="utf-8")

    service = DocumentIngestionService()

    with pytest.raises(ValueError, match="empty"):
        service.ingest(file_path)
