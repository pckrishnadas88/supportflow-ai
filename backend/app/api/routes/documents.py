"""
Document upload API.

Accepts Markdown and PDF files, processes them,
generates embeddings and stores the chunks in ChromaDB.
"""

from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.api.dependencies import ApplicationServices, get_services
from app.api.schemas import DocumentUploadResponse
from app.documents.services.validation import DocumentValidationError

router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIRECTORY = Path("data/uploads")


@router.post(
    "",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile = File(...),
    services: ApplicationServices = Depends(get_services),
) -> DocumentUploadResponse:
    """Upload, process and index a support document."""

    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A filename is required.",
        )

    suffix = Path(file.filename).suffix.lower()

    if suffix not in {".md", ".markdown", ".pdf"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only Markdown and PDF files are supported.",
        )

    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)

    temporary_path: Path | None = None

    try:
        # Save the uploaded file temporarily.
        # The ingestion service performs the authoritative
        # file-size and file-content validation.
        with NamedTemporaryFile(
            dir=UPLOAD_DIRECTORY,
            suffix=suffix,
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)

            total_size = 0
            max_size = services.document_ingestion.validator.max_file_size_bytes

            while content := await file.read(1024 * 1024):
                total_size += len(content)

                if total_size > max_size:
                    raise HTTPException(
                        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                        detail="Document exceeds the 20 MB upload limit.",
                    )

                temporary_file.write(content)

        # Process the uploaded document.
        document = services.document_ingestion.ingest(
            temporary_path,
            source_name=Path(file.filename.replace("\\", "/")).name,
        )

        # Generate embeddings and persist chunks.
        indexing_result = await services.document_indexing.index_document(
            document
        )

        return DocumentUploadResponse(
            source_name=document.source_name,
            source_format=document.source_format,
            document_fingerprint=document.document_fingerprint,
            indexed_chunk_count=indexing_result.indexed_chunk_count,
            quality_report=document.quality_report,
        )

    except HTTPException:
        raise

    except (DocumentValidationError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

        await file.close()