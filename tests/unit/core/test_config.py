from urllib.parse import quote

import pytest
from pydantic import ValidationError
from sqlalchemy.engine import make_url

from core.config import DB_DRIVER, Settings, get_settings

VALID_ENV = {
    "SECRET_KEY": "test-secret",
    "JWT_ALGORITHM": "HS256",
    "ACCESS_TOKEN_EXPIRE_MINUTES": "60",
    "DB_USER": "user",
    "DB_PASSWORD": "password",
    "DB_HOST": "127.0.0.1",
    "DB_PORT": "5432",
    "DB_NAME": "test",
}

REQUIRED_KEYS = tuple(VALID_ENV)


def make_settings(monkeypatch, **env_overrides) -> Settings:
    """Build Settings from an isolated environment (never the local .env)."""
    for key in VALID_ENV:
        monkeypatch.delenv(key, raising=False)
    for key, value in {**VALID_ENV, **env_overrides}.items():
        monkeypatch.setenv(key, value)
    return Settings(_env_file=None)


def test_values_are_loaded_from_env(monkeypatch):
    settings = make_settings(
        monkeypatch,
        SECRET_KEY="from-env",
        ACCESS_TOKEN_EXPIRE_MINUTES="15",
        DB_USER="app",
        DB_PASSWORD="s3cret",
        DB_HOST="db.internal",
        DB_PORT="6543",
        DB_NAME="guitars",
    )

    assert settings.secret_key == "from-env"
    assert settings.jwt_algorithm == "HS256"
    assert settings.access_token_expire_minutes == 15
    assert settings.db_user == "app"
    assert settings.db_password == "s3cret"
    assert settings.db_host == "db.internal"
    assert settings.db_port == 6543
    assert settings.db_name == "guitars"


@pytest.mark.parametrize("missing", REQUIRED_KEYS)
def test_missing_required_value_is_rejected(monkeypatch, missing):
    for key in VALID_ENV:
        monkeypatch.setenv(key, VALID_ENV[key])
    monkeypatch.delenv(missing)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_empty_environment_is_rejected(monkeypatch):
    for key in VALID_ENV:
        monkeypatch.delenv(key, raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


@pytest.mark.parametrize("value", ["not-a-port", "1.5", ""])
def test_port_must_be_an_integer(monkeypatch, value):
    with pytest.raises(ValidationError):
        make_settings(monkeypatch, DB_PORT=value)


def test_database_url_is_built_from_parts(monkeypatch):
    settings = make_settings(
        monkeypatch,
        DB_USER="app",
        DB_PASSWORD="s3cret",
        DB_HOST="db.internal",
        DB_PORT="6543",
        DB_NAME="guitars",
    )

    assert settings.database_url() == f"{DB_DRIVER}://app:s3cret@db.internal:6543/guitars"


def test_driver_comes_from_code_not_env(monkeypatch):
    settings = make_settings(monkeypatch, DATABASE_URL="sqlite:///ignored.db")

    assert settings.database_url().startswith(f"{DB_DRIVER}://")
    assert "sqlite" not in settings.database_url()


@pytest.mark.parametrize(
    ("user", "password"),
    [
        ("user@example.com", "p@ss"),
        ("user", "p@ss:w/rd"),
        ("user", "a b"),
        ("user", "100%/x"),
    ],
)
def test_special_characters_in_credentials_are_encoded(monkeypatch, user, password):
    settings = make_settings(monkeypatch, DB_USER=user, DB_PASSWORD=password)

    # The raw delimiters must be percent-encoded in the URL string...
    assert f":{quote(password, safe='')}@" in settings.database_url()
    if "@" in user:
        assert f"//{quote(user, safe='')}:" in settings.database_url()

    # ...and round-trip back to the original credentials when parsed.
    parsed = make_url(settings.database_url())
    assert parsed.drivername == DB_DRIVER
    assert parsed.username == user
    assert parsed.password == password
    assert parsed.host == "127.0.0.1"
    assert parsed.port == 5432
    assert parsed.database == "test"


def test_db_config_engine_uses_settings_database_url():
    from core.config import settings
    from repositories.db_config import engine

    assert engine.url.render_as_string(hide_password=False) == settings.database_url()


def test_get_settings_is_cached(monkeypatch):
    for key, value in VALID_ENV.items():
        monkeypatch.setenv(key, value)
    get_settings.cache_clear()
    try:
        assert get_settings() is get_settings()
    finally:
        get_settings.cache_clear()
