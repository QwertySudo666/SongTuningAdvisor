"""HTTP-level recommendation tests (SQLite, no external services)."""

import uuid

import pytest
from sqlmodel import Session

from models.song import Song
from models.tuning import Tuning
from models.user_songs import UserSongs

pytestmark = pytest.mark.integration

PASSWORD = "password123"
EN_DASH = "\u2013"

E_STANDARD = [
    {"name": "E", "octave": 2},
    {"name": "A", "octave": 2},
    {"name": "D", "octave": 3},
    {"name": "G", "octave": 3},
    {"name": "B", "octave": 3},
    {"name": "E", "octave": 4},
]


def register(client, email: str):
    return client.post(
        "/auth/register",
        json={"email": email, "password": PASSWORD},
    )


def auth_headers(client, email: str) -> dict[str, str]:
    response = client.post(
        "/auth/login",
        data={"username": email, "password": PASSWORD},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_recommendation_for_notes(client):
    response = client.post(
        "/recommendations",
        json={
            "notes": E_STANDARD,
            "instrument": "guitar",
            "feel": "medium",
            "scale_length": 25.5,
            "include_alternatives": False,
        },
    )

    assert response.status_code == 200, response.text
    body = response.json()
    option = body["options"][0]

    assert body["tuning_name"] == "Custom tuning"
    assert option["scale_length"] == 25.5
    assert option["recommended"] is True
    assert [string["number"] for string in option["strings"]] == [6, 5, 4, 3, 2, 1]
    assert [string["gauge"] for string in option["strings"]] == [
        0.046,
        0.036,
        0.026,
        0.017,
        0.013,
        0.010,
    ]
    assert option["closest_sets"][0]["name"] == "D'Addario EXL110"
    assert option["closest_sets"][0]["gauges"] == f"10{EN_DASH}46"


@pytest.mark.parametrize(
    "payload",
    [
        {"notes": E_STANDARD, "tuning_id": "00000000-0000-4000-8000-000000000001"},
        {"instrument": "guitar"},
        {"notes": E_STANDARD, "instrument": "drums"},
    ],
)
def test_recommendation_validates_input(client, payload):
    response = client.post("/recommendations", json=payload)

    assert response.status_code == 422


def test_recommendation_rejects_unsupported_string_count(client):
    response = client.post(
        "/recommendations",
        json={"notes": E_STANDARD[:5], "instrument": "guitar"},
    )

    assert response.status_code == 422
    assert response.json()["error"] == "UNPROCESSABLE_ENTITY"


def test_for_me_requires_authentication(client):
    response = client.get("/recommendations/for-me")

    assert response.status_code == 401


def test_for_me_returns_recommendations_for_user_songs(client, db_engine):
    registration = register(client, "recs@example.com")
    assert registration.status_code == 201, registration.text
    user_id = registration.json()["id"]
    headers = auth_headers(client, "recs@example.com")

    tuning_id = str(uuid.uuid4())
    song_id = str(uuid.uuid4())

    with Session(db_engine) as session:
        session.add(
            Tuning(
                id=tuning_id,
                creator_id=user_id,
                name="E Standard",
                notes=[dict(note) for note in E_STANDARD],
            )
        )
        session.add(
            Song(
                id=song_id,
                artist_id="Test Artist",
                tuning_id=tuning_id,
                creator_id=user_id,
                title="One",
            )
        )
        session.add(UserSongs(user_id=user_id, song_id=song_id))
        session.commit()

    response = client.get(
        "/recommendations/for-me",
        params={
            "instrument": "guitar",
            "feel": "medium",
            "scale_length": 25.5,
        },
        headers=headers,
    )

    assert response.status_code == 200, response.text
    body = response.json()

    assert len(body) == 1
    assert body[0]["tuning"]["name"] == "E Standard"
    option = body[0]["recommendation"]["options"][0]
    assert option["scale_length"] == 25.5
    assert option["strings"][0]["gauge"] == 0.046

    stats = client.get("/tunings/stats", headers=headers)
    assert stats.status_code == 200
    assert stats.json() == [
        {
            "tuning_id": tuning_id,
            "tuning_name": "E Standard",
            "songs": 1,
            "percent": 100,
        }
    ]
