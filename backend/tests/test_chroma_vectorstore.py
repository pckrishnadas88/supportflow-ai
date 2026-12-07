"""Tests for persistent ChromaDB vector storage."""

from uuid import UUID

import pytest

from app.documents.schemas import DocumentChunk, DocumentFormat
from app.vectorstores.chroma import ChromaVectorStore


WORKSPACE_A = UUID("11111111-1111-4111-8111-111111111111")
WORKSPACE_B = UUID("22222222-2222-4222-8222-222222222222")


def make_chunk(
    chunk_id: str,
    fingerprint: str,
    text: str,
) -> DocumentChunk:
    """Create a document chunk for vector-store tests."""

    return DocumentChunk(
        chunk_id=chunk_id,
        document_fingerprint=fingerprint,
        text=text,
        chunk_index=0,
        source_name="cancellation-policy.md",
        source_format=DocumentFormat.MARKDOWN,
        page_number=None,
        heading="Cancellation policy",
        metadata={},
    )


@pytest.mark.asyncio
async def test_upsert_and_search(tmp_path):
    store = ChromaVectorStore(
        persist_directory=tmp_path / "chroma"
    )

    chunks = [
        make_chunk(
            "chunk-1",
            "document-1",
            "Customers can cancel reservations 24 hours before arrival.",
        ),
        make_chunk(
            "chunk-2",
            "document-1",
            "Breakfast is served from 8 AM to 10 AM.",
        ),
    ]

    embeddings = [
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
    ]

    await store.upsert_chunks(
        chunks,
        embeddings,
        workspace_id=WORKSPACE_A,
    )

    results = await store.search(
        query_embedding=[1.0, 0.0, 0.0],
        workspace_id=WORKSPACE_A,
        limit=2,
    )

    assert len(results) == 2
    assert results[0].chunk.chunk_id == "chunk-1"
    assert results[0].chunk.text == chunks[0].text
    assert results[0].distance == pytest.approx(0.0)


@pytest.mark.asyncio
async def test_data_survives_store_recreation(tmp_path):
    database_path = tmp_path / "chroma"

    first_store = ChromaVectorStore(
        persist_directory=database_path
    )

    chunk = make_chunk(
        "persistent-chunk",
        "persistent-document",
        "Refunds are processed within seven business days.",
    )

    await first_store.upsert_chunks(
        [chunk],
        [[1.0, 0.0, 0.0]],
        workspace_id=WORKSPACE_A,
    )

    second_store = ChromaVectorStore(
        persist_directory=database_path
    )

    results = await second_store.search(
        query_embedding=[1.0, 0.0, 0.0],
        workspace_id=WORKSPACE_A,
    )

    assert len(results) == 1
    assert results[0].chunk.chunk_id == "persistent-chunk"


@pytest.mark.asyncio
async def test_delete_document(tmp_path):
    store = ChromaVectorStore(
        persist_directory=tmp_path / "chroma"
    )

    chunks = [
        make_chunk("chunk-1", "document-1", "Cancellation policy."),
        make_chunk("chunk-2", "document-1", "Refund policy."),
        make_chunk("chunk-3", "document-2", "Restaurant opening hours."),
    ]

    embeddings = [
        [1.0, 0.0, 0.0],
        [0.9, 0.1, 0.0],
        [0.0, 1.0, 0.0],
    ]

    await store.upsert_chunks(
        chunks,
        embeddings,
        workspace_id=WORKSPACE_A,
    )

    deleted_count = await store.delete_document(
        "document-1",
        workspace_id=WORKSPACE_A,
    )

    results = await store.search(
        query_embedding=[1.0, 0.0, 0.0],
        workspace_id=WORKSPACE_A,
        limit=5,
    )

    assert deleted_count == 2
    assert len(results) == 1
    assert results[0].chunk.chunk_id == "chunk-3"


@pytest.mark.asyncio
async def test_search_and_delete_are_isolated_by_workspace(tmp_path):
    store = ChromaVectorStore(
        persist_directory=tmp_path / "chroma"
    )

    # Both workspaces intentionally use the same chunk ID and fingerprint.
    # Their vector records must remain independent.
    chunk_a = make_chunk(
        "shared-chunk",
        "shared-document",
        "Workspace A refund policy.",
    )
    chunk_b = make_chunk(
        "shared-chunk",
        "shared-document",
        "Workspace B cancellation policy.",
    )

    await store.upsert_chunks(
        [chunk_a],
        [[1.0, 0.0, 0.0]],
        workspace_id=WORKSPACE_A,
    )
    await store.upsert_chunks(
        [chunk_b],
        [[1.0, 0.0, 0.0]],
        workspace_id=WORKSPACE_B,
    )

    results_a = await store.search(
        query_embedding=[1.0, 0.0, 0.0],
        workspace_id=WORKSPACE_A,
    )
    results_b = await store.search(
        query_embedding=[1.0, 0.0, 0.0],
        workspace_id=WORKSPACE_B,
    )

    assert len(results_a) == 1
    assert len(results_b) == 1
    assert results_a[0].chunk.text == "Workspace A refund policy."
    assert results_b[0].chunk.text == "Workspace B cancellation policy."

    deleted_count = await store.delete_document(
        "shared-document",
        workspace_id=WORKSPACE_A,
    )

    assert deleted_count == 1

    results_a_after_delete = await store.search(
        query_embedding=[1.0, 0.0, 0.0],
        workspace_id=WORKSPACE_A,
    )
    results_b_after_delete = await store.search(
        query_embedding=[1.0, 0.0, 0.0],
        workspace_id=WORKSPACE_B,
    )

    assert results_a_after_delete == []
    assert len(results_b_after_delete) == 1
    assert results_b_after_delete[0].chunk.text == (
        "Workspace B cancellation policy."
    )