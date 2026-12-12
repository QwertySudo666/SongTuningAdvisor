"""Shared fixtures for the test suite.

Unit tests never touch a real database: sessions and repositories are mocked so
that each test exercises exactly one layer.
"""

from unittest.mock import MagicMock

import pytest
from sqlmodel import Session

from models.song import Song
from models.tuning import Tuning
from models.user import User
from repositories.song_repository import SongRepository
from repositories.tuning_repository import TuningRepository
from repositories.user_repository import UserRepository
from services.auth_service import AuthService
from services.recommendation_service import RecommendationService
from services.song_service import SongService
from services.tuning_service import TuningService

USER_ID = "00000000-0000-4000-8000-000000000001"
OTHER_USER_ID = "00000000-0000-4000-8000-000000000002"

STANDARD_NOTES = [
    {"name": "E", "octave": 2},
    {"name": "A", "octave": 2},
    {"name": "D", "octave": 3},
    {"name": "G", "octave": 3},
    {"name": "B", "octave": 3},
    {"name": "E", "octave": 4},
]


@pytest.fixture
def session() -> MagicMock:
    """A mocked SQLModel session whose ``begin()`` acts as a context manager."""
    mock_session = MagicMock(spec=Session)
    mock_session.begin.return_value = MagicMock()
    return mock_session


@pytest.fixture
def song_repository() -> MagicMock:
    return MagicMock(spec=SongRepository)


@pytest.fixture
def tuning_repository() -> MagicMock:
    return MagicMock(spec=TuningRepository)


@pytest.fixture
def song_service(session: MagicMock, song_repository: MagicMock) -> SongService:
    return SongService(session=session, song_repository=song_repository)


@pytest.fixture
def tuning_service(session: MagicMock, tuning_repository: MagicMock) -> TuningService:
    return TuningService(session=session, tuning_repository=tuning_repository)


@pytest.fixture
def recommendation_service(
    session: MagicMock, tuning_repository: MagicMock
) -> RecommendationService:
    return RecommendationService(
        session=session, tuning_repository=tuning_repository
    )


@pytest.fixture
def user_repository() -> MagicMock:
    return MagicMock(spec=UserRepository)


@pytest.fixture
def auth_service(session: MagicMock, user_repository: MagicMock) -> AuthService:
    return AuthService(session=session, user_repository=user_repository)


@pytest.fixture
def make_song():
    """Factory for in-memory ``Song`` rows with sensible defaults."""

    def factory(**overrides) -> Song:
        values = {
            "id": "20000000-0000-4000-8000-000000000001",
            "artist_id": "Metallica",
            "tuning_id": "10000000-0000-4000-8000-000000000001",
            "creator_id": USER_ID,
            "title": "Master of Puppets",
        }
        values.update(overrides)
        return Song(**values)

    return factory


@pytest.fixture
def make_tuning():
    """Factory for in-memory ``Tuning`` rows with sensible defaults."""

    def factory(**overrides) -> Tuning:
        values = {
            "id": "10000000-0000-4000-8000-000000000001",
            "creator_id": USER_ID,
            "name": "Standard E",
            "notes": [dict(note) for note in STANDARD_NOTES],
        }
        values.update(overrides)
        return Tuning(**values)

    return factory


@pytest.fixture
def make_user():
    """Factory for in-memory ``User`` rows with sensible defaults."""

    def factory(**overrides) -> User:
        values = {
            "id": USER_ID,
            "email": "alex@example.com",
            "hashed_password": "not-a-real-hash",
            "name": "Alex",
            "is_active": True,
        }
        values.update(overrides)
        return User(**values)

    return factory
