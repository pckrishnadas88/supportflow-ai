import pytest
from uuid import UUID

from app.documents.schemas import (
    DocumentChunk,
    DocumentFormat,
    DocumentIngestionResult,
    DocumentQualityReport,
)
from app.rag.services.indexing import (
    DocumentIndexingError,
    DocumentIndexingService,
)


WORKSPACE_ID = UUID("11111111-1111-4111-8111-111111111111")


def create_sample_ingestion_result():
    """Build a small document ingestion result for indexing tests."""
    fingerprint = "test-document-fingerprint"

    chunks = [
        DocumentChunk(
            chunk_id="chunk-1",
            document_fingerprint=fingerprint,
            text="Refunds are allowed within seven days.",
            chunk_index=0,
            source_name="refund-policy.md",
            source_format=DocumentFormat.MARKDOWN,
            page_number=None,
            heading="Refund Policy",
            metadata={},
        ),
        DocumentChunk(
            chunk_id="chunk-2",
            document_fingerprint=fingerprint,
            text="Refunds are processed within five business days.",
            chunk_index=1,
            source_name="refund-policy.md",
            source_format=DocumentFormat.MARKDOWN,
            page_number=None,
            heading="Processing Time",
            metadata={},
        ),
    ]

    return DocumentIngestionResult(
        source_name="refund-policy.md",
        source_format=DocumentFormat.MARKDOWN,
        document_fingerprint=fingerprint,
        quality_report=DocumentQualityReport(
            is_usable=True,
            character_count=100,
            section_count=1,
            replacement_character_count=0,
            pages_without_text=0,
            warnings=[],
        ),
        chunks=chunks,
    )


class FakeEmbeddingProvider:
    """Returns predictable vectors without calling Ollama."""

    async def embed_documents(self, texts):
        return [[0.1, 0.2, 0.3] for _ in texts]


class FakeVectorStore:
    """Captures data passed to the vector store."""

    def __init__(self):
        self.saved_chunks = []
        self.saved_embeddings = []
        self.saved_workspace_id = None

    async def upsert_chunks(self, chunks, embeddings, workspace_id):
        self.saved_chunks = list(chunks)
        self.saved_embeddings = list(embeddings)
        self.saved_workspace_id = workspace_id


class MismatchedEmbeddingProvider:
    """Simulates an embedding provider returning incomplete results."""

    async def embed_documents(self, texts):
        return []


@pytest.mark.asyncio
async def test_index_document_stores_chunks_and_embeddings():
    sample_ingestion_result = create_sample_ingestion_result()
    vector_store = FakeVectorStore()

    service = DocumentIndexingService(
        embedding_provider=FakeEmbeddingProvider(),
        vector_store=vector_store,
    )

    result = await service.index_document(
        sample_ingestion_result,
        workspace_id=WORKSPACE_ID,
    )

    assert result.document_fingerprint == (
        sample_ingestion_result.document_fingerprint
    )
    assert result.indexed_chunk_count == 2
    assert vector_store.saved_chunks == sample_ingestion_result.chunks
    assert len(vector_store.saved_embeddings) == 2
    assert vector_store.saved_workspace_id == WORKSPACE_ID


@pytest.mark.asyncio
async def test_index_document_rejects_mismatched_embedding_count():
    sample_ingestion_result = create_sample_ingestion_result()
    vector_store = FakeVectorStore()

    service = DocumentIndexingService(
        embedding_provider=MismatchedEmbeddingProvider(),
        vector_store=vector_store,
    )

    with pytest.raises(DocumentIndexingError):
        await service.index_document(
            sample_ingestion_result,
            workspace_id=WORKSPACE_ID,
        )

    # Invalid embeddings must never reach the vector store.
    assert vector_store.saved_chunks == []