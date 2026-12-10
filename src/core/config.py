from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# config.py lives in <repo>/src/core, so the project root is three levels up.
PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables / ``.env``.

    Variable names are case-insensitive, e.g. ``SECRET_KEY`` -> ``secret_key``.
    """

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Override this in every real deployment (see .env.example).
    secret_key: str = "dev-insecure-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    database_url: str = "postgresql+psycopg://user:password@127.0.0.1:5432/test"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
