"""Provider-independent vector storage contract."""

from typing import Protocol, Sequence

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
    """Contract for vector database implementations."""

    async def upsert_chunks(
        self,
        chunks: Sequence[DocumentChunk],
        embeddings: Sequence[list[float]],
    ) -> None:
        """Store or update document chunks and their embeddings."""
        ...

    async def search(
        self,
        query_embedding: Sequence[float],
        limit: int = 5,
    ) -> list[RetrievedChunk]:
        """Find the most similar document chunks."""
        ...

    async def delete_document(
        self,
        document_fingerprint: str,
    ) -> int:
        """Delete all chunks belonging to a document."""
        ...