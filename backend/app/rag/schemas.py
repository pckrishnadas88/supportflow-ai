"""Schemas for RAG question-answering responses."""

from pydantic import BaseModel, Field


class AnswerSource(BaseModel):
    """A document chunk used to generate an answer."""

    source_name: str
    chunk_index: int
    page_number: int | None = None
    heading: str | None = None


class RAGAnswer(BaseModel):
    """Answer and its supporting document references."""

    answer: str
    sources: list[AnswerSource] = Field(default_factory=list)