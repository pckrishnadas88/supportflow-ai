
"""Tests for the end-to-end RAG pipeline."""

from uuid import UUID

import pytest

from app.rag.schemas import AnswerSource, RAGAnswer
from app.rag.services.pipeline import RAGPipeline
from app.vectorstores.base import RetrievedChunk


WORKSPACE_ID = UUID("11111111-1111-1111-1111-111111111111")


class FakeRetrievalService:
    """Returns predefined retrieved chunks without calling Ollama."""

    def __init__(self, results):
        self.results = results
        self.received_query = None
        self.received_workspace_id = None
        self.received_limit = None

    async def retrieve(
        self,
        query: str,
        workspace_id: UUID,
        limit: int = 5,
    ):
        self.received_query = query
        self.received_workspace_id = workspace_id
        self.received_limit = limit
        return self.results


class FakeContextAssembler:
    """Returns predefined context without processing real chunks."""

    def __init__(self, context: str):
        self.context = context
        self.received_chunks = None

    def assemble(self, chunks):
        self.received_chunks = chunks
        return self.context


class FakeAnswerGenerationService:
    """Returns a predefined answer without calling an LLM."""

    def __init__(self, answer: str):
        self.answer = answer
        self.received_question = None
        self.received_context = None
        self.called = False

    async def generate(self, question: str, context: str):
        self.called = True
        self.received_question = question
        self.received_context = context
        return self.answer


def create_retrieved_chunk(
    source_name: str = "refund-policy.md",
    chunk_index: int = 0,
    page_number: int | None = None,
    heading: str | None = "Refund Eligibility",
) -> RetrievedChunk:
    """Create a realistic retrieved chunk for pipeline tests."""

    from app.documents.schemas import DocumentChunk, DocumentFormat

    chunk = DocumentChunk(
        chunk_id=f"chunk-{chunk_index}",
        document_fingerprint="test-document",
        text="Customers can request a refund within 7 days.",
        chunk_index=chunk_index,
        source_name=source_name,
        source_format=DocumentFormat.MARKDOWN,
        page_number=page_number,
        heading=heading,
    )

    return RetrievedChunk(chunk=chunk, distance=0.1)


@pytest.mark.asyncio
async def test_pipeline_retrieves_context_and_generates_answer():
    chunks = [
        create_retrieved_chunk(
            source_name="refund-policy.md",
            chunk_index=0,
            heading="Refund Eligibility",
        ),
        create_retrieved_chunk(
            source_name="booking-policy.md",
            chunk_index=1,
            heading="Booking Rules",
        ),
    ]

    retrieval = FakeRetrievalService(results=chunks)

    context_assembler = FakeContextAssembler(
        context="Customers can request refunds within 7 days."
    )

    generation = FakeAnswerGenerationService(
        answer="You can request a refund within 7 days."
    )

    pipeline = RAGPipeline(
        retrieval_service=retrieval,
        context_assembler=context_assembler,
        answer_generation_service=generation,
    )

    answer = await pipeline.answer(
        question="What is the refund period?",
        workspace_id=WORKSPACE_ID,
        limit=3,
    )

    assert isinstance(answer, RAGAnswer)
    assert answer.answer == "You can request a refund within 7 days."

    assert retrieval.received_query == "What is the refund period?"
    assert retrieval.received_workspace_id == WORKSPACE_ID
    assert retrieval.received_limit == 3

    assert context_assembler.received_chunks == chunks

    assert generation.called is True
    assert generation.received_question == "What is the refund period?"
    assert generation.received_context == (
        "Customers can request refunds within 7 days."
    )

    assert answer.sources == [
        AnswerSource(
            source_name="refund-policy.md",
            chunk_index=0,
            page_number=None,
            heading="Refund Eligibility",
        ),
        AnswerSource(
            source_name="booking-policy.md",
            chunk_index=1,
            page_number=None,
            heading="Booking Rules",
        ),
    ]


@pytest.mark.asyncio
async def test_pipeline_returns_fallback_when_no_context_is_available():
    retrieval = FakeRetrievalService(results=[])
    context_assembler = FakeContextAssembler(context="")
    generation = FakeAnswerGenerationService(answer="Unexpected answer")

    pipeline = RAGPipeline(
        retrieval_service=retrieval,
        context_assembler=context_assembler,
        answer_generation_service=generation,
    )

    answer = await pipeline.answer(
        "What is the refund period?",
        workspace_id=WORKSPACE_ID,
    )

    assert isinstance(answer, RAGAnswer)

    assert answer.answer == (
        "I couldn't find relevant information "
        "in the available support documents."
    )

    assert answer.sources == []
    assert generation.called is False
    assert retrieval.received_workspace_id == WORKSPACE_ID


@pytest.mark.asyncio
async def test_pipeline_rejects_empty_question():
    retrieval = FakeRetrievalService(results=[])
    context_assembler = FakeContextAssembler(context="")
    generation = FakeAnswerGenerationService(answer="Unexpected answer")

    pipeline = RAGPipeline(
        retrieval_service=retrieval,
        context_assembler=context_assembler,
        answer_generation_service=generation,
    )

    with pytest.raises(ValueError, match="Question must not be empty"):
        await pipeline.answer(
            "   ",
            workspace_id=WORKSPACE_ID,
        )

    assert retrieval.received_query is None
    assert generation.called is False


@pytest.mark.asyncio
async def test_pipeline_preserves_pdf_source_metadata():
    chunks = [
        create_retrieved_chunk(
            source_name="refund-policy.pdf",
            chunk_index=4,
            page_number=3,
            heading="Refund Conditions",
        )
    ]

    retrieval = FakeRetrievalService(results=chunks)
    context_assembler = FakeContextAssembler(
        context="Refund conditions are described here."
    )
    generation = FakeAnswerGenerationService(
        answer="See the refund conditions."
    )

    pipeline = RAGPipeline(
        retrieval_service=retrieval,
        context_assembler=context_assembler,
        answer_generation_service=generation,
    )

    answer = await pipeline.answer(
        "What are the refund conditions?",
        workspace_id=WORKSPACE_ID,
    )

    assert answer.sources == [
        AnswerSource(
            source_name="refund-policy.pdf",
            chunk_index=4,
            page_number=3,
            heading="Refund Conditions",
        )
    ]
