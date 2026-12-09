import pytest
from pydantic import ValidationError

from schemas.song_create import SongCreate

USER_ID = "00000000-0000-4000-8000-000000000001"
TUNING_ID = "10000000-0000-4000-8000-000000000001"

VALID_PAYLOAD = {
    "artist": "Metallica",
    "title": "One",
    "tuning_id": TUNING_ID,
    "creator_id": USER_ID,
}


def test_valid_payload_is_accepted():
    song = SongCreate(**VALID_PAYLOAD)

    assert song.artist == "Metallica"
    assert song.title == "One"
    assert song.tuning_id == TUNING_ID
    assert song.creator_id == USER_ID


@pytest.mark.parametrize("missing", ["artist", "title", "tuning_id", "creator_id"])
def test_required_fields(missing):
    payload = dict(VALID_PAYLOAD)
    payload.pop(missing)

    with pytest.raises(ValidationError):
        SongCreate(**payload)


@pytest.mark.parametrize("field", ["tuning_id", "creator_id"])
@pytest.mark.parametrize("value", ["x" * 35, "x" * 37])
def test_ids_must_be_uuid_length(field, value):
    payload = {**VALID_PAYLOAD, field: value}

    with pytest.raises(ValidationError):
        SongCreate(**payload)


@pytest.mark.parametrize("field", ["artist", "title"])
def test_text_fields_must_not_be_empty(field):
    payload = {**VALID_PAYLOAD, field: ""}

    with pytest.raises(ValidationError):
        SongCreate(**payload)
