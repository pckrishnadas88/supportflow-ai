
from dataclasses import dataclass
from typing import Literal, Protocol, Sequence


MessageRole = Literal["system", "user", "assistant"]


@dataclass(frozen=True)
class ChatMessage:
    """A provider-independent chat message."""

    role: MessageRole
    content: str


@dataclass(frozen=True)
class ChatResponse:
    """Normalized response returned by a chat provider."""

    content: str
    model: str
    finish_reason: str | None = None


class ChatProvider(Protocol):
    """
    Provider-independent contract for chat generation.

    Provider-specific request and response formats must remain
    inside the respective adapter implementation.
    """

    async def generate(
        self,
        messages: Sequence[ChatMessage],
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> ChatResponse:
        ...
