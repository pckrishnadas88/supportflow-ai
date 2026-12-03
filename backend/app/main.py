"""
FastAPI application entry point.

Initializes the application and exposes basic operational endpoints.
"""
from fastapi import FastAPI
from app.config import settings

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug
)

@app.get("/health", tags=["Health"])
async def health_check():
    """
    Basic application health check.

    This endpoint confirms that the API process is running.
    It does not yet verify database or AI service availability.
    """
    return {
        "status": "healthy",
        "application": settings.app_name,
        "environment": settings.environment,
    }