"""HTTP-level auth tests.

These use a throwaway SQLite file instead of Postgres, so they need no external
services and can run in every environment.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlmodel import Session, SQLModel

from api.deps import get_auth_session
from main import app
from models import artist, song, tuning, user, user_songs, user_tuning_stat  # noqa: F401
from repositories.db_config import get_session

pytestmark = pytest.mark.integration

PASSWORD = "password123"
TUNING_ID = "10000000-0000-4000-8000-000000000001"


@pytest.fixture
def client(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    SQLModel.metadata.create_all(engine)

    def override_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_auth_session] = override_session

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    SQLModel.metadata.drop_all(engine)
    engine.dispose()


def register(client, email: str, name: str | None = None):
    return client.post(
        "/auth/register",
        json={"email": email, "password": PASSWORD, "name": name},
    )


def login(client, email: str, password: str = PASSWORD):
    return client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )


def auth_headers(client, email: str) -> dict[str, str]:
    response = login(client, email)
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_register_login_and_me(client):
    response = register(client, "alex@example.com", "Alex")

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "alex@example.com"
    assert body["name"] == "Alex"
    assert "hashed_password" not in body

    response = login(client, "alex@example.com")

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"

    headers = {"Authorization": f"Bearer {response.json()['access_token']}"}
    response = client.get("/auth/me", headers=headers)

    assert response.status_code == 200
    assert response.json()["id"] == body["id"]


def test_register_normalizes_and_rejects_duplicate_email(client):
    assert register(client, "Alex@Example.com").status_code == 201

    response = register(client, "alex@example.com")

    assert response.status_code == 409
    assert response.json()["error"] == "CONFLICT"


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "not-an-email", "password": PASSWORD},
        {"email": "alex@example.com", "password": "short"},
    ],
)
def test_register_validates_input(client, payload):
    response = client.post("/auth/register", json=payload)

    assert response.status_code == 422


def test_login_is_generic_for_unknown_email_and_wrong_password(client):
    register(client, "alex@example.com")

    wrong_password = login(client, "alex@example.com", "wrong-password")
    unknown_email = login(client, "nobody@example.com")

    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert wrong_password.json()["detail"] == unknown_email.json()["detail"]


def test_protected_endpoints_require_a_token(client):
    assert client.post("/songs", json={"artist": "X", "title": "Y", "tuning_id": TUNING_ID}).status_code == 401
    assert client.get("/tunings/stats").status_code == 401
    assert client.get("/auth/me").status_code == 401

    response = client.get(
        "/auth/me", headers={"Authorization": "Bearer not-a-token"}
    )
    assert response.status_code == 401


def test_identity_comes_from_token_and_ownership_is_enforced(client):
    first = register(client, "first@example.com").json()
    second = register(client, "second@example.com").json()
    first_headers = auth_headers(client, "first@example.com")
    second_headers = auth_headers(client, "second@example.com")

    # A spoofed creator_id must be ignored: the token is the identity.
    response = client.post(
        "/songs",
        headers=first_headers,
        json={
            "artist": "Metallica",
            "title": "One",
            "tuning_id": TUNING_ID,
            "creator_id": second["id"],
        },
    )

    assert response.status_code == 200, response.text
    song_id = response.json()

    response = client.patch(
        f"/songs/{song_id}",
        headers=first_headers,
        json={"title": "One (Remastered)"},
    )
    assert response.status_code == 200
    assert response.json()["creator_id"] == first["id"]

    response = client.patch(
        f"/songs/{song_id}",
        headers=second_headers,
        json={"title": "Hijacked"},
    )
    assert response.status_code == 403
