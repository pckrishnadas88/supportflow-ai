
"""Retrieval service for finding relevant document chunks."""

from app.ai.embeddings.base import EmbeddingProvider
from app.vectorstores.base import RetrievedChunk, VectorStore


class RetrievalService:
    """
    Converts user questions into embeddings and retrieves
    relevant document chunks from the configured vector store.
    """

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
        limit: int = 5,
    ) -> list[RetrievedChunk]:
        """
        Retrieve the most relevant chunks for a user question.
        """

        if not query.strip():
            raise ValueError("Search query must not be empty")

        if limit < 1:
            raise ValueError("Search limit must be at least 1")

        # Convert the user's question into an embedding vector.
        query_embedding = await self.embedding_provider.embed_query(query)

        # Search the vector database using that embedding.
        results = await self.vector_store.search(
            query_embedding=query_embedding,
            limit=limit,
        )

        return results
