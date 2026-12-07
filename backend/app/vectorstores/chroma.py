
"""Persistent, workspace-isolated ChromaDB implementation."""

import asyncio
from collections.abc import Sequence
from pathlib import Path
from uuid import UUID

import chromadb

from app.documents.schemas import DocumentChunk
from app.vectorstores.base import RetrievedChunk, VectorStore


class ChromaVectorStore:
    """Store and retrieve document embeddings using ChromaDB."""

    def __init__(
        self,
        persist_directory: str | Path = "data/chroma",
        collection_name: str = "supportflow_documents",
    ) -> None:
        self.persist_directory = str(persist_directory)

        self.client = chromadb.PersistentClient(
            path=self.persist_directory
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    async def upsert_chunks(
        self,
        chunks: Sequence[DocumentChunk],
        embeddings: Sequence[list[float]],
        workspace_id: UUID,
    ) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings must have equal lengths")

        if not chunks:
            return

        await asyncio.to_thread(
            self._upsert_sync,
            chunks,
            embeddings,
            str(workspace_id),
        )

    def _upsert_sync(
        self,
        chunks: Sequence[DocumentChunk],
        embeddings: Sequence[list[float]],
        workspace_id: str,
    ) -> None:
        self.collection.upsert(
            # Chunk IDs are namespaced to prevent cross-workspace collisions.
            ids=[
                self._scoped_chunk_id(workspace_id, chunk.chunk_id)
                for chunk in chunks
            ],
            embeddings=[list(vector) for vector in embeddings],
            documents=[chunk.text for chunk in chunks],
            metadatas=[
                self._build_metadata(chunk, workspace_id)
                for chunk in chunks
            ],
        )

    async def search(
        self,
        query_embedding: Sequence[float],
        workspace_id: UUID,
        limit: int = 5,
    ) -> list[RetrievedChunk]:
        if limit < 1:
            raise ValueError("Search limit must be at least 1")

        if not query_embedding:
            raise ValueError("Query embedding must not be empty")

        return await asyncio.to_thread(
            self._search_sync,
            list(query_embedding),
            str(workspace_id),
            limit,
        )

    def _search_sync(
        self,
        query_embedding: list[float],
        workspace_id: str,
        limit: int,
    ) -> list[RetrievedChunk]:
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            where={"workspace_id": workspace_id},
            include=["documents", "metadatas", "distances"],
        )

        retrieved: list[RetrievedChunk] = []

        ids = results["ids"][0]
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        for chunk_id, text, metadata, distance in zip(
            ids,
            documents,
            metadatas,
            distances,
            strict=True,
        ):
            chunk = self._restore_chunk(
                chunk_id=chunk_id,
                text=text,
                metadata=metadata,
            )

            retrieved.append(
                RetrievedChunk(
                    chunk=chunk,
                    distance=distance,
                )
            )

        return retrieved

    async def delete_document(
        self,
        document_fingerprint: str,
        workspace_id: UUID,
    ) -> int:
        return await asyncio.to_thread(
            self._delete_sync,
            document_fingerprint,
            str(workspace_id),
        )

    def _delete_sync(
        self,
        document_fingerprint: str,
        workspace_id: str,
    ) -> int:
        existing = self.collection.get(
            where={
                "$and": [
                    {"workspace_id": workspace_id},
                    {"document_fingerprint": document_fingerprint},
                ]
            },
            include=[],
        )

        ids = existing["ids"]

        if ids:
            self.collection.delete(ids=ids)

        return len(ids)

    @staticmethod
    def _scoped_chunk_id(workspace_id: str, chunk_id: str) -> str:
        return f"{workspace_id}:{chunk_id}"

    @staticmethod
    def _build_metadata(
        chunk: DocumentChunk,
        workspace_id: str,
    ) -> dict:
        metadata = {
            "workspace_id": workspace_id,
            "document_fingerprint": chunk.document_fingerprint,
            "chunk_index": chunk.chunk_index,
            "source_name": chunk.source_name,
            "source_format": str(chunk.source_format),
        }

        if chunk.page_number is not None:
            metadata["page_number"] = chunk.page_number

        if chunk.heading is not None:
            metadata["heading"] = chunk.heading

        for key, value in chunk.metadata.items():
            if isinstance(value, (str, int, float, bool)):
                metadata[key] = value

        return metadata

    @staticmethod
    def _restore_chunk(
        chunk_id: str,
        text: str,
        metadata: dict,
    ) -> DocumentChunk:
        return DocumentChunk(
            # Return the original deterministic chunk ID, not the
            # workspace-prefixed Chroma storage ID.
            chunk_id=chunk_id.split(":", 1)[1],
            document_fingerprint=metadata["document_fingerprint"],
            text=text,
            chunk_index=metadata["chunk_index"],
            source_name=metadata["source_name"],
            source_format=metadata["source_format"],
            page_number=metadata.get("page_number"),
            heading=metadata.get("heading"),
            metadata={
                key: value
                for key, value in metadata.items()
                if key not in {
                    "workspace_id",
                    "document_fingerprint",
                    "chunk_index",
                    "source_name",
                    "source_format",
                    "page_number",
                    "heading",
                }
            },
        )
