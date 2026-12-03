
"""
Tests for the PDF document loader.

Uses mocked PDF readers to test loader behaviour independently
of PDF parsing internals.

A real PDF extraction was also verified separately.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest

from app.documents.loaders.pdf import PDFLoader
from app.documents.schemas import DocumentFormat


@pytest.fixture
def loader() -> PDFLoader:
    """Provide a PDF loader."""
    return PDFLoader()


@pytest.fixture
def fake_pdf(tmp_path: Path) -> Path:
    """Create a temporary file representing a PDF."""
    path = tmp_path / "sample.pdf"
    path.write_bytes(b"%PDF-test")
    return path


def test_load_pdf_extracts_text_and_preserves_page_numbers(
    loader: PDFLoader,
    fake_pdf: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    """Verify page-level extraction and original page references."""

    fake_reader = SimpleNamespace(
        is_encrypted=False,
        pages=[
            SimpleNamespace(extract_text=lambda: "First page content"),
            SimpleNamespace(extract_text=lambda: "   "),
            SimpleNamespace(extract_text=lambda: "Third page content"),
        ],
    )

    monkeypatch.setattr(
        "app.documents.loaders.pdf.PdfReader",
        lambda path, strict=False: fake_reader,
    )

    document = loader.load(fake_pdf)

    assert document.source_name == "sample.pdf"
    assert document.source_format == DocumentFormat.PDF

    assert len(document.sections) == 2

    assert document.sections[0].text == "First page content"
    assert document.sections[0].page_number == 1

    assert document.sections[1].text == "Third page content"
    assert document.sections[1].page_number == 3

    assert document.metadata["page_count"] == 3
    assert document.metadata["pages_without_text"] == 1


def test_load_pdf_rejects_unsupported_extension(
    loader: PDFLoader,
    tmp_path: Path,
):
    """Verify unsupported extensions are rejected."""

    path = tmp_path / "policy.txt"
    path.write_text("Not a PDF", encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported PDF"):
        loader.load(path)


def test_load_pdf_rejects_missing_file(
    loader: PDFLoader,
    tmp_path: Path,
):
    """Verify a missing PDF raises FileNotFoundError."""

    path = tmp_path / "missing.pdf"

    with pytest.raises(FileNotFoundError):
        loader.load(path)


def test_load_pdf_rejects_encrypted_document(
    loader: PDFLoader,
    fake_pdf: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    """Verify password-protected PDFs are rejected."""

    fake_reader = SimpleNamespace(is_encrypted=True)

    monkeypatch.setattr(
        "app.documents.loaders.pdf.PdfReader",
        lambda path, strict=False: fake_reader,
    )

    with pytest.raises(ValueError, match="Encrypted PDF"):
        loader.load(fake_pdf)


def test_load_pdf_rejects_document_without_extractable_text(
    loader: PDFLoader,
    fake_pdf: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    """Verify image-only or empty PDFs are rejected."""

    fake_reader = SimpleNamespace(
        is_encrypted=False,
        pages=[
            SimpleNamespace(extract_text=lambda: ""),
            SimpleNamespace(extract_text=lambda: None),
        ],
    )

    monkeypatch.setattr(
        "app.documents.loaders.pdf.PdfReader",
        lambda path, strict=False: fake_reader,
    )

    with pytest.raises(ValueError, match="No extractable text"):
        loader.load(fake_pdf)
