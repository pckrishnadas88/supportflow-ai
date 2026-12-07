import pytest
from uuid import UUID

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


def create_sample_document():
    """Create a small synthetic refund policy document."""

    fingerprint = "integration-test-refund-policy"

    chunks = [
        DocumentChunk(
            chunk_id="integration-chunk-1",
            document_fingerprint=fingerprint,
            text="Customers can request a refund within seven days of booking.",
            chunk_index=0,
            source_name="refund-policy.md",
            source_format=DocumentFormat.MARKDOWN,
            page_number=None,
            heading="Refund Eligibility",
            metadata={},
        ),
        DocumentChunk(
            chunk_id="integration-chunk-2",
            document_fingerprint=fingerprint,
            text="Approved refunds are processed within five business days.",
            chunk_index=1,
            source_name="refund-policy.md",
            source_format=DocumentFormat.MARKDOWN,
            page_number=None,
            heading="Refund Processing",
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


@pytest.mark.asyncio
async def test_real_ollama_to_chromadb_pipeline(tmp_path):
    # Use a temporary database rather than the project's real database.
    vector_store = ChromaVectorStore(
        persist_directory=tmp_path / "chroma",
        collection_name="integration_test",
    )

    embedding_provider = OllamaEmbeddingProvider(
        model="nomic-embed-text:latest",
        batch_size=2,
        expected_dimensions=768,
    )

    indexing_service = DocumentIndexingService(
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    document = create_sample_document()

    # Step 1: Generate real embeddings and store the document.
    indexing_result = await indexing_service.index_document(
        document,
        workspace_id=WORKSPACE_ID,
    )

    assert indexing_result.indexed_chunk_count == 2

    # Step 2: Convert the user's question into a real embedding.
    query = "How many days do customers have to request a refund?"
    query_embedding = await embedding_provider.embed_query(query)

    assert len(query_embedding) == 768

    # Step 3: Retrieve chunks from this workspace only.
    results = await vector_store.search(
        query_embedding=query_embedding,
        workspace_id=WORKSPACE_ID,
        limit=2,
    )

    assert len(results) > 0

    # Step 4: Verify the relevant policy information was retrieved.
    retrieved_texts = [item.chunk.text for item in results]

    assert any("seven days" in text for text in retrieved_texts)
    assert all(item.distance >= 0 for item in results)

    print("\nIntegration pipeline successful")
    print("Indexed chunks:", indexing_result.indexed_chunk_count)
    print("Embedding dimensions:", len(query_embedding))
    print("Retrieved chunks:")

    for item in results:
        print(f"- {item.chunk.text}")
        print(f"  Distance: {item.distance:.4f}")