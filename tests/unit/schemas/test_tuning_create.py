import pytest
from pydantic import ValidationError

from schemas.note import Note
from schemas.tuning import TuningCreate, TuningResponse

USER_ID = "00000000-0000-4000-8000-000000000001"
VALID_NOTES = [
    Note(name="E", octave=2),
    Note(name="A", octave=2),
    Note(name="D", octave=3),
    Note(name="G", octave=3),
    Note(name="B", octave=3),
    Note(name="E", octave=4),
]


def test_valid_payload_is_accepted():
    tuning = TuningCreate(creator_id=USER_ID, name="Standard E", notes=VALID_NOTES)

    assert tuning.name == "Standard E"
    assert tuning.notes == VALID_NOTES


def test_creator_id_must_be_uuid_length():
    with pytest.raises(ValidationError):
        TuningCreate(creator_id="short", name="Standard E", notes=VALID_NOTES)


def test_name_must_not_be_empty():
    with pytest.raises(ValidationError):
        TuningCreate(creator_id=USER_ID, name="", notes=VALID_NOTES)


@pytest.mark.parametrize("count", [3, 10])
def test_notes_count_bounds(count):
    notes = [Note(name="E", octave=2) for _ in range(count)]

    with pytest.raises(ValidationError):
        TuningCreate(creator_id=USER_ID, name="Standard E", notes=notes)


def test_response_requires_id():
    with pytest.raises(ValidationError):
        TuningResponse(creator_id=USER_ID, name="Standard E", notes=VALID_NOTES)


def test_response_id_must_be_uuid_length():
    with pytest.raises(ValidationError):
        TuningResponse(id="short", creator_id=USER_ID, name="Standard E", notes=VALID_NOTES)
