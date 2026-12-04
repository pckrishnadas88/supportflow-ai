"""Assemble retrieved document chunks into LLM-ready context."""

from app.vectorstores.base import RetrievedChunk


class ContextAssembler:
    """
    Builds a structured context from retrieved document chunks.

    Source information is preserved so the answer can later
    reference the documents used to generate it.
    """

    def assemble(
        self,
        retrieved_chunks: list[RetrievedChunk],
    ) -> str:
        """Convert retrieved chunks into a readable context string."""

        if not retrieved_chunks:
            return ""

        context_parts: list[str] = []

        for index, result in enumerate(retrieved_chunks, start=1):
            chunk = result.chunk

            source_details = [
                f"Source: {chunk.source_name}",
                f"Chunk: {chunk.chunk_index}",
            ]

            if chunk.page_number is not None:
                source_details.append(f"Page: {chunk.page_number}")

            if chunk.heading:
                source_details.append(f"Section: {chunk.heading}")

            source = " | ".join(source_details)

            context_parts.append(
                f"[Context {index}]\n"
                f"{source}\n"
                f"{chunk.text}"
            )

        return "\n\n".join(context_parts)