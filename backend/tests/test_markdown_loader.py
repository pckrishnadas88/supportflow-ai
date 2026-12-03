
"""
Tests for the Markdown document loader.

Covers extraction, heading hierarchy, fenced code blocks,
supported extensions and file-related failures.
"""

from pathlib import Path

import pytest

from app.documents.loaders.markdown import MarkdownLoader
from app.documents.schemas import DocumentFormat


@pytest.fixture
def loader() -> MarkdownLoader:
    """Provide a Markdown loader."""
    return MarkdownLoader()


def test_load_markdown_preserves_content_and_heading_hierarchy(
    loader: MarkdownLoader,
    tmp_path: Path,
):
    """Verify complete content and hierarchical headings."""

    content = (
        "# Cancellation Policy\n\n"
        "General cancellation information.\n\n"
        "## Within 24 Hours\n\n"
        "No cancellation fee applies.\n\n"
        "## After 24 Hours\n\n"
        "Cancellation charges may apply."
    )

    file_path = tmp_path / "cancellation-policy.md"
    file_path.write_text(content, encoding="utf-8")

    document = loader.load(file_path)

    assert document.source_name == file_path.name
    assert document.source_format == DocumentFormat.MARKDOWN
    assert len(document.sections) == 3

    reconstructed = "\n\n".join(
        section.text for section in document.sections
    )

    assert reconstructed == content

    assert document.sections[0].heading == "Cancellation Policy"

    assert (
        document.sections[1].heading
        == "Cancellation Policy > Within 24 Hours"
    )

    assert (
        document.sections[2].heading
        == "Cancellation Policy > After 24 Hours"
    )

    assert document.metadata["heading_count"] == 3


def test_load_markdown_ignores_headings_inside_code_blocks(
    loader: MarkdownLoader,
    tmp_path: Path,
):
    """Verify fenced code headings aren't treated as document headings."""

    content = """# Developer Guide

Example:

```markdown
# This is only sample code
```

## Installation

Install the application."""

    file_path = tmp_path / "developer-guide.md"
    file_path.write_text(content, encoding="utf-8")

    document = loader.load(file_path)

    assert document.metadata["heading_count"] == 2
    assert len(document.sections) == 2

    assert (
        document.sections[1].heading
        == "Developer Guide > Installation"
    )


def test_load_markdown_rejects_unsupported_extension(
    loader: MarkdownLoader,
    tmp_path: Path,
):
    """Verify unsupported file extensions are rejected."""

    file_path = tmp_path / "policy.txt"
    file_path.write_text("Content", encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported Markdown"):
        loader.load(file_path)


def test_load_markdown_rejects_missing_file(
    loader: MarkdownLoader,
    tmp_path: Path,
):
    """Verify missing files raise FileNotFoundError."""

    with pytest.raises(FileNotFoundError):
        loader.load(tmp_path / "missing.md")


def test_load_markdown_rejects_empty_document(
    loader: MarkdownLoader,
    tmp_path: Path,
):
    """Verify empty documents are rejected."""

    file_path = tmp_path / "empty.md"
    file_path.write_text("   \n\n   ", encoding="utf-8")

    with pytest.raises(ValueError, match="empty"):
        loader.load(file_path)


def test_load_markdown_handles_utf8_bom(
    loader: MarkdownLoader,
    tmp_path: Path,
):
    """Verify UTF-8 BOM characters are handled correctly."""

    file_path = tmp_path / "bom-policy.md"

    file_path.write_text(
        "\ufeff# Refund Policy\nRefunds take 5 days.",
        encoding="utf-8",
    )

    document = loader.load(file_path)

    assert document.sections[0].text.startswith("# Refund Policy")
    assert document.sections[0].heading == "Refund Policy"
    assert "\ufeff" not in document.sections[0].text
