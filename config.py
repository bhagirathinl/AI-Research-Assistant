"""Configuration management for the Research Agent."""
import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""

    # API Keys
    OPENAI_API_KEY: str
    TAVILY_API_KEY: str

    # OpenAI Settings
    OPENAI_MODEL: str = "gpt-4o-mini"

    # Search Settings
    MAX_SEARCH_RESULTS: int = 3
    MAX_ITERATIONS: int = 2

    # API Settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_RELOAD: bool = False

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()
