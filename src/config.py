"""Environment-backed application configuration."""

from functools import lru_cache
from typing import Literal

from pydantic import PositiveFloat, PositiveInt, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or ``.env``."""

    database_url: str
    api_host: str = "0.0.0.0"
    api_port: PositiveInt = 8000
    enterprise_rag_base_url: str | None = None
    enterprise_rag_bearer_token: SecretStr | None = None
    enterprise_rag_dev_user: str | None = None
    enterprise_rag_strategy: Literal[
        "dense_only",
        "lexical_only",
        "hybrid_rrf",
        "hybrid_rerank",
    ] = "hybrid_rrf"
    enterprise_rag_timeout_seconds: PositiveFloat = 60.0
    enterprise_rag_provider: str = "anthropic"
    openai_api_key: SecretStr | None = None
    openai_judge_model: str | None = None
    openai_base_url: str = "https://api.openai.com/v1"
    openai_timeout_seconds: PositiveFloat = 60.0

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return a cached settings instance."""

    return Settings()
