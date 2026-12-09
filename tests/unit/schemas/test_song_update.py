import pytest
from pydantic import ValidationError

from schemas.song_update import SongUpdate

TUNING_ID = "10000000-0000-4000-8000-000000000001"


def test_requires_at_least_one_field():
    with pytest.raises(ValidationError, match="At least one field"):
        SongUpdate()


def test_explicit_none_does_not_count_as_a_change():
    with pytest.raises(ValidationError, match="At least one field"):
        SongUpdate(title=None)


def test_none_is_ignored_when_other_fields_are_present():
    update = SongUpdate(title="One", tuning_id=None)

    assert update.model_dump(exclude_unset=True, exclude_none=True) == {"title": "One"}


def test_partial_update_keeps_only_provided_fields():
    update = SongUpdate(title="Master of Puppets")

    assert update.model_fields_set == {"title"}
    assert update.model_dump(exclude_unset=True) == {"title": "Master of Puppets"}


def test_full_payload_is_accepted():
    update = SongUpdate(artist="Metallica", title="One", tuning_id=TUNING_ID)

    assert update.artist == "Metallica"
    assert update.title == "One"
    assert update.tuning_id == TUNING_ID


@pytest.mark.parametrize(
    "payload",
    [
        {"artist": ""},
        {"title": ""},
        {"title": "x" * 201},
        {"tuning_id": "too-short"},
        {"tuning_id": "x" * 37},
    ],
)
def test_invalid_values_are_rejected(payload):
    with pytest.raises(ValidationError):
        SongUpdate(**payload)
