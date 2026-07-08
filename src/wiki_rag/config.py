"""Application configuration for Enterprise Wiki RAG.

Settings are sourced from environment variables (optionally via a local
``.env`` file) using pydantic-settings. Access the singleton via
:func:`get_settings`.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the service.

    All fields have sane defaults for local development; production
    deployments should override secrets and endpoints via the environment.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    confluence_base_url: str = "https://example.atlassian.net/wiki"
    confluence_token: str = ""
    confluence_space: str = "ENG"

    openai_api_key: str = ""
    embedding_model: str = "text-embedding-3-small"

    vector_store_path: str = "./data/index.json"

    chunk_size: int = 800
    chunk_overlap: int = 100
    top_k: int = 5

    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return the cached application settings singleton."""
    return Settings()
