
from collections.abc import Sequence

import httpx

from app.ai.embeddings.base import EmbeddingProvider


class OllamaEmbeddingError(Exception):
    """Raised when Ollama embedding generation fails."""


class OllamaEmbeddingProvider:
    """
    Embedding provider backed by Ollama's local API.

    Supports batch processing to control memory usage when
    embedding large collections of document chunks.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "nomic-embed-text:latest",
        batch_size: int = 16,
        timeout: float = 120.0,
        expected_dimensions: int = 768,
    ) -> None:
        if batch_size < 1:
            raise ValueError("batch_size must be at least 1")

        if expected_dimensions < 1:
            raise ValueError("expected_dimensions must be positive")

        self.base_url = base_url.rstrip("/")
        self.model = model
        self.batch_size = batch_size
        self.timeout = timeout
        self.expected_dimensions = expected_dimensions

    async def embed_documents(
        self,
        texts: Sequence[str],
    ) -> list[list[float]]:
        """Generate embeddings in batches while preserving input order."""

        if not texts:
            return []

        if any(not text.strip() for text in texts):
            raise ValueError("Document texts must not be empty")

        embeddings: list[list[float]] = []

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for start in range(0, len(texts), self.batch_size):
                batch = texts[start : start + self.batch_size]

                batch_embeddings = await self._embed_batch(
                    client,
                    batch,
                )

                embeddings.extend(batch_embeddings)

        return embeddings

    async def embed_query(self, text: str) -> list[float]:
        """Generate an embedding for a single user query."""

        if not text.strip():
            raise ValueError("Query text must not be empty")

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            embeddings = await self._embed_batch(client, [text])

        return embeddings[0]

    async def _embed_batch(
        self,
        client: httpx.AsyncClient,
        texts: Sequence[str],
    ) -> list[list[float]]:
        """Call Ollama and validate its embedding response."""

        try:
            response = await client.post(
                f"{self.base_url}/api/embed",
                json={
                    "model": self.model,
                    "input": list(texts),
                },
            )

            response.raise_for_status()
            data = response.json()

        except httpx.HTTPError as exc:
            raise OllamaEmbeddingError(
                f"Could not communicate with Ollama: {exc}"
            ) from exc

        except ValueError as exc:
            raise OllamaEmbeddingError(
                "Ollama returned invalid JSON"
            ) from exc

        raw_embeddings = data.get("embeddings")

        if not isinstance(raw_embeddings, list):
            raise OllamaEmbeddingError(
                "Ollama response does not contain an embeddings list"
            )

        if len(raw_embeddings) != len(texts):
            raise OllamaEmbeddingError(
                "Embedding count does not match input count"
            )

        validated_embeddings: list[list[float]] = []

        for vector in raw_embeddings:
            if not isinstance(vector, list):
                raise OllamaEmbeddingError(
                    "Embedding must be a list"
                )

            if len(vector) != self.expected_dimensions:
                raise OllamaEmbeddingError(
                    f"Expected {self.expected_dimensions} dimensions, "
                    f"received {len(vector)}"
                )

            if not all(
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                for value in vector
            ):
                raise OllamaEmbeddingError(
                    "Embedding contains non-numeric values"
                )

            validated_embeddings.append(
                [float(value) for value in vector]
            )

        return validated_embeddings
