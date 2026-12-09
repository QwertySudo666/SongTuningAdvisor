import pytest
from pydantic import ValidationError

from schemas.note import Note, NoteName


def test_sharp_note_is_parsed():
    note = Note(name="F#", octave=1)

    assert note.name is NoteName.f_sharp
    assert note.octave == 1


def test_flat_note_is_parsed():
    note = Note(name="Bb", octave=1)

    assert note.name is NoteName.b_flat


@pytest.mark.parametrize("name", ["H", "Cb", "e", ""])
def test_invalid_note_names_are_rejected(name):
    with pytest.raises(ValidationError):
        Note(name=name, octave=2)


@pytest.mark.parametrize("octave", [-1, 9])
def test_octave_must_be_within_range(octave):
    with pytest.raises(ValidationError):
        Note(name="E", octave=octave)
