"""Tests for the Ollama chat generation provider."""

import json

import httpx
import pytest

from app.ai.generation.ollama import OllamaChatProvider


@pytest.mark.asyncio
async def test_generate_returns_model_answer():
    def handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)

        assert request.url.path == "/api/chat"
        assert payload["model"] == "qwen3:4b-instruct"
        assert payload["stream"] is False

        return httpx.Response(
            200,
            json={
                "message": {
                    "role": "assistant",
                    "content": "Refunds take 5 business days.",
                },
                "done": True,
            },
        )

    provider = OllamaChatProvider(
        transport=httpx.MockTransport(handler)
    )

    result = await provider.generate("How long does a refund take?")

    assert result == "Refunds take 5 business days."


@pytest.mark.asyncio
async def test_generate_rejects_empty_prompt():
    provider = OllamaChatProvider()

    with pytest.raises(ValueError, match="Prompt must not be empty"):
        await provider.generate("   ")


@pytest.mark.asyncio
async def test_generate_rejects_empty_model_answer():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "message": {
                    "role": "assistant",
                    "content": "   ",
                },
                "done": True,
            },
        )

    provider = OllamaChatProvider(
        transport=httpx.MockTransport(handler)
    )

    with pytest.raises(ValueError, match="empty answer"):
        await provider.generate("Hello")


@pytest.mark.asyncio
async def test_generate_handles_http_errors():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500)

    provider = OllamaChatProvider(
        transport=httpx.MockTransport(handler)
    )

    with pytest.raises(httpx.HTTPStatusError):
        await provider.generate("Hello")