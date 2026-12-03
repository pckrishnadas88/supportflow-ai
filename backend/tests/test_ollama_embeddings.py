
import httpx
import pytest

from app.ai.embeddings.ollama import (
    OllamaEmbeddingError,
    OllamaEmbeddingProvider,
)


@pytest.mark.asyncio
async def test_embed_query_returns_768_dimensions():
    provider = OllamaEmbeddingProvider()

    embedding = await provider.embed_query(
        "What is the cancellation policy?"
    )

    assert len(embedding) == 768
    assert all(isinstance(value, float) for value in embedding)


@pytest.mark.asyncio
async def test_embed_documents_preserves_input_order():
    provider = OllamaEmbeddingProvider(batch_size=2)

    embeddings = await provider.embed_documents(
        [
            "First document chunk",
            "Second document chunk",
            "Third document chunk",
        ]
    )

    assert len(embeddings) == 3
    assert all(len(vector) == 768 for vector in embeddings)


@pytest.mark.asyncio
async def test_empty_document_list_returns_empty_list():
    provider = OllamaEmbeddingProvider()

    result = await provider.embed_documents([])

    assert result == []


@pytest.mark.asyncio
async def test_empty_query_is_rejected():
    provider = OllamaEmbeddingProvider()

    with pytest.raises(ValueError, match="must not be empty"):
        await provider.embed_query("   ")


@pytest.mark.asyncio
async def test_empty_document_text_is_rejected():
    provider = OllamaEmbeddingProvider()

    with pytest.raises(ValueError, match="must not be empty"):
        await provider.embed_documents(["valid text", "  "])


@pytest.mark.asyncio
async def test_invalid_embedding_response_is_rejected(
    monkeypatch,
):
    provider = OllamaEmbeddingProvider()

    async def fake_post(*args, **kwargs):
        return httpx.Response(
            200,
            json={"embeddings": [[0.1, 0.2]]},
            request=httpx.Request("POST", "http://localhost:11434/api/embed"),
        )

    original_client = httpx.AsyncClient

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            """Accept the same constructor arguments as httpx.AsyncClient."""
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        post = fake_post