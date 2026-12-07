
"""
Application configuration.

Centralizes environment-specific settings.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "SupportFlow AI"
    environment: str = "development"
    debug: bool = True

    # PostgreSQL configuration
    database_url: str = (
        "postgresql+asyncpg://supportflow:"
        "supportflow_dev_password@localhost:5433/supportflow"
    )

    # JWT authentication configuration
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Ollama configuration
    ollama_base_url: str = "http://localhost:11434"
    ollama_embedding_model: str = "nomic-embed-text:latest"
    ollama_chat_model: str = "qwen3:4b-instruct"
    ollama_timeout_seconds: float = 120.0

    # Vector database configuration
    chroma_persist_directory: str = "data/chroma"
    chroma_collection_name: str = "supportflow_documents"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
