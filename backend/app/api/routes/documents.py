
"""
Document API.

Supports uploading, listing, deleting and re-indexing
knowledge-base documents within an authenticated workspace.
"""

from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.api.dependencies import ApplicationServices, get_services
from app.api.schemas import (
    DocumentDeleteResponse,
    DocumentListItem,
    DocumentListResponse,
    DocumentUploadResponse,
)
from app.auth.dependencies import (
    WorkspaceContext,
    get_current_workspace,
)
from app.documents.services.validation import DocumentValidationError
from app.documents.services.persistence import (
    create_document_record,
    delete_document_record,
    get_document_record,
    list_documents,
    update_document_indexing_status,
)
from app.documents.storage.local import LocalDocumentStorage


router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIRECTORY = Path("data/uploads")


@router.post(
    "",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile = File(...),
    workspace_context: WorkspaceContext = Depends(get_current_workspace),
    services: ApplicationServices = Depends(get_services),
) -> DocumentUploadResponse:
    """Upload, persist and index a knowledge-base document."""

    workspace_id = workspace_context.workspace.id

    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required.",
        )

    source_name = Path(file.filename.replace("\\", "/")).name
    suffix = Path(source_name).suffix.lower()

    if suffix not in {".md", ".markdown", ".pdf"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only Markdown and PDF files are supported.",
        )

    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None

    try:
        with NamedTemporaryFile(
            dir=UPLOAD_DIRECTORY,
            suffix=suffix,
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            total_size = 0

            max_size = (
                services.document_ingestion.validator.max_file_size_bytes
            )

            while content := await file.read(1024 * 1024):
                total_size += len(content)

                if total_size > max_size:
                    raise HTTPException(
                        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                        detail="Document exceeds the 20 MB upload limit.",
                    )

                temporary_file.write(content)

        ingested_document = services.document_ingestion.ingest(
            temporary_path,
            source_name=source_name,
        )

        storage = LocalDocumentStorage()

        stored_path = storage.save(
            source_path=temporary_path,
            workspace_id=workspace_id,
            file_format=suffix,
        )

        try:
            document_record = await create_document_record(
                workspace_id=workspace_id,
                original_filename=source_name,
                storage_path=stored_path,
                file_format=ingested_document.source_format,
                content_type=file.content_type,
                file_size_bytes=total_size,
                fingerprint=ingested_document.document_fingerprint,
            )
        except Exception:
            Path(stored_path).unlink(missing_ok=True)
            raise

        try:
            indexing_result = await services.document_indexing.index_document(
                ingested_document,
                workspace_id=workspace_id,
            )

            await update_document_indexing_status(
                document_record.id,
                workspace_id=workspace_id,
                status="indexed",
                indexed_chunk_count=indexing_result.indexed_chunk_count,
            )

        except Exception as exc:
            await update_document_indexing_status(
                document_record.id,
                workspace_id=workspace_id,
                status="failed",
                error=str(exc)[:2000],
            )

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=(
                    "Document was saved, but indexing failed. "
                    "Its status has been recorded as failed."
                ),
            ) from exc

        return DocumentUploadResponse(
            source_name=ingested_document.source_name,
            source_format=ingested_document.source_format,
            document_fingerprint=ingested_document.document_fingerprint,
            indexed_chunk_count=indexing_result.indexed_chunk_count,
            quality_report=ingested_document.quality_report,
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


@router.get(
    "",
    response_model=DocumentListResponse,
)
async def get_documents(
    workspace_context: WorkspaceContext = Depends(get_current_workspace),
) -> DocumentListResponse:
    """List documents in the authenticated workspace."""

    documents, total = await list_documents(
        workspace_id=workspace_context.workspace.id,
    )

    return DocumentListResponse(
        documents=[
            DocumentListItem(
                id=document.id,
                original_filename=document.original_filename,
                file_format=document.file_format,
                content_type=document.content_type,
                file_size_bytes=document.file_size_bytes,
                indexing_status=document.indexing_status,
                indexed_chunk_count=document.indexed_chunk_count,
                indexing_error=document.indexing_error,
                indexed_at=document.indexed_at,
                created_at=document.created_at,
            )
            for document in documents
        ],
        total=total,
    )


@router.delete(
    "/{document_id}",
    response_model=DocumentDeleteResponse,
)
async def delete_document(
    document_id: UUID,
    workspace_context: WorkspaceContext = Depends(get_current_workspace),
    services: ApplicationServices = Depends(get_services),
) -> DocumentDeleteResponse:
    """Delete a document from ChromaDB, disk and PostgreSQL."""

    workspace_id = workspace_context.workspace.id

    document = await get_document_record(
        document_id=document_id,
        workspace_id=workspace_id,
    )

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    storage_root = UPLOAD_DIRECTORY.resolve()
    stored_file = Path(document.storage_path).resolve()

    if not stored_file.is_relative_to(storage_root):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Invalid document storage path.",
        )

    try:
        deleted_chunk_count = (
            await services.document_indexing.delete_document(
                document.fingerprint,
                workspace_id=workspace_id,
            )
        )

        stored_file.unlink(missing_ok=True)

        await delete_document_record(
            document_id=document_id,
            workspace_id=workspace_id,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document deletion failed. Please retry.",
        ) from exc

    return DocumentDeleteResponse(
        id=document_id,
        original_filename=document.original_filename,
        deleted_chunk_count=deleted_chunk_count,
        message="Document deleted successfully.",
    )


@router.post(
    "/{document_id}/reindex",
    response_model=DocumentUploadResponse,
)
async def reindex_document(
    document_id: UUID,
    workspace_context: WorkspaceContext = Depends(get_current_workspace),
    services: ApplicationServices = Depends(get_services),
) -> DocumentUploadResponse:
    """
    Re-process and re-index an existing document.

    Uses the original uploaded file from permanent storage.
    No new upload is required.
    """

    workspace_id = workspace_context.workspace.id

    document = await get_document_record(
        document_id=document_id,
        workspace_id=workspace_id,
    )

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    storage_root = UPLOAD_DIRECTORY.resolve()
    stored_file = Path(document.storage_path).resolve()

    if not stored_file.is_relative_to(storage_root):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Invalid document storage path.",
        )

    if not stored_file.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Original document file is missing from storage.",
        )

    await update_document_indexing_status(
        document_id,
        workspace_id=workspace_id,
        status="pending",
    )

    try:
        ingested_document = services.document_ingestion.ingest(
            stored_file,
            source_name=document.original_filename,
        )

        if (
            ingested_document.document_fingerprint
            != document.fingerprint
        ):
            raise ValueError(
                "Document fingerprint changed. "
                "The stored file does not match its database record."
            )

        indexing_result = await services.document_indexing.index_document(
            ingested_document,
            workspace_id=workspace_id,
        )

        await update_document_indexing_status(
            document_id,
            workspace_id=workspace_id,
            status="indexed",
            indexed_chunk_count=indexing_result.indexed_chunk_count,
        )

        return DocumentUploadResponse(
            source_name=ingested_document.source_name,
            source_format=ingested_document.source_format,
            document_fingerprint=ingested_document.document_fingerprint,
            indexed_chunk_count=indexing_result.indexed_chunk_count,
            quality_report=ingested_document.quality_report,
        )

    except Exception as exc:
        await update_document_indexing_status(
            document_id,
            workspace_id=workspace_id,
            status="failed",
            error=str(exc)[:2000],
        )

        if isinstance(exc, ValueError):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(exc),
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document re-indexing failed. Check its indexing status.",
        ) from exc
