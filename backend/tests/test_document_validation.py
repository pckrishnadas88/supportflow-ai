
"""
Tests for document file validation.

Covers supported formats, file existence, file type,
empty files, file size limits and invalid configuration.
"""

from pathlib import Path

import pytest

from app.documents.services.validation import (
    DocumentValidationError,
    DocumentValidator,
)


@pytest.fixture
def validator() -> DocumentValidator:
    """Provide a document validator."""
    return DocumentValidator()


@pytest.mark.parametrize(
    "filename",
    [
        "policy.md",
        "policy.markdown",
        "policy.pdf",
        "POLICY.PDF",
    ],
)
def test_validate_accepts_supported_formats(
    validator: DocumentValidator,
    tmp_path: Path,
    filename: str,
):
    """Verify that supported file formats are accepted."""

    file_path = tmp_path / filename
    file_path.write_text("Sample document", encoding="utf-8")

    result = validator.validate_file(file_path)

    assert result == file_path
    assert result.is_file()


def test_validate_rejects_missing_file(
    validator: DocumentValidator,
    tmp_path: Path,
):
    """Verify that a missing file raises FileNotFoundError."""

    file_path = tmp_path / "missing.md"

    with pytest.raises(FileNotFoundError, match="not found"):
        validator.validate_file(file_path)


def test_validate_rejects_directory(
    validator: DocumentValidator,
    tmp_path: Path,
):
    """Verify that directories cannot be processed as documents."""

    with pytest.raises(DocumentValidationError, match="regular file"):
        validator.validate_file(tmp_path)


def test_validate_rejects_unsupported_extension(
    validator: DocumentValidator,
    tmp_path: Path,
):
    """Verify that unsupported formats are rejected."""

    file_path = tmp_path / "policy.docx"
    file_path.write_text("Sample content", encoding="utf-8")

    with pytest.raises(
        DocumentValidationError,
        match="Unsupported document format",
    ):
        validator.validate_file(file_path)


def test_validate_rejects_empty_file(
    validator: DocumentValidator,
    tmp_path: Path,
):
    """Verify that zero-byte documents are rejected."""

    file_path = tmp_path / "empty.md"
    file_path.write_bytes(b"")

    with pytest.raises(DocumentValidationError, match="empty"):
        validator.validate_file(file_path)


def test_validate_rejects_file_exceeding_size_limit(
    tmp_path: Path,
):
    """Verify that files larger than the configured limit are rejected."""

    validator = DocumentValidator(max_file_size_bytes=10)

    file_path = tmp_path / "large.md"
    file_path.write_text("This document is too large.")

    with pytest.raises(
        DocumentValidationError,
        match="maximum permitted size",
    ):
        validator.validate_file(file_path)


@pytest.mark.parametrize("max_size", [0, -1])
def test_validator_rejects_invalid_size_configuration(
    max_size: int,
):
    """Verify that the validator rejects invalid size limits."""

    with pytest.raises(
        ValueError,
        match="greater than zero",
    ):
        DocumentValidator(max_file_size_bytes=max_size)
