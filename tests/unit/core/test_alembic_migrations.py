"""Alembic must take its database URL from the app settings, not alembic.ini.

A hardcoded ``sqlalchemy.url`` in the ini file silently ignores ``.env`` (it
caused password-authentication failures on the VM, where the DB password
differs from the developer machine).
"""

import contextlib
import io
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config

import core.config

SRC_DIR = Path(__file__).resolve().parents[3] / "src"
ALEMBIC_INI = SRC_DIR / "alembic.ini"


@pytest.fixture
def alembic_config() -> Config:
    return Config(str(ALEMBIC_INI))


def test_alembic_ini_has_no_hardcoded_database_url():
    active_options = [
        line.strip()
        for line in ALEMBIC_INI.read_text(encoding="utf-8").splitlines()
        if line.strip().startswith("sqlalchemy.url")
    ]

    assert active_options == []


def test_offline_migrations_render_sql_without_connecting(alembic_config):
    output = io.StringIO()

    with contextlib.redirect_stdout(output):
        command.upgrade(alembic_config, "head", sql=True)

    sql = output.getvalue()
    assert "CREATE TABLE" in sql
    # A stray print() would corrupt the SQL passed to `psql`.
    assert "REGISTERED TABLES" not in sql


def test_env_py_reads_url_from_settings(alembic_config, monkeypatch):
    class ExplodingSettings:
        def database_url(self) -> str:
            raise RuntimeError("database_url from settings was used")

    monkeypatch.setattr(core.config, "get_settings", lambda: ExplodingSettings())

    with contextlib.redirect_stdout(io.StringIO()):
        with pytest.raises(RuntimeError, match="database_url from settings was used"):
            command.upgrade(alembic_config, "head", sql=True)


def test_offline_migrations_accept_percent_encoded_password(alembic_config, monkeypatch):
    # URLs with '%' break ConfigParser interpolation if they go through
    # alembic.ini; env.py passes them straight to SQLAlchemy instead.
    monkeypatch.setenv("DB_PASSWORD", "p@ss%w/rd:1")
    core.config.get_settings.cache_clear()
    output = io.StringIO()

    try:
        with contextlib.redirect_stdout(output):
            command.upgrade(alembic_config, "head", sql=True)
    finally:
        core.config.get_settings.cache_clear()

    assert "CREATE TABLE" in output.getvalue()
