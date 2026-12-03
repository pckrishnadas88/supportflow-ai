"""
Tests for the application health endpoint.

These tests use FastAPI's TestClient, so no running
Uvicorn server is required.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app=app)

def test_health_check_returns_healthy_status():
    """Verify that the health endpoint returns the expected response."""

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy",
        "application": "SupportFlow AI",
        "environment": "development",
    }