
"""
Document ingestion service.

Coordinates document validation, extraction, quality assessment,
normalization, chunking and deterministic identifier generation.

The output is a structured document containing chunks ready
for the embedding and retrieval pipeline.
"""

from pathlib import Path

from app.documents.chunking.strategies import ParagraphChunker
from app.documents.loaders.markdown import MarkdownLoader
from app.documents.loaders.pdf import PDFLoader
from app.documents.schemas import (
    DocumentFormat,
    DocumentIngestionResult,
)
from app.documents.services.identifiers import (
    generate_document_fingerprint,
)
from app.documents.services.normalization import DocumentNormalizer
from app.documents.services.quality import DocumentQualityAnalyzer
from app.documents.services.validation import DocumentValidator


class DocumentIngestionService:
    """Coordinates the complete document ingestion workflow."""

    def __init__(self):
        # Initialize reusable pipeline components.
        self.validator = DocumentValidator()

        self.markdown_loader = MarkdownLoader()
        self.pdf_loader = PDFLoader()

        self.quality_analyzer = DocumentQualityAnalyzer()
        self.normalizer = DocumentNormalizer()

        self.chunker = ParagraphChunker(
            chunk_size=1200,
            chunk_overlap=150,
        )

    def ingest(
        self,
        file_path: str | Path,
    ) -> DocumentIngestionResult:
        """
        Process a Markdown or PDF document.

        Processing order:

        1. Validate the source file.
        2. Extract document content.
        3. Assess extraction quality.
        4. Normalize extracted content.
        5. Generate document chunks.
        6. Generate deterministic identifiers.
        7. Return the complete ingestion result.
        """

        # Step 1: Validate the document before extraction.
        validated_path = self.validator.validate_file(
            file_path
        )

        # Step 2: Select the appropriate document loader.
        extension = validated_path.suffix.lower()

        if extension in {".md", ".markdown"}:
            extracted_document = self.markdown_loader.load(
                validated_path
            )

        elif extension == ".pdf":
            extracted_document = self.pdf_loader.load(
                validated_path
            )

        else:
            # Normally rejected by the validator first.
            raise ValueError(
                f"Unsupported document format: {extension}"
            )

        # Step 3: Assess the extracted content.
        # Do this before normalization so extraction problems
        # are not hidden by subsequent cleanup.
        quality_report = self.quality_analyzer.analyze(
            extracted_document
        )

        if not quality_report.is_usable:
            raise ValueError(
                f"Document has no usable content: "
                f"{validated_path.name}"
            )

        # Step 4: Normalize the extracted document.
        normalized_document = self.normalizer.normalize_document(
            extracted_document
        )

        # Step 5: Split the normalized document into chunks.
        chunks = self.chunker.chunk_document(
            normalized_document
        )

        # Step 6: Generate the fingerprint from the same
        # normalized content used by the chunker.
        document_fingerprint = generate_document_fingerprint(
            normalized_document
        )

        # Step 7: Return the complete ingestion result.
        return DocumentIngestionResult(
            source_name=normalized_document.source_name,
            source_format=normalized_document.source_format,
            document_fingerprint=document_fingerprint,
            quality_report=quality_report,
            chunks=chunks,
        )
