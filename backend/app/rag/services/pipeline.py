
"""End-to-end retrieval-augmented generation pipeline."""

from uuid import UUID

from app.rag.schemas import AnswerSource, RAGAnswer
from app.rag.services.context import ContextAssembler
from app.rag.services.generation import AnswerGenerationService
from app.rag.services.retrieval import RetrievalService


class RAGPipeline:
    """Coordinates workspace-scoped retrieval and answer generation."""

    def __init__(
        self,
        retrieval_service: RetrievalService,
        context_assembler: ContextAssembler,
        answer_generation_service: AnswerGenerationService,
    ) -> None:
        self.retrieval_service = retrieval_service
        self.context_assembler = context_assembler
        self.answer_generation_service = answer_generation_service

    async def answer(
        self,
        question: str,
        workspace_id: UUID,
        limit: int = 5,
    ) -> RAGAnswer:
        """Generate an answer using only the workspace's documents."""

        if not question.strip():
            raise ValueError("Question must not be empty")

        retrieved_chunks = await self.retrieval_service.retrieve(
            query=question,
            workspace_id=workspace_id,
            limit=limit,
        )

        context = self.context_assembler.assemble(retrieved_chunks)

        sources = [
            AnswerSource(
                source_name=result.chunk.source_name,
                chunk_index=result.chunk.chunk_index,
                page_number=result.chunk.page_number,
                heading=result.chunk.heading,
            )
            for result in retrieved_chunks
        ]

        if not context:
            return RAGAnswer(
                answer=(
                    "I couldn't find relevant information "
                    "in the available support documents."
                ),
                sources=[],
            )

        generated_answer = await self.answer_generation_service.generate(
            question=question,
            context=context,
        )

        return RAGAnswer(
            answer=generated_answer,
            sources=sources,
        )
