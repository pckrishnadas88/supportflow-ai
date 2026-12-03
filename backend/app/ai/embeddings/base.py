
from typing import Protocol, Sequence


class EmbeddingProvider(Protocol):
    """
    Provider-independent contract for generating text embeddings.

    Implementations may use Ollama, Azure OpenAI or another
    compatible embedding service.
    """

    async def embed_documents(
        self,
        texts: Sequence[str],
    ) -> list[list[float]]:
        """
        Generate embeddings for multiple document chunks.

        The returned vectors must preserve the input order.
        """
        ...

    async def embed_query(
        self,
        text: str,
    ) -> list[float]:
        """
        Generate an embedding for a single user query.
        """
        ...
