"""Generate grounded answers using retrieved document context."""

from app.ai.generation.base import GenerationProvider


class AnswerGenerationService:
    """
    Builds a grounded prompt and generates an answer
    using the configured language model.
    """

    def __init__(
        self,
        generation_provider: GenerationProvider,
    ) -> None:
        self.generation_provider = generation_provider

    async def generate(
        self,
        question: str,
        context: str,
    ) -> str:
        """Generate an answer using the supplied document context."""

        if not question.strip():
            raise ValueError("Question must not be empty")

        if not context.strip():
            raise ValueError("Context must not be empty")

        prompt = f"""
            You are a helpful customer support assistant.

            Answer the customer's question using only the information
            provided in the document context.

            Rules:
            - Do not invent information.
            - Do not use outside knowledge.
            - If the context does not contain the answer, clearly say
            that you do not have enough information.
            - Give a clear and concise answer.

            Document context:
            {context}

            Customer question:
            {question}

            Answer:
            """.strip()

        return await self.generation_provider.generate(prompt)