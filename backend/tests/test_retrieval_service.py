
import pytest

from app.documents.schemas import DocumentChunk, DocumentFormat
from app.rag.services.retrieval import RetrievalService
from app.vectorstores.base import RetrievedChunk


class FakeEmbeddingProvider:
    async def embed_query(self, text: str) -> list[float]:
        return [0.1, 0.2, 0.3]

    async def embed_documents(self, texts):
        return []


class FakeVectorStore:
    def __init__(self):
        self.received_embedding = None
        self.received_limit = None

    async def search(self, query_embedding, limit=5):
        self.received_embedding = list(query_embedding)
        self.received_limit = limit

        chunk = DocumentChunk(
            chunk_id="chunk-001",
            document_fingerprint="document-001",
            text="Customers can request refunds within 14 days.",
            chunk_index=0,
            source_name="refund-policy.md",
            source_format=DocumentFormat.MARKDOWN,
            heading="Refund Policy",
        )

        return [
            RetrievedChunk(
                chunk=chunk,
                distance=0.12,
            )
        ]

    async def upsert_chunks(self, chunks, embeddings):
        pass

    async def delete_document(self, document_fingerprint):
        return 0


@pytest.mark.asyncio
async def test_retrieve_returns_relevant_chunks():
    embedding_provider = FakeEmbeddingProvider()
    vector_store = FakeVectorStore()

    service = RetrievalService(
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    results = await service.retrieve(
        "What is the refund period?"
    )

    assert len(results) == 1
    assert results[0].chunk.source_name == "refund-policy.md"
    assert "14 days" in results[0].chunk.text


@pytest.mark.asyncio
async def test_retrieve_passes_embedding_to_vector_store():
    embedding_provider = FakeEmbeddingProvider()
    vector_store = FakeVectorStore()

    service = RetrievalService(
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    await service.retrieve("What is the refund period?", limit=3)

    assert vector_store.received_embedding == [0.1, 0.2, 0.3]
    assert vector_store.received_limit == 3


@pytest.mark.asyncio
async def test_retrieve_rejects_empty_query():
    service = RetrievalService(
        embedding_provider=FakeEmbeddingProvider(),
        vector_store=FakeVectorStore(),
    )

    with pytest.raises(ValueError, match="Search query"):
        await service.retrieve("   ")


@pytest.mark.asyncio
async def test_retrieve_rejects_invalid_limit():
    service = RetrievalService(
        embedding_provider=FakeEmbeddingProvider(),
        vector_store=FakeVectorStore(),
    )

    with pytest.raises(ValueError, match="Search limit"):
        await service.retrieve("Refund policy", limit=0)
