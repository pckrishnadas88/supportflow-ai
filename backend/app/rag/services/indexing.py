
from dataclasses import dataclass
from uuid import UUID

from app.ai.embeddings.base import EmbeddingProvider
from app.documents.schemas import DocumentIngestionResult
from app.vectorstores.base import VectorStore


class DocumentIndexingError(Exception):
    """Raised when document indexing fails."""


@dataclass(frozen=True)
class IndexingResult:
    """Summary of a successfully indexed document."""

    document_fingerprint: str
    indexed_chunk_count: int


class DocumentIndexingService:
    """Coordinates document embeddings and workspace-scoped storage."""

    def __init__(
        self,
        embedding_provider: EmbeddingProvider,
        vector_store: VectorStore,
    ) -> None:
        self.embedding_provider = embedding_provider
        self.vector_store = vector_store

    async def index_document(
        self,
        document: DocumentIngestionResult,
        workspace_id: UUID,
    ) -> IndexingResult:
        chunks = document.chunks

        if not chunks:
            return IndexingResult(
                document_fingerprint=document.document_fingerprint,
                indexed_chunk_count=0,
            )

        texts = [chunk.text for chunk in chunks]

        embeddings = await self.embedding_provider.embed_documents(texts)

        if len(embeddings) != len(chunks):
            raise DocumentIndexingError(
                "Embedding count does not match document chunk count"
            )

        await self.vector_store.upsert_chunks(
            chunks,
            embeddings,
            workspace_id=workspace_id,
        )

        return IndexingResult(
            document_fingerprint=document.document_fingerprint,
            indexed_chunk_count=len(chunks),
        )

    async def delete_document(
        self,
        document_fingerprint: str,
        workspace_id: UUID,
    ) -> int:
        """Delete indexed chunks belonging to a workspace document."""

        return await self.vector_store.delete_document(
            document_fingerprint,
            workspace_id=workspace_id,
        )
