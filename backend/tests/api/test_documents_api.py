
"""
Tests for the document upload API.

These tests mock document ingestion, indexing, PostgreSQL persistence,
and permanent file storage so they do not require Ollama, ChromaDB,
or a real database connection.
"""

from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_services
from app.api.routes import documents
from app.documents.schemas import (
    DocumentFormat,
    DocumentQualityReport,
)
from app.main import app


TEST_DOCUMENT_FINGERPRINT = (
    "doc_"
    "7ab54d3a83eb8adf4f95f7167f335a3a"
    "558e54fbd43458a0ae1117b3e32676ec"
)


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
            document_fingerprint=TEST_DOCUMENT_FINGERPRINT,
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


class FakeDocumentStorage:
    """Simulates permanent document storage."""

    def __init__(self, storage_path):
        self.storage_path = storage_path
        self.saved_source_path = None
        self.saved_workspace_id = None
        self.saved_file_format = None

    def save(self, source_path, workspace_id, file_format):
        self.saved_source_path = source_path
        self.saved_workspace_id = workspace_id
        self.saved_file_format = file_format

        return str(self.storage_path)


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


@pytest.fixture
def mock_document_persistence(monkeypatch, tmp_path):
    """
    Mock workspace lookup and PostgreSQL persistence.

    Each test receives an independent fake document record.
    """

    workspace_id = uuid4()
    document_id = uuid4()

    created_records = []
    updated_statuses = []

    async def fake_get_demo_workspace_id():
        return workspace_id

    async def fake_create_document_record(**kwargs):
        created_records.append(kwargs)
        return SimpleNamespace(id=document_id)

    async def fake_update_document_indexing_status(
        document_id_arg,
        **kwargs,
    ):
        updated_statuses.append(
            {
                "document_id": document_id_arg,
                **kwargs,
            }
        )

    monkeypatch.setattr(
        documents,
        "_get_demo_workspace_id",
        fake_get_demo_workspace_id,
    )

    monkeypatch.setattr(
        documents,
        "create_document_record",
        fake_create_document_record,
    )

    monkeypatch.setattr(
        documents,
        "update_document_indexing_status",
        fake_update_document_indexing_status,
    )

    fake_storage_path = (
        tmp_path / "permanent" / "test-document.md"
    )
    fake_storage_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    fake_storage = FakeDocumentStorage(fake_storage_path)

    monkeypatch.setattr(
        documents,
        "LocalDocumentStorage",
        lambda: fake_storage,
    )

    return SimpleNamespace(
        workspace_id=workspace_id,
        document_id=document_id,
        created_records=created_records,
        updated_statuses=updated_statuses,
        storage=fake_storage,
    )


def test_upload_markdown_document_success(
    client,
    services,
    tmp_path,
    monkeypatch,
    mock_document_persistence,
):
    """A valid Markdown document should be ingested and indexed."""

    upload_directory = tmp_path / "temporary_uploads"

    monkeypatch.setattr(
        documents,
        "UPLOAD_DIRECTORY",
        upload_directory,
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
    assert data["document_fingerprint"] == TEST_DOCUMENT_FINGERPRINT
    assert data["indexed_chunk_count"] == 2
    assert data["quality_report"]["is_usable"] is True

    assert (
        services.document_ingestion.received_source_name
        == "refund-policy.md"
    )

    assert b"Customers have 14 days" in (
        services.document_ingestion.received_file_content
    )

    assert (
        mock_document_persistence.storage.saved_workspace_id
        == mock_document_persistence.workspace_id
    )

    assert (
        mock_document_persistence.storage.saved_file_format
        == ".md"
    )

    assert len(mock_document_persistence.created_records) == 1

    record = mock_document_persistence.created_records[0]

    assert record["original_filename"] == "refund-policy.md"
    assert record["file_size_bytes"] == 59

    # PostgreSQL must receive the exact fingerprint produced by ingestion.
    assert record["fingerprint"] == data["document_fingerprint"]
    assert record["fingerprint"].startswith("doc_")
    assert len(record["fingerprint"]) == 68

    assert len(mock_document_persistence.updated_statuses) == 1

    indexing_status = mock_document_persistence.updated_statuses[0]

    assert indexing_status["document_id"] == (
        mock_document_persistence.document_id
    )
    assert indexing_status["status"] == "indexed"
    assert indexing_status["indexed_chunk_count"] == 2

    assert (
        not upload_directory.exists()
        or list(upload_directory.iterdir()) == []
    )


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

    upload_directory = tmp_path / "temporary_uploads"

    monkeypatch.setattr(
        documents,
        "UPLOAD_DIRECTORY",
        upload_directory,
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

    assert (
        not upload_directory.exists()
        or list(upload_directory.iterdir()) == []
    )
