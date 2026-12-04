"""
Tests for the document upload API.

These tests mock document ingestion and indexing so they do not
require Ollama or ChromaDB.
"""

from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_services
from app.documents.schemas import (
    DocumentFormat,
    DocumentQualityReport,
)
from app.main import app


class FakeDocumentIngestionService:
    """Simulates document ingestion without processing real documents."""

    def __init__(self):
        self.validator = SimpleNamespace(
            max_file_size_bytes=1024
        )
        self.received_source_name = None
        self.received_file_content = None

    def ingest(self, file_path, source_name=None):
        self.received_source_name = source_name
        self.received_file_content = file_path.read_bytes()

        return SimpleNamespace(
            source_name=source_name,
            source_format=DocumentFormat.MARKDOWN,
            document_fingerprint="doc_test123",
            quality_report=DocumentQualityReport(
                is_usable=True,
                character_count=100,
                section_count=2,
                replacement_character_count=0,
                pages_without_text=0,
                warnings=[],
            ),
            chunks=[],
        )


class FakeDocumentIndexingService:
    """Simulates successful document indexing."""

    async def index_document(self, document):
        return SimpleNamespace(
            indexed_chunk_count=2
        )


@pytest.fixture
def services():
    """Create fake application services for API tests."""

    return SimpleNamespace(
        document_ingestion=FakeDocumentIngestionService(),
        document_indexing=FakeDocumentIndexingService(),
    )


@pytest.fixture
def client(services):
    """Create a test client with mocked application services."""

    app.dependency_overrides[get_services] = lambda: services

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_upload_markdown_document_success(
    client,
    services,
    tmp_path,
    monkeypatch,
):
    """A valid Markdown document should be ingested and indexed."""

    from app.api.routes import documents

    monkeypatch.setattr(
        documents,
        "UPLOAD_DIRECTORY",
        tmp_path,
    )

    response = client.post(
        "/api/v1/documents",
        files={
            "file": (
                "refund-policy.md",
                b"# Refund Policy\nCustomers have 14 days to request a refund.",
                "text/markdown",
            )
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["source_name"] == "refund-policy.md"
    assert data["source_format"] == "markdown"
    assert data["document_fingerprint"] == "doc_test123"
    assert data["indexed_chunk_count"] == 2
    assert data["quality_report"]["is_usable"] is True

    # Confirm the original filename reached the ingestion service.
    assert (
        services.document_ingestion.received_source_name
        == "refund-policy.md"
    )

    # Confirm the uploaded content reached the ingestion service.
    assert b"Customers have 14 days" in (
        services.document_ingestion.received_file_content
    )

    # Temporary upload files should be removed after processing.
    assert list(tmp_path.iterdir()) == []


def test_upload_unsupported_file_type(client):
    """Unsupported file types should return HTTP 400."""

    response = client.post(
        "/api/v1/documents",
        files={
            "file": (
                "notes.txt",
                b"Some text",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert "Only Markdown and PDF files are supported." in (
        response.json()["detail"]
    )


def test_upload_document_exceeding_size_limit(
    client,
    services,
    tmp_path,
    monkeypatch,
):
    """Files exceeding the configured limit should return HTTP 413."""

    from app.api.routes import documents

    monkeypatch.setattr(
        documents,
        "UPLOAD_DIRECTORY",
        tmp_path,
    )

    services.document_ingestion.validator.max_file_size_bytes = 4

    response = client.post(
        "/api/v1/documents",
        files={
            "file": (
                "large.md",
                b"12345",
                "text/markdown",
            )
        },
    )

    assert response.status_code == 413
    assert "20 MB upload limit" in response.json()["detail"]

    # The temporary file must be removed even after an error.
    assert list(tmp_path.iterdir()) == []