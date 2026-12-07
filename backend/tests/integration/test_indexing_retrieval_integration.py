from uuid import UUID

import pytest

from app.ai.embeddings.ollama import OllamaEmbeddingProvider
from app.documents.schemas import (
    DocumentChunk,
    DocumentFormat,
    DocumentIngestionResult,
    DocumentQualityReport,
)
from app.rag.services.indexing import DocumentIndexingService
from app.vectorstores.chroma import ChromaVectorStore


WORKSPACE_ID = UUID("11111111-1111-4111-8111-111111111111")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_ollama_chroma_rag_pipeline(tmp_path):
    """Verify real Ollama embeddings, indexing and ChromaDB retrieval."""

    embedding_provider = OllamaEmbeddingProvider(
        model="nomic-embed-text:latest",
        batch_size=1,
    )

    vector_store = ChromaVectorStore(
        persist_directory=tmp_path / "chroma",
        collection_name="integration_test",
    )

    chunk = DocumentChunk(
        chunk_id="integration-chunk-001",
        document_fingerprint="integration-document-001",
        text=(
            "Customers can request a full refund within "
            "14 calendar days of their booking date. "
            "Refunds are processed within 5 business days."
        ),
        chunk_index=0,
        source_name="refund-policy.md",
        source_format=DocumentFormat.MARKDOWN,
        heading="Refund Policy",
    )

    document = DocumentIngestionResult(
        source_name="refund-policy.md",
        source_format=DocumentFormat.MARKDOWN,
        document_fingerprint="integration-document-001",
        quality_report=DocumentQualityReport(
            is_usable=True,
            character_count=len(chunk.text),
            section_count=1,
            replacement_character_count=0,
            pages_without_text=0,
        ),
        chunks=[chunk],
    )

    indexing_service = DocumentIndexingService(
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    # Generate document embeddings and index the document.
    indexing_result = await indexing_service.index_document(
        document,
        workspace_id=WORKSPACE_ID,
    )

    assert indexing_result.indexed_chunk_count == 1

    # Embed a question and retrieve the relevant document chunk.
    query_embedding = await embedding_provider.embed_query(
        "How many days do customers have to request a refund?"
    )

    results = await vector_store.search(
        query_embedding=query_embedding,
        workspace_id=WORKSPACE_ID,
        limit=1,
    )

    assert len(results) == 1
    assert results[0].chunk.chunk_id == chunk.chunk_id
    assert results[0].chunk.source_name == "refund-policy.md"
    assert "14 calendar days" in results[0].chunk.text