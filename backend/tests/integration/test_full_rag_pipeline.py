"""Full RAG integration test using real Ollama and ChromaDB."""

from uuid import UUID

import pytest

from app.ai.embeddings.ollama import OllamaEmbeddingProvider
from app.ai.generation.ollama import OllamaChatProvider
from app.documents.schemas import (
    DocumentChunk,
    DocumentFormat,
    DocumentIngestionResult,
    DocumentQualityReport,
)
from app.rag.schemas import RAGAnswer
from app.rag.services.context import ContextAssembler
from app.rag.services.generation import AnswerGenerationService
from app.rag.services.indexing import DocumentIndexingService
from app.rag.services.pipeline import RAGPipeline
from app.rag.services.retrieval import RetrievalService
from app.vectorstores.chroma import ChromaVectorStore


WORKSPACE_ID = UUID("11111111-1111-4111-8111-111111111111")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_full_rag_pipeline_with_ollama_and_chroma(tmp_path):
    embedding_provider = OllamaEmbeddingProvider(
        model="nomic-embed-text:latest",
        batch_size=1,
    )

    vector_store = ChromaVectorStore(
        persist_directory=tmp_path / "chroma",
        collection_name="full_rag_integration",
    )

    chunk = DocumentChunk(
        chunk_id="full-rag-chunk-001",
        document_fingerprint="full-rag-document-001",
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
        document_fingerprint="full-rag-document-001",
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

    indexing_result = await indexing_service.index_document(
        document,
        workspace_id=WORKSPACE_ID,
    )

    assert indexing_result.indexed_chunk_count == 1

    retrieval_service = RetrievalService(
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    context_assembler = ContextAssembler()

    generation_provider = OllamaChatProvider(
        model="qwen3:4b-instruct",
        timeout=240.0,
    )

    answer_generation_service = AnswerGenerationService(
        generation_provider=generation_provider,
    )

    pipeline = RAGPipeline(
        retrieval_service=retrieval_service,
        context_assembler=context_assembler,
        answer_generation_service=answer_generation_service,
    )

    result = await pipeline.answer(
        question="How many days do customers have to request a refund?",
        workspace_id=WORKSPACE_ID,
    )

    assert isinstance(result, RAGAnswer)
    assert result.answer.strip()
    assert "14" in result.answer
    assert "refund" in result.answer.lower()

    assert len(result.sources) >= 1
    assert any(
        source.source_name == "refund-policy.md"
        for source in result.sources
    )
    assert any(
        source.heading == "Refund Policy"
        for source in result.sources
    )