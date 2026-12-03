
"""
Markdown document loader.

Extracts Markdown content into sections while preserving
heading hierarchy and original heading text.

Sections provide structural metadata for downstream
chunking and RAG retrieval.
"""

import re
from pathlib import Path

from app.documents.schemas import (
    DocumentFormat,
    ExtractedDocument,
    ExtractedSection,
)


class MarkdownLoader:
    """Loads and extracts Markdown documents."""

    SUPPORTED_EXTENSIONS = {".md", ".markdown"}

    HEADING_PATTERN = re.compile(
        r"^(#{1,6})[ \t]+(.+?)\s*#*[ \t]*$"
    )

    FENCE_PATTERN = re.compile(
        r"^\s*(`{3,}|~{3,})"
    )

    def load(self, file_path: str | Path) -> ExtractedDocument:
        """Load a Markdown file into structured sections."""

        path = Path(file_path)

        if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported Markdown file extension: {path.suffix}"
            )

        if not path.is_file():
            raise FileNotFoundError(
                f"Markdown document not found: {path}"
            )

        content = path.read_text(encoding="utf-8-sig").strip()

        if not content:
            raise ValueError(
                f"Markdown document is empty: {path.name}"
            )

        sections, heading_count = self._extract_sections(content)

        return ExtractedDocument(
            source_name=path.name,
            source_format=DocumentFormat.MARKDOWN,
            sections=sections,
            metadata={
                "file_extension": path.suffix.lower(),
                "section_count": len(sections),
                "heading_count": heading_count,
            },
        )

    def _extract_sections(
        self,
        content: str,
    ) -> tuple[list[ExtractedSection], int]:
        """
        Split content at Markdown headings.

        Heading hierarchy is retained as metadata.
        Original heading lines remain inside section text.

        Markdown headings inside fenced code blocks are ignored.
        """

        sections: list[ExtractedSection] = []
        heading_stack: list[tuple[int, str]] = []
        current_lines: list[str] = []

        heading_count = 0

        active_fence_character: str | None = None
        active_fence_length = 0

        def flush_section() -> None:
            """Save the current section without losing its content."""

            text = "\n".join(current_lines).strip()

            if not text:
                return

            heading = (
                " > ".join(title for _, title in heading_stack)
                if heading_stack
                else None
            )

            sections.append(
                ExtractedSection(
                    text=text,
                    heading=heading,
                )
            )

        for line in content.splitlines():

            fence_match = self.FENCE_PATTERN.match(line)

            # While inside a fenced code block, do not interpret
            # Markdown-looking lines as actual headings.
            if active_fence_character is not None:

                current_lines.append(line)

                if fence_match:
                    marker = fence_match.group(1)

                    if (
                        marker[0] == active_fence_character
                        and len(marker) >= active_fence_length
                        and not line.strip()[len(marker):].strip()
                    ):
                        active_fence_character = None
                        active_fence_length = 0

                continue

            # Detect the beginning of a fenced code block.
            if fence_match:
                marker = fence_match.group(1)

                active_fence_character = marker[0]
                active_fence_length = len(marker)

                current_lines.append(line)
                continue

            heading_match = self.HEADING_PATTERN.match(line)

            if not heading_match:
                current_lines.append(line)
                continue

            # Finish the previous section before changing
            # the current heading hierarchy.
            flush_section()

            current_lines = []

            heading_level = len(heading_match.group(1))
            heading_title = heading_match.group(2).strip()

            # Remove headings of the same or deeper level.
            while (
                heading_stack
                and heading_stack[-1][0] >= heading_level
            ):
                heading_stack.pop()

            heading_stack.append(
                (heading_level, heading_title)
            )

            heading_count += 1

            # Preserve the original heading in the extracted text.
            current_lines.append(line)

        flush_section()

        return sections, heading_count
