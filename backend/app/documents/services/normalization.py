
"""
Document text normalization.

Provides shared normalization for Markdown and PDF documents.

Normalization is deliberately conservative: it cleans formatting
without changing the meaning or structure of extracted content.
"""

import re
import unicodedata

from app.documents.schemas import (
    ExtractedDocument,
)


class DocumentNormalizer:
    """Normalizes extracted document text."""

    def normalize_text(self, text: str) -> str:
        """
        Normalize extracted text.

        Preserves meaningful line breaks, headings and lists.

        Args:
            text: Raw extracted document text.

        Returns:
            Cleaned text with consistent formatting.
        """

        # Normalize Unicode characters to canonical composition.
        text = unicodedata.normalize("NFC", text)

        # Standardize line endings across operating systems.
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # Replace PDF form-feed characters with line breaks.
        text = text.replace("\f", "\n")

        # Convert non-breaking spaces to ordinary spaces.
        text = text.replace("\u00a0", " ")

        # Remove unexpected Unicode control and formatting characters,
        # while retaining newline and tab characters.
        text = "".join(
            character
            for character in text
            if character in "\n\t"
            or not unicodedata.category(character).startswith("C")
        )

        # Remove trailing whitespace from individual lines.
        lines = [
            line.rstrip()
            for line in text.split("\n")
        ]

        text = "\n".join(lines)

        # Collapse three or more consecutive newlines into two.
        # This preserves a blank line between paragraphs.
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def normalize_document(
        self,
        document: ExtractedDocument,
    ) -> ExtractedDocument:
        """
        Normalize every section of an extracted document.

        Original source metadata and PDF page references are preserved.
        Empty sections are discarded.
        """

        normalized_sections = []

        for section in document.sections:
            normalized_text = self.normalize_text(section.text)

            if not normalized_text:
                continue

            # Create a copy so the original extracted document
            # remains unchanged.
            normalized_section = section.model_copy(
                update={"text": normalized_text}
            )

            normalized_sections.append(normalized_section)

        if not normalized_sections:
            raise ValueError(
                f"Document contains no usable text: "
                f"{document.source_name}"
            )

        return document.model_copy(
            update={"sections": normalized_sections}
        )
