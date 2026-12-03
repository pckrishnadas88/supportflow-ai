
"""
Application configuration.

Centralizes environment-specific settings so that application
code does not need to hardcode configuration values.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "SupportFlow AI"
    environment: str = "development"
    debug: bool = True

    # Local AI configuration
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:3b"

    # Load environment variables from .env when available.
    # Environment variables take precedence over .env values.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


# Shared application settings instance.
settings = Settings()
