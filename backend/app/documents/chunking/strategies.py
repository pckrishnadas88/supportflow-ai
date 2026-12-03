
"""
Document chunking strategies.

Implements paragraph-aware character chunking with configurable
overlap.

Each extracted section is chunked independently. This preserves
PDF page boundaries and their original page references.
"""

import re

from app.documents.schemas import (
    DocumentChunk,
    ExtractedDocument,
)
from app.documents.services.identifiers import (
    generate_chunk_id,
    generate_document_fingerprint,
)

class ParagraphChunker:
    """Splits extracted documents into paragraph-aware chunks."""

    def __init__(
        self,
        chunk_size: int = 1200,
        chunk_overlap: int = 150,
    ):
        """
        Initialize the chunker.

        Args:
            chunk_size: Maximum number of characters per chunk.
            chunk_overlap: Approximate number of overlapping
                characters between consecutive chunks.
        """

        if chunk_size <= 0:
            raise ValueError("Chunk size must be greater than zero.")

        if chunk_overlap < 0:
            raise ValueError("Chunk overlap cannot be negative.")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "Chunk overlap must be smaller than chunk size."
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    
    def chunk_document(
        self,
        document: ExtractedDocument,
    ) -> list[DocumentChunk]:
        """
        Split an extracted document into identified chunks.

        Every generated chunk receives:
        - A deterministic document fingerprint.
        - A deterministic chunk ID.
        - Its original source and page references.
        """

        # Generate the document fingerprint only once.
        document_fingerprint = generate_document_fingerprint(
            document
        )

        chunks: list[DocumentChunk] = []

        for section in document.sections:
            section_chunks = self._chunk_text(section.text)

            for chunk_text in section_chunks:

                # The index is unique within this document.
                chunk_index = len(chunks)

                # Generate a stable identifier for this chunk.
                chunk_id = generate_chunk_id(
                    document_fingerprint=document_fingerprint,
                    chunk_index=chunk_index,
                    text=chunk_text,
                    page_number=section.page_number,
                    heading=section.heading,
                )

                chunks.append(
                    DocumentChunk(
                        chunk_id=chunk_id,
                        document_fingerprint=document_fingerprint,
                        text=chunk_text,
                        chunk_index=chunk_index,
                        source_name=document.source_name,
                        source_format=document.source_format,
                        page_number=section.page_number,
                        heading=section.heading,
                        metadata=dict(document.metadata),
                    )
                )

        if not chunks:
            raise ValueError(
                f"Document contains no content to chunk: "
                f"{document.source_name}"
            )

        return chunks


    def _chunk_text(self, text: str) -> list[str]:
        """
        Split text using paragraph boundaries where possible.

        Oversized paragraphs are split into smaller character
        windows with overlap.
        """

        paragraphs = [
            paragraph.strip()
            for paragraph in re.split(r"\n[ \t]*\n+", text.strip())
            if paragraph.strip()
        ]

        chunks: list[str] = []
        current_chunk = ""

        for paragraph in paragraphs:

            # An individual paragraph is larger than the limit.
            # Flush the current chunk before splitting it.
            if len(paragraph) > self.chunk_size:

                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""

                chunks.extend(
                    self._split_oversized_paragraph(paragraph)
                )
                continue

            if not current_chunk:
                current_chunk = paragraph
                continue

            combined = f"{current_chunk}\n\n{paragraph}"

            if len(combined) <= self.chunk_size:
                current_chunk = combined
                continue

            # The next paragraph would exceed the chunk limit.
            chunks.append(current_chunk)

            current_chunk = self._start_next_chunk(
                previous_chunk=current_chunk,
                next_paragraph=paragraph,
            )

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def _start_next_chunk(
        self,
        previous_chunk: str,
        next_paragraph: str,
    ) -> str:
        """Start a new chunk with a suffix of the previous chunk."""

        if self.chunk_overlap == 0:
            return next_paragraph

        # Calculate how much previous content we can retain.
        available = (
            self.chunk_size - len(next_paragraph) - 2
        )

        if available <= 0:
            return next_paragraph

        overlap_size = min(
            self.chunk_overlap,
            available,
            len(previous_chunk),
        )

        overlap_start = len(previous_chunk) - overlap_size
        overlap_text = previous_chunk[overlap_start:]

        # Avoid starting the overlap in the middle of a word.
        if overlap_start > 0:
            boundary = overlap_text.find(" ")

            if boundary != -1:
                overlap_text = overlap_text[boundary + 1:]

        if not overlap_text:
            return next_paragraph

        return f"{overlap_text}\n\n{next_paragraph}"

    def _split_oversized_paragraph(
        self,
        paragraph: str,
    ) -> list[str]:
        """
        Split an oversized paragraph into overlapping windows.

        A nearby whitespace boundary is preferred to reduce
        splitting words, while respecting the maximum size.
        """

        chunks: list[str] = []
        start = 0
        text_length = len(paragraph)

        while start < text_length:

            end = min(
                start + self.chunk_size,
                text_length,
            )

            if end < text_length:
                # Prefer a word boundary near the end of the window.
                minimum_boundary = (
                    start + int(self.chunk_size * 0.8)
                )

                boundary = paragraph.rfind(
                    " ",
                    minimum_boundary,
                    end,
                )

                if boundary > start:
                    end = boundary

            chunk_text = paragraph[start:end].strip()

            if chunk_text:
                chunks.append(chunk_text)

            if end >= text_length:
                break

            if self.chunk_overlap == 0:
                start = end
                continue

            # Advance while retaining the configured overlap.
            next_start = max(
                start + 1,
                end - self.chunk_overlap,
            )

            # Prefer starting the next window at a word boundary.
            boundary = paragraph.find(" ", next_start, end)

            if boundary != -1:
                next_start = boundary + 1

            start = next_start

        return chunks
