
"""
Document quality assessment.

Examines extracted document text for common extraction problems.

This component reports warnings. It does not attempt to repair
corrupted text or silently discard documents.
"""

import unicodedata

from app.documents.schemas import (
    DocumentQualityReport,
    ExtractedDocument,
)


class DocumentQualityAnalyzer:
    """Evaluates the quality of extracted document content."""

    def analyze(
        self,
        document: ExtractedDocument,
    ) -> DocumentQualityReport:
        """
        Assess extracted document content.

        Checks for missing text, Unicode replacement characters,
        unexpected control characters and PDF pages without text.
        """

        # Combine extracted sections for document-level analysis.
        full_text = "\n".join(
            section.text for section in document.sections
        )

        character_count = len(full_text.strip())

        replacement_count = full_text.count("\ufffd")

        # Ignore normal document formatting characters.
        control_character_count = sum(
            1
            for character in full_text
            if unicodedata.category(character) == "Cc"
            and character not in "\n\r\t\f"
        )

        # Read PDF extraction statistics when available.
        raw_pages_without_text = document.metadata.get(
            "pages_without_text",
            0,
        )

        pages_without_text = (
            raw_pages_without_text
            if isinstance(raw_pages_without_text, int)
            and not isinstance(raw_pages_without_text, bool)
            and raw_pages_without_text >= 0
            else 0
        )

        warnings: list[str] = []

        if not full_text.strip():
            warnings.append(
                "Document contains no usable extracted text."
            )

        if replacement_count:
            warnings.append(
                f"Found {replacement_count} Unicode replacement "
                "characters. Text extraction may be corrupted."
            )

        if control_character_count:
            warnings.append(
                f"Found {control_character_count} unexpected "
                "control characters."
            )

        if pages_without_text:
            warnings.append(
                f"{pages_without_text} PDF pages contained no "
                "extractable text. They may require OCR."
            )

        return DocumentQualityReport(
            is_usable=bool(full_text.strip()),
            character_count=character_count,
            section_count=len(document.sections),
            replacement_character_count=replacement_count,
            pages_without_text=pages_without_text,
            warnings=warnings,
        )
