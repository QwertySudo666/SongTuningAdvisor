import pytest
from pydantic import ValidationError

from schemas.note import Note
from schemas.tuning import TuningCreate, TuningResponse

USER_ID = "00000000-0000-4000-8000-000000000001"
TUNING_ID = "10000000-0000-4000-8000-000000000001"
VALID_NOTES = [
    Note(name="E", octave=2),
    Note(name="A", octave=2),
    Note(name="D", octave=3),
    Note(name="G", octave=3),
    Note(name="B", octave=3),
    Note(name="E", octave=4),
]


def test_valid_payload_is_accepted():
    tuning = TuningCreate(name="Standard E", notes=VALID_NOTES)

    assert tuning.name == "Standard E"
    assert tuning.notes == VALID_NOTES


def test_creator_id_is_not_part_of_create_payload():
    tuning = TuningCreate(name="Standard E", notes=VALID_NOTES, creator_id=USER_ID)

    assert "creator_id" not in tuning.model_dump()


def test_name_must_not_be_empty():
    with pytest.raises(ValidationError):
        TuningCreate(name="", notes=VALID_NOTES)


@pytest.mark.parametrize("count", [3, 10])
def test_notes_count_bounds(count):
    notes = [Note(name="E", octave=2) for _ in range(count)]

    with pytest.raises(ValidationError):
        TuningCreate(name="Standard E", notes=notes)


def test_response_requires_id_and_creator():
    with pytest.raises(ValidationError):
        TuningResponse(creator_id=USER_ID, name="Standard E", notes=VALID_NOTES)

    with pytest.raises(ValidationError):
        TuningResponse(id=TUNING_ID, name="Standard E", notes=VALID_NOTES)


@pytest.mark.parametrize("field", ["id", "creator_id"])
@pytest.mark.parametrize("value", ["x" * 35, "x" * 37])
def test_response_ids_must_be_uuid_length(field, value):
    payload = {
        "id": TUNING_ID,
        "creator_id": USER_ID,
        "name": "Standard E",
        "notes": VALID_NOTES,
        field: value,
    }

    with pytest.raises(ValidationError):
        TuningResponse(**payload)
