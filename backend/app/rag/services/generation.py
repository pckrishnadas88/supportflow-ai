
"""Generate grounded answers using retrieved document context."""

from app.ai.generation.base import GenerationProvider


class AnswerGenerationService:
    """
    Builds a grounded, conversational prompt and generates an answer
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
        """Generate a conversational answer using the supplied context."""

        if not question.strip():
            raise ValueError("Question must not be empty")

        if not context.strip():
            raise ValueError("Context must not be empty")

        prompt = f"""
            You are a helpful, knowledgeable AI assistant.

            Answer the question using only the information provided
            in the document context.

            Conversation guidelines:
            - Speak directly to the person asking the question.
            - Use natural, friendly, conversational language.
            - Address the person as "you" or "your" when appropriate.
            - Answer the question directly instead of describing what
            the person is asking.
            - Do not refer to the person as "the customer" or "the user".
            - Do not use phrases such as "the user's question is about"
            or "the customer wants to know".
            - Do not mention retrieved documents, document chunks,
            internal processing, or the RAG system.
            - Keep the answer clear, relevant, and concise.

            Accuracy guidelines:
            - Do not invent information.
            - Do not use outside knowledge.
            - If the context does not contain the answer, clearly say
            that you do not have enough information to answer.
            - Do not make assumptions or present uncertain information
            as fact.

            Document context:
            {context}

            Question:
            {question}

            Answer:
            """.strip()

        return await self.generation_provider.generate(prompt)
