
"""Authenticated customer chat API."""

from fastapi import APIRouter, Depends

from app.api.dependencies import ApplicationServices, get_services
from app.api.schemas import ChatRequest, ChatResponse
from app.auth.dependencies import (
    WorkspaceContext,
    get_current_workspace,
)

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post(
    "",
    response_model=ChatResponse,
)
async def chat(
    request: ChatRequest,
    workspace_context: WorkspaceContext = Depends(get_current_workspace),
    services: ApplicationServices = Depends(get_services),
) -> ChatResponse:
    """Answer a question using the authenticated workspace's documents."""

    result = await services.rag_pipeline.answer(
        question=request.question,
        workspace_id=workspace_context.workspace.id,
    )

    return ChatResponse.model_validate(result.model_dump())
