
"""
Document persistence service.

Manages document metadata and indexing status in PostgreSQL.
All operations are scoped to an authenticated workspace.
"""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select

from app.db.models import Document
from app.db.session import AsyncSessionFactory


async def create_document_record(
    *,
    workspace_id: UUID,
    original_filename: str,
    storage_path: str,
    file_format: str,
    content_type: str | None,
    file_size_bytes: int,
    fingerprint: str,
) -> Document:
    """Create a pending document record in a workspace."""

    async with AsyncSessionFactory() as session:
        document = Document(
            workspace_id=workspace_id,
            original_filename=original_filename,
            storage_path=storage_path,
            file_format=file_format,
            content_type=content_type,
            file_size_bytes=file_size_bytes,
            fingerprint=fingerprint,
            indexing_status="pending",
        )

        session.add(document)
        await session.commit()
        await session.refresh(document)

        return document


async def list_documents(
    *,
    workspace_id: UUID,
) -> tuple[list[Document], int]:
    """Return documents belonging to a workspace, newest first."""

    async with AsyncSessionFactory() as session:
        documents_result = await session.execute(
            select(Document)
            .where(Document.workspace_id == workspace_id)
            .order_by(Document.created_at.desc())
        )

        count_result = await session.execute(
            select(func.count(Document.id)).where(
                Document.workspace_id == workspace_id
            )
        )

        documents = list(documents_result.scalars().all())
        total = count_result.scalar_one()

        return documents, total


async def get_document_record(
    *,
    document_id: UUID,
    workspace_id: UUID,
) -> Document | None:
    """Retrieve a document belonging to the specified workspace."""

    async with AsyncSessionFactory() as session:
        result = await session.execute(
            select(Document).where(
                Document.id == document_id,
                Document.workspace_id == workspace_id,
            )
        )

        return result.scalar_one_or_none()


async def delete_document_record(
    *,
    document_id: UUID,
    workspace_id: UUID,
) -> None:
    """Delete a document metadata record from a workspace."""

    async with AsyncSessionFactory() as session:
        result = await session.execute(
            select(Document).where(
                Document.id == document_id,
                Document.workspace_id == workspace_id,
            )
        )

        document = result.scalar_one_or_none()

        if document is None:
            raise ValueError(
                f"Document not found in workspace: {document_id}"
            )

        await session.delete(document)
        await session.commit()


async def update_document_indexing_status(
    document_id: UUID,
    *,
    workspace_id: UUID,
    status: str,
    indexed_chunk_count: int = 0,
    error: str | None = None,
) -> None:
    """Update indexing status only within the specified workspace."""

    if status not in {"pending", "indexed", "failed"}:
        raise ValueError(f"Invalid indexing status: {status}")

    async with AsyncSessionFactory() as session:
        result = await session.execute(
            select(Document).where(
                Document.id == document_id,
                Document.workspace_id == workspace_id,
            )
        )

        document = result.scalar_one_or_none()

        if document is None:
            raise ValueError(
                f"Document not found in workspace: {document_id}"
            )

        document.indexing_status = status
        document.indexed_chunk_count = indexed_chunk_count
        document.indexing_error = error

        if status == "indexed":
            document.indexed_at = datetime.now(timezone.utc)
        else:
            document.indexed_at = None

        await session.commit()
