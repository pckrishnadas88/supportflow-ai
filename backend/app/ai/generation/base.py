"""Provider-independent interface for text generation."""

from typing import Protocol


class GenerationProvider(Protocol):
    """Contract for an LLM that generates text from a prompt."""

    async def generate(self, prompt: str) -> str:
        """Generate a text response from the supplied prompt."""
        ...