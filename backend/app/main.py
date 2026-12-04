"""
FastAPI application entry point.

Initializes the application and registers API routes.
"""

from fastapi import FastAPI

from app.api.routes.chat import router as chat_router
from app.api.routes.documents import router as documents_router
from app.config import settings

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
)

# Register API routes.
app.include_router(documents_router, prefix="/api/v1")
app.include_router(chat_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
async def health_check():
    """Check whether the API process is running."""

    return {
        "status": "healthy",
        "application": settings.app_name,
        "environment": settings.environment,
    }