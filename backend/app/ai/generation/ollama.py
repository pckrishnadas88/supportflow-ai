"""Local text generation using Ollama."""

from typing import Any

import httpx


class OllamaChatProvider:
    """
    Generates text using a locally hosted Ollama chat model.

    This class handles HTTP communication with Ollama.
    Prompt construction and RAG logic belong to separate services.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen3:4b-instruct",
        timeout: float = 120.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.transport = transport

    async def generate(self, prompt: str) -> str:
        """
        Send a prompt to Ollama and return its generated answer.
        """

        if not prompt.strip():
            raise ValueError("Prompt must not be empty")

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "stream": False,
        }

        async with httpx.AsyncClient(
            timeout=self.timeout,
            transport=self.transport,
        ) as client:
            response = await client.post(
                f"{self.base_url}/api/chat",
                json=payload,
            )

            response.raise_for_status()
            data = response.json()

        try:
            answer = data["message"]["content"]
        except (KeyError, TypeError) as exc:
            raise ValueError(
                "Ollama returned an invalid chat response"
            ) from exc

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Ollama returned an empty answer")

        return answer.strip()