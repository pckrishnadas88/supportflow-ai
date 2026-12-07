
"""Workspace-scoped retrieval service."""

from uuid import UUID

from app.ai.embeddings.base import EmbeddingProvider
from app.vectorstores.base import RetrievedChunk, VectorStore


class RetrievalService:
    """Embeds questions and retrieves workspace-specific document chunks."""

    def __init__(
        self,
        embedding_provider: EmbeddingProvider,
        vector_store: VectorStore,
    ) -> None:
        self.embedding_provider = embedding_provider
        self.vector_store = vector_store

    async def retrieve(
        self,
        query: str,
        workspace_id: UUID,
        limit: int = 5,
    ) -> list[RetrievedChunk]:
        """Retrieve relevant chunks only from the specified workspace."""

        if not query.strip():
            raise ValueError("Search query must not be empty")

        if limit < 1:
            raise ValueError("Search limit must be at least 1")

        query_embedding = await self.embedding_provider.embed_query(query)

        return await self.vector_store.search(
            query_embedding=query_embedding,
            workspace_id=workspace_id,
            limit=limit,
        )
