
"""Provider-independent vector storage contract."""

from typing import Protocol, Sequence
from uuid import UUID

from app.documents.schemas import DocumentChunk


class RetrievedChunk:
    """A document chunk returned by similarity search."""

    def __init__(
        self,
        chunk: DocumentChunk,
        distance: float,
    ) -> None:
        self.chunk = chunk
        self.distance = distance


class VectorStore(Protocol):
    """Contract for workspace-isolated vector storage."""

    async def upsert_chunks(
        self,
        chunks: Sequence[DocumentChunk],
        embeddings: Sequence[list[float]],
        workspace_id: UUID,
    ) -> None:
        """Store or update chunks belonging to a workspace."""
        ...

    async def search(
        self,
        query_embedding: Sequence[float],
        workspace_id: UUID,
        limit: int = 5,
    ) -> list[RetrievedChunk]:
        """Search only within the specified workspace."""
        ...

    async def delete_document(
        self,
        document_fingerprint: str,
        workspace_id: UUID,
    ) -> int:
        """Delete a document's chunks from the specified workspace."""
        ...
