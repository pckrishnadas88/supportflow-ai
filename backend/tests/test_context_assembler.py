"""Tests for assembling retrieved chunks into LLM context."""

from app.documents.schemas import DocumentChunk
from app.rag.services.context import ContextAssembler
from app.vectorstores.base import RetrievedChunk


def make_retrieved_chunk(
    text: str,
    chunk_index: int,
    source_name: str = "refund-policy.md",
    page_number: int | None = None,
    heading: str | None = None,
) -> RetrievedChunk:
    """Create a retrieved chunk for testing."""

    chunk = DocumentChunk(
        chunk_id=f"chunk-{chunk_index}",
        document_fingerprint="test-fingerprint",
        text=text,
        chunk_index=chunk_index,
        source_name=source_name,
        source_format="markdown",
        page_number=page_number,
        heading=heading,
        metadata={},
    )

    return RetrievedChunk(chunk=chunk, distance=0.1)


def test_assemble_returns_empty_string_for_no_chunks():
    assembler = ContextAssembler()

    result = assembler.assemble([])

    assert result == ""


def test_assemble_includes_chunk_text_and_source():
    assembler = ContextAssembler()

    chunks = [
        make_retrieved_chunk(
            text="Customers can request a refund within 7 days.",
            chunk_index=0,
        )
    ]

    result = assembler.assemble(chunks)

    assert "Customers can request a refund within 7 days." in result
    assert "refund-policy.md" in result
    assert "Chunk: 0" in result


def test_assemble_includes_page_and_heading_when_available():
    assembler = ContextAssembler()

    chunks = [
        make_retrieved_chunk(
            text="Refunds are processed within five business days.",
            chunk_index=2,
            page_number=4,
            heading="Refund Processing",
        )
    ]

    result = assembler.assemble(chunks)

    assert "Page: 4" in result
    assert "Section: Refund Processing" in result


def test_assemble_preserves_retrieval_order():
    assembler = ContextAssembler()

    chunks = [
        make_retrieved_chunk("First relevant passage.", 0),
        make_retrieved_chunk("Second relevant passage.", 1),
    ]

    result = assembler.assemble(chunks)

    assert result.index("First relevant passage.") < result.index(
        "Second relevant passage."
    )