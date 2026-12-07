
"""
Tests for the customer chat API.

The RAG pipeline and authenticated workspace are mocked so
these tests do not invoke Ollama, embeddings or ChromaDB.
"""

from types import SimpleNamespace
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_services
from app.auth.dependencies import get_current_workspace
from app.main import app
from app.rag.schemas import AnswerSource, RAGAnswer


WORKSPACE_ID = UUID("11111111-1111-1111-1111-111111111111")


class FakeRAGPipeline:
    """Returns predefined answers without calling an LLM."""

    def __init__(self):
        self.received_workspace_id = None

    async def answer(
        self,
        question: str,
        workspace_id: UUID,
        limit: int = 5,
    ):
        self.received_workspace_id = workspace_id

        if "international flight tickets" in question.lower():
            return RAGAnswer(
                answer=(
                    "I do not have enough information "
                    "to answer the question."
                ),
                sources=[
                    AnswerSource(
                        source_name="refund-policy.md",
                        chunk_index=0,
                        page_number=None,
                        heading="Refund Policy",
                    )
                ],
            )

        return RAGAnswer(
            answer="Customers have 14 days to request a refund.",
            sources=[
                AnswerSource(
                    source_name="refund-policy.md",
                    chunk_index=0,
                    page_number=None,
                    heading="Refund Policy",
                )
            ],
        )


@pytest.fixture
def client():
    """Create a test client with fake services and workspace context."""

    fake_pipeline = FakeRAGPipeline()

    fake_services = SimpleNamespace(
        rag_pipeline=fake_pipeline
    )

    fake_workspace_context = SimpleNamespace(
        workspace=SimpleNamespace(id=WORKSPACE_ID),
        membership=SimpleNamespace(role="owner"),
    )

    app.dependency_overrides[get_services] = (
        lambda: fake_services
    )
    app.dependency_overrides[get_current_workspace] = (
        lambda: fake_workspace_context
    )

    with TestClient(app) as test_client:
        yield test_client, fake_pipeline

    app.dependency_overrides.clear()


def test_chat_returns_grounded_answer(client):
    """A supported question should return an answer and its sources."""

    test_client, pipeline = client

    response = test_client.post(
        "/api/v1/chat",
        json={
            "question": (
                "How many days do customers have "
                "to request a refund?"
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answer"] == (
        "Customers have 14 days to request a refund."
    )

    assert len(data["sources"]) == 1
    assert data["sources"][0]["source_name"] == (
        "refund-policy.md"
    )
    assert data["sources"][0]["heading"] == "Refund Policy"

    assert pipeline.received_workspace_id == WORKSPACE_ID


def test_chat_returns_fallback_for_unknown_information(client):
    """An unsupported question should return the fallback response."""

    test_client, pipeline = client

    response = test_client.post(
        "/api/v1/chat",
        json={
            "question": (
                "Does the company provide international flight tickets?"
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answer"] == (
        "I do not have enough information to answer the question."
    )

    assert pipeline.received_workspace_id == WORKSPACE_ID


def test_chat_rejects_empty_question(client):
    """An empty question should be rejected by request validation."""

    test_client, _ = client

    response = test_client.post(
        "/api/v1/chat",
        json={
            "question": ""
        },
    )

    assert response.status_code == 422
