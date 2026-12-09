import uuid

import pytest

from errors.forbidden_error import ForbiddenError
from errors.not_found_error import NotFoundError
from models.song import Song
from schemas.page import Page
from schemas.pagination_params import PaginationParams
from schemas.song_create import SongCreate
from schemas.song_filters import SongFilters
from schemas.song_update import SongUpdate

USER_ID = "00000000-0000-4000-8000-000000000001"
OTHER_USER_ID = "00000000-0000-4000-8000-000000000002"
TUNING_ID = "10000000-0000-4000-8000-000000000001"
OTHER_TUNING_ID = "10000000-0000-4000-8000-000000000002"
SONG_ID = "20000000-0000-4000-8000-000000000001"


def test_update_song_applies_partial_changes(
    song_service, song_repository, session, make_song
):
    db_song = make_song(title="Old title", tuning_id=TUNING_ID)
    song_repository.get_by_id.return_value = db_song

    response = song_service.update_song(
        SONG_ID, USER_ID, SongUpdate(title="New title", tuning_id=OTHER_TUNING_ID)
    )

    assert response.id == SONG_ID
    assert response.title == "New title"
    assert response.tuning_id == OTHER_TUNING_ID
    assert db_song.title == "New title"
    assert db_song.tuning_id == OTHER_TUNING_ID
    song_repository.get_by_id.assert_called_once_with(session, SONG_ID)
    session.begin.assert_called_once()


def test_update_song_leaves_unmentioned_fields_untouched(
    song_service, song_repository, make_song
):
    db_song = make_song(artist_id="Metallica", title="Old title", tuning_id=TUNING_ID)
    song_repository.get_by_id.return_value = db_song

    song_service.update_song(SONG_ID, USER_ID, SongUpdate(title="New title"))

    assert db_song.artist_id == "Metallica"
    assert db_song.tuning_id == TUNING_ID


def test_update_song_maps_artist_to_artist_id(
    song_service, song_repository, make_song
):
    db_song = make_song(artist_id="Metallica")
    song_repository.get_by_id.return_value = db_song

    response = song_service.update_song(SONG_ID, USER_ID, SongUpdate(artist="Slayer"))

    assert db_song.artist_id == "Slayer"
    assert response.artist == "Slayer"


def test_update_song_raises_not_found(song_service, song_repository):
    song_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError, match=f"Song with id '{SONG_ID}'"):
        song_service.update_song(SONG_ID, USER_ID, SongUpdate(title="New title"))


def test_update_song_rejects_non_creator(song_service, song_repository, make_song):
    db_song = make_song(creator_id=OTHER_USER_ID, title="Old title")
    song_repository.get_by_id.return_value = db_song

    with pytest.raises(ForbiddenError):
        song_service.update_song(SONG_ID, USER_ID, SongUpdate(title="Hijacked"))

    assert db_song.title == "Old title"


def test_add_song_persists_mapped_fields(song_service, song_repository, monkeypatch):
    generated = uuid.UUID("30000000-0000-4000-8000-000000000001")
    monkeypatch.setattr("services.song_service.uuid.uuid7", lambda: generated)

    result = song_service.add_song(
        SongCreate(
            artist="Metallica",
            title="One",
            tuning_id=TUNING_ID,
            creator_id=USER_ID,
        )
    )

    assert result == str(generated)
    saved = song_repository.add_song.call_args.args[0]
    assert isinstance(saved, Song)
    assert saved.id == str(generated)
    assert saved.artist_id == "Metallica"
    assert saved.title == "One"
    assert saved.tuning_id == TUNING_ID
    assert saved.creator_id == USER_ID


def test_get_songs_maps_page(song_service, song_repository, make_song):
    song_repository.get_songs.return_value = Page(
        items=[make_song()], total=1, page=0, size=20, pages=1
    )

    result = song_service.get_songs(SongFilters(), PaginationParams())

    assert result.total == 1
    assert result.pages == 1
    assert len(result.items) == 1
    assert result.items[0].id == SONG_ID
    assert result.items[0].artist == "Metallica"


def test_add_song_to_library_delegates(song_service, song_repository, session):
    song_service.add_song_to_library(USER_ID, SONG_ID)

    song_repository.add_song_to_library.assert_called_once_with(
        session, user_id=USER_ID, song_id=SONG_ID
    )
