import pytest
from pydantic import ValidationError

from schemas.note import Note
from schemas.tuning_update import TuningUpdate

VALID_NOTES = [
    Note(name="E", octave=2),
    Note(name="A", octave=2),
    Note(name="D", octave=3),
    Note(name="G", octave=3),
    Note(name="B", octave=3),
    Note(name="E", octave=4),
]


def test_requires_at_least_one_field():
    with pytest.raises(ValidationError, match="At least one field"):
        TuningUpdate()


def test_explicit_none_does_not_count_as_a_change():
    with pytest.raises(ValidationError, match="At least one field"):
        TuningUpdate(name=None)


def test_name_only_update_is_accepted():
    update = TuningUpdate(name="Drop D")

    assert update.model_dump(exclude_unset=True) == {"name": "Drop D"}


def test_notes_only_update_is_accepted():
    update = TuningUpdate(notes=VALID_NOTES)

    assert update.notes == VALID_NOTES


@pytest.mark.parametrize("count", [3, 10])
def test_notes_must_have_between_four_and_nine_strings(count):
    notes = [Note(name="E", octave=2) for _ in range(count)]

    with pytest.raises(ValidationError):
        TuningUpdate(notes=notes)


def test_invalid_note_is_rejected():
    notes = [Note(name="E", octave=2) for _ in range(3)] + [Note(name="E", octave=2)]

    with pytest.raises(ValidationError):
        TuningUpdate(notes=[*notes, Note(name="H", octave=2)])
