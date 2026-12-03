
"""
PDF document loader.

Extracts text from PDF files page by page.

Each page becomes a separate ExtractedSection so that
page references remain available for future RAG citations.

OCR is intentionally not included in this implementation.
"""

from pathlib import Path

from pypdf import PdfReader

from app.documents.schemas import (
    DocumentFormat,
    ExtractedDocument,
    ExtractedSection,
)


class PDFLoader:
    """Loads text-based PDF documents."""

    SUPPORTED_EXTENSION = ".pdf"

    def load(self, file_path: str | Path) -> ExtractedDocument:
        """
        Extract text from a PDF document.

        Args:
            file_path: Location of the PDF file.

        Returns:
            ExtractedDocument containing one section per
            page with extractable text.

        Raises:
            ValueError: For unsupported, encrypted or
                text-empty PDF files.
            FileNotFoundError: If the file does not exist.
        """

        path = Path(file_path)

        # Validate the file extension.
        if path.suffix.lower() != self.SUPPORTED_EXTENSION:
            raise ValueError(
                f"Unsupported PDF file extension: {path.suffix}"
            )

        # Verify that the file exists.
        if not path.is_file():
            raise FileNotFoundError(
                f"PDF document not found: {path}"
            )

        # Open the PDF.
        reader = PdfReader(path, strict=False)

        # Password-protected PDFs are not supported yet.
        if reader.is_encrypted:
            raise ValueError(
                f"Encrypted PDF documents are not supported: {path.name}"
            )

        sections: list[ExtractedSection] = []
        pages_without_text = 0

        page_count = len(reader.pages)

        # Process pages individually to preserve page references.
        for page_number, page in enumerate(reader.pages, start=1):

            extracted_text = page.extract_text()

            # Some PDF pages contain only images or no text.
            if not extracted_text or not extracted_text.strip():
                pages_without_text += 1
                continue

            sections.append(
                ExtractedSection(
                    text=extracted_text.strip(),
                    page_number=page_number,
                )
            )

        # Reject empty or image-only documents.
        if not sections:
            raise ValueError(
                f"No extractable text found in PDF: {path.name}. "
                "The document may be empty or scanned."
            )

        return ExtractedDocument(
            source_name=path.name,
            source_format=DocumentFormat.PDF,
            sections=sections,
            metadata={
                "file_extension": path.suffix.lower(),
                "page_count": page_count,
                "pages_without_text": pages_without_text,
            },
        )
