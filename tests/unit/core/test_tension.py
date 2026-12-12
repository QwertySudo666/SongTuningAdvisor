import pytest

from core.tension import (
    gauge_for_tension,
    is_wound,
    linear_density,
    note_to_frequency,
    tension_lb,
)
from schemas.note import NoteName

REFERENCE_SCALE = 25.5


def test_note_to_frequency_uses_equal_temperament():
    assert note_to_frequency("A", 4) == pytest.approx(440.0)
    assert note_to_frequency("E", 4) == pytest.approx(329.628, abs=0.001)
    assert note_to_frequency("E", 2) == pytest.approx(82.407, abs=0.001)


def test_note_to_frequency_accepts_flats_and_enum_like_values():
    assert note_to_frequency("Bb", 4) == pytest.approx(note_to_frequency("A#", 4))
    assert note_to_frequency("Db", 3) == pytest.approx(note_to_frequency("C#", 3))
    assert note_to_frequency(NoteName.a, 4) == pytest.approx(440.0)


def test_note_to_frequency_rejects_unknown_names():
    with pytest.raises(ValueError, match="Unknown note"):
        note_to_frequency("H", 2)


def test_plain_string_tensions_match_published_reference_values():
    assert tension_lb(0.010, "E", 4, REFERENCE_SCALE) == pytest.approx(16.3, abs=0.1)
    assert tension_lb(0.013, "B", 3, REFERENCE_SCALE) == pytest.approx(15.45, abs=0.1)
    assert tension_lb(0.017, "G", 3, REFERENCE_SCALE) == pytest.approx(16.65, abs=0.1)


def test_wound_string_tensions_match_reference_set():
    assert tension_lb(0.046, "E", 2, REFERENCE_SCALE) == pytest.approx(17.5, abs=0.2)
    assert tension_lb(0.036, "A", 2, REFERENCE_SCALE) == pytest.approx(19.5, abs=0.3)
    assert tension_lb(0.026, "D", 3, REFERENCE_SCALE) == pytest.approx(18.4, abs=0.3)


def test_gauge_for_tension_round_trips():
    for gauge, name, octave in [
        (0.010, "E", 4),
        (0.017, "G", 3),
        (0.046, "E", 2),
        (0.105, "E", 1),
    ]:
        target = tension_lb(gauge, name, octave, REFERENCE_SCALE)
        solved = gauge_for_tension(target, name, octave, REFERENCE_SCALE)
        assert solved == pytest.approx(gauge, rel=1e-6)


def test_gauge_for_tension_selects_string_family():
    high_string = gauge_for_tension(16.3, "E", 4, REFERENCE_SCALE)
    low_string = gauge_for_tension(17.5, "E", 2, REFERENCE_SCALE)

    assert high_string <= 0.020
    assert low_string > 0.020


def test_longer_scale_needs_a_thinner_gauge_for_the_same_tension():
    short = gauge_for_tension(17.5, "E", 2, 24.75)
    long = gauge_for_tension(17.5, "E", 2, 27.0)

    assert long < short


def test_wound_threshold():
    assert not is_wound(0.020)
    assert is_wound(0.022)


def test_linear_density_rejects_invalid_input():
    with pytest.raises(ValueError, match="gauge"):
        linear_density(0)


def test_tension_rejects_invalid_scale():
    with pytest.raises(ValueError, match="scale_length"):
        tension_lb(0.010, "E", 4, 0)


def test_gauge_for_tension_rejects_non_positive_target():
    with pytest.raises(ValueError, match="target_lb"):
        gauge_for_tension(0, "E", 4, REFERENCE_SCALE)
