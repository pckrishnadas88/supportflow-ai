"""
Customer chat API.

Accepts customer questions and returns grounded answers
with references to the retrieved support documents.
"""

from fastapi import APIRouter, Depends

from app.api.dependencies import ApplicationServices, get_services
from app.api.schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post(
    "",
    response_model=ChatResponse,
)
async def chat(
    request: ChatRequest,
    services: ApplicationServices = Depends(get_services),
) -> ChatResponse:
    """Answer a customer question using the RAG pipeline."""

    result = await services.rag_pipeline.answer(
        question=request.question,
    )

    # Convert the RAGAnswer model into a dictionary
    # before validating it as ChatResponse.
    return ChatResponse.model_validate(
        result.model_dump()
    )