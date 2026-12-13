from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

from pydantic_settings import BaseSettings, SettingsConfigDict

# config.py lives in <repo>/src/core, so the project root is three levels up.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# The SQLAlchemy dialect/driver is a developer concern, not something an
# operator should have to know, so it stays in code and is never read from env.
DB_DRIVER = "postgresql+psycopg"


class Settings(BaseSettings):
    """Application settings loaded from environment variables / ``.env``.

    Variable names are case-insensitive, e.g. ``SECRET_KEY`` -> ``secret_key``.
    Every value is required: there are no in-code defaults.
    """

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    secret_key: str
    jwt_algorithm: str
    access_token_expire_minutes: int

    db_user: str
    db_password: str
    db_host: str
    db_port: int
    db_name: str

    def database_url(self) -> str:
        """SQLAlchemy URL assembled from the DB_* variables.

        User and password are percent-encoded because ``@``, ``:``, ``/`` and
        similar characters delimit a URL's authority and would otherwise be
        misparsed. ``safe=""`` keeps ``/`` encoded too; ``quote_plus`` is wrong
        here since SQLAlchemy decodes credentials with ``unquote``.
        """
        user = quote(self.db_user, safe="")
        password = quote(self.db_password, safe="")
        return f"{DB_DRIVER}://{user}:{password}@{self.db_host}:{self.db_port}/{self.db_name}"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
