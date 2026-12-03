from dataclasses import dataclass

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
    """
    Coordinates document embedding generation and vector storage.

    Responsibilities:
    1. Receive an already processed document.
    2. Extract text from its chunks.
    3. Generate embeddings through the configured provider.
    4. Store chunks and embeddings in the vector database.
    """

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
    ) -> IndexingResult:
        chunks = document.chunks

        # Nothing to index if document processing produced no chunks.
        if not chunks:
            return IndexingResult(
                document_fingerprint=document.document_fingerprint,
                indexed_chunk_count=0,
            )

        # Extract the text that will be converted into vectors.
        texts = [chunk.text for chunk in chunks]

        # Generate embeddings using the configured embedding provider.
        embeddings = await self.embedding_provider.embed_documents(texts)

        # Every chunk must have exactly one corresponding embedding.
        if len(embeddings) != len(chunks):
            raise DocumentIndexingError(
                "Embedding count does not match document chunk count"
            )

        # Persist chunks and their embeddings in the vector database.
        await self.vector_store.upsert_chunks(chunks, embeddings)

        return IndexingResult(
            document_fingerprint=document.document_fingerprint,
            indexed_chunk_count=len(chunks),
        )