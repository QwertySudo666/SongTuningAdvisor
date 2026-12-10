import pytest
from pydantic import ValidationError

from schemas.song_create import SongCreate, SongResponse

USER_ID = "00000000-0000-4000-8000-000000000001"
TUNING_ID = "10000000-0000-4000-8000-000000000001"

VALID_PAYLOAD = {
    "artist": "Metallica",
    "title": "One",
    "tuning_id": TUNING_ID,
}


def test_valid_payload_is_accepted():
    song = SongCreate(**VALID_PAYLOAD)

    assert song.artist == "Metallica"
    assert song.title == "One"
    assert song.tuning_id == TUNING_ID


def test_creator_id_is_not_part_of_create_payload():
    # Identity comes from the access token, not the request body. A stale
    # client may still send creator_id; it must not become a schema field.
    song = SongCreate(**VALID_PAYLOAD, creator_id=USER_ID)

    assert "creator_id" not in song.model_dump()


@pytest.mark.parametrize("missing", ["artist", "title", "tuning_id"])
def test_required_fields(missing):
    payload = dict(VALID_PAYLOAD)
    payload.pop(missing)

    with pytest.raises(ValidationError):
        SongCreate(**payload)


@pytest.mark.parametrize("value", ["x" * 35, "x" * 37])
def test_tuning_id_must_be_uuid_length(value):
    payload = {**VALID_PAYLOAD, "tuning_id": value}

    with pytest.raises(ValidationError):
        SongCreate(**payload)


@pytest.mark.parametrize("field", ["artist", "title"])
def test_text_fields_must_not_be_empty(field):
    payload = {**VALID_PAYLOAD, field: ""}

    with pytest.raises(ValidationError):
        SongCreate(**payload)


def test_response_requires_creator_id():
    with pytest.raises(ValidationError):
        SongResponse(id="20000000-0000-4000-8000-000000000001", **VALID_PAYLOAD)
