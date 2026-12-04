"""Tests for the answer generation service."""

import pytest

from app.rag.services.generation import AnswerGenerationService


class FakeGenerationProvider:
    """Fake LLM provider for unit testing."""

    def __init__(self) -> None:
        self.received_prompt: str | None = None

    async def generate(self, prompt: str) -> str:
        self.received_prompt = prompt
        return "Refunds are processed within 5 business days."


@pytest.mark.asyncio
async def test_generate_returns_provider_answer():
    provider = FakeGenerationProvider()
    service = AnswerGenerationService(provider)

    result = await service.generate(
        question="How long does a refund take?",
        context="Approved refunds are processed within 5 business days.",
    )

    assert result == "Refunds are processed within 5 business days."


@pytest.mark.asyncio
async def test_generate_includes_question_and_context_in_prompt():
    provider = FakeGenerationProvider()
    service = AnswerGenerationService(provider)

    await service.generate(
        question="How long does a refund take?",
        context="Refunds take 5 business days.",
    )

    assert "How long does a refund take?" in provider.received_prompt
    assert "Refunds take 5 business days." in provider.received_prompt


@pytest.mark.asyncio
async def test_generate_rejects_empty_question():
    provider = FakeGenerationProvider()
    service = AnswerGenerationService(provider)

    with pytest.raises(ValueError, match="Question must not be empty"):
        await service.generate(
            question=" ",
            context="Some document context.",
        )


@pytest.mark.asyncio
async def test_generate_rejects_empty_context():
    provider = FakeGenerationProvider()
    service = AnswerGenerationService(provider)

    with pytest.raises(ValueError, match="Context must not be empty"):
        await service.generate(
            question="What is the refund policy?",
            context=" ",
        )