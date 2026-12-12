"""Reference string sets, available gauges and ready-made set data.

Everything here is data only. The numbers come from common D'Addario XL / Ernie
Ball sets and are meant as sensible starting points, not brand-exact
measurements. The tension formula lives in ``core.tension``.
"""

from __future__ import annotations

from dataclasses import dataclass

from core.tension import tension_lb

GUITAR = "guitar"
BASS = "bass"

_PLAIN_GAUGES = (
    0.008,
    0.009,
    0.010,
    0.011,
    0.012,
    0.013,
    0.014,
    0.015,
    0.016,
    0.017,
    0.018,
    0.019,
    0.020,
)

_WOUND_GAUGES = (
    0.022,
    0.024,
    0.026,
    0.028,
    0.030,
    0.032,
    0.034,
    0.036,
    0.038,
    0.040,
    0.042,
    0.044,
    0.046,
    0.048,
    0.050,
    0.052,
    0.054,
    0.056,
    0.058,
    0.060,
    0.062,
    0.064,
    0.066,
    0.068,
    0.070,
    0.072,
    0.074,
    0.076,
    0.078,
    0.080,
)

_BASS_GAUGES = (
    0.032,
    0.035,
    0.040,
    0.045,
    0.050,
    0.055,
    0.060,
    0.065,
    0.070,
    0.075,
    0.080,
    0.085,
    0.090,
    0.095,
    0.100,
    0.105,
    0.110,
    0.115,
    0.120,
    0.125,
    0.130,
    0.135,
    0.140,
    0.145,
    0.150,
)

GAUGES_BY_INSTRUMENT: dict[str, tuple[float, ...]] = {
    GUITAR: _PLAIN_GAUGES + _WOUND_GAUGES,
    BASS: _BASS_GAUGES,
}

COMMON_SCALES: dict[str, tuple[float, ...]] = {
    GUITAR: (24.75, 25.0, 25.5, 26.0, 26.5, 27.0, 28.0),
    BASS: (30.0, 34.0, 35.0, 36.0),
}

# Feel is expressed relative to the reference set. Tension scales with gauge
# squared, so +/-10% tension is only about +/-5% gauge.
FEEL_FACTORS: dict[str, float] = {
    "light": 0.90,
    "medium": 1.00,
    "firm": 1.10,
}


@dataclass(frozen=True)
class ReferenceSet:
    """The "medium feel" anchor for one instrument / string count."""

    instrument: str
    string_count: int
    scale_length: float
    notes: tuple[tuple[str, int], ...]  # low -> high
    gauges: tuple[float, ...]  # low -> high


REFERENCE_SETS: dict[tuple[str, int], ReferenceSet] = {
    (GUITAR, 6): ReferenceSet(
        instrument=GUITAR,
        string_count=6,
        scale_length=25.5,
        notes=(("E", 2), ("A", 2), ("D", 3), ("G", 3), ("B", 3), ("E", 4)),
        gauges=(0.046, 0.036, 0.026, 0.017, 0.013, 0.010),
    ),
    (GUITAR, 7): ReferenceSet(
        instrument=GUITAR,
        string_count=7,
        scale_length=25.5,
        notes=(
            ("B", 1),
            ("E", 2),
            ("A", 2),
            ("D", 3),
            ("G", 3),
            ("B", 3),
            ("E", 4),
        ),
        gauges=(0.059, 0.046, 0.036, 0.026, 0.017, 0.013, 0.010),
    ),
    (GUITAR, 8): ReferenceSet(
        instrument=GUITAR,
        string_count=8,
        scale_length=25.5,
        notes=(
            ("F#", 1),
            ("B", 1),
            ("E", 2),
            ("A", 2),
            ("D", 3),
            ("G", 3),
            ("B", 3),
            ("E", 4),
        ),
        gauges=(0.074, 0.059, 0.046, 0.036, 0.026, 0.017, 0.013, 0.010),
    ),
    (BASS, 4): ReferenceSet(
        instrument=BASS,
        string_count=4,
        scale_length=34.0,
        notes=(("E", 1), ("A", 1), ("D", 2), ("G", 2)),
        gauges=(0.105, 0.085, 0.065, 0.045),
    ),
    (BASS, 5): ReferenceSet(
        instrument=BASS,
        string_count=5,
        scale_length=34.0,
        notes=(("B", 0), ("E", 1), ("A", 1), ("D", 2), ("G", 2)),
        gauges=(0.130, 0.105, 0.085, 0.065, 0.045),
    ),
    (BASS, 6): ReferenceSet(
        instrument=BASS,
        string_count=6,
        scale_length=34.0,
        notes=(("B", 0), ("E", 1), ("A", 1), ("D", 2), ("G", 2), ("C", 3)),
        gauges=(0.130, 0.105, 0.085, 0.065, 0.045, 0.032),
    ),
}


@dataclass(frozen=True)
class ReadyMadeSet:
    name: str
    instrument: str
    gauges: tuple[float, ...]  # low -> high


SET_CATALOG: tuple[ReadyMadeSet, ...] = (
    # Guitar, 6 strings
    ReadyMadeSet("D'Addario EXL120", GUITAR, (0.042, 0.032, 0.024, 0.016, 0.011, 0.009)),
    ReadyMadeSet("D'Addario EXL110", GUITAR, (0.046, 0.036, 0.026, 0.017, 0.013, 0.010)),
    ReadyMadeSet("D'Addario EXL115", GUITAR, (0.049, 0.040, 0.030, 0.018, 0.014, 0.011)),
    ReadyMadeSet("D'Addario EXL140", GUITAR, (0.052, 0.042, 0.030, 0.017, 0.013, 0.010)),
    ReadyMadeSet("D'Addario EXL148", GUITAR, (0.060, 0.048, 0.036, 0.024, 0.016, 0.012)),
    ReadyMadeSet("Ernie Ball Regular Slinky", GUITAR, (0.046, 0.036, 0.026, 0.017, 0.013, 0.010)),
    ReadyMadeSet("Ernie Ball Hybrid Slinky", GUITAR, (0.046, 0.036, 0.026, 0.016, 0.011, 0.009)),
    ReadyMadeSet("Ernie Ball Skinny Top Heavy Bottom", GUITAR, (0.052, 0.042, 0.030, 0.017, 0.013, 0.010)),
    ReadyMadeSet("Ernie Ball Not Even Slinky", GUITAR, (0.056, 0.044, 0.034, 0.024, 0.016, 0.012)),
    # Guitar, 7 strings
    ReadyMadeSet("D'Addario EXL120-7", GUITAR, (0.054, 0.042, 0.032, 0.024, 0.016, 0.011, 0.009)),
    ReadyMadeSet("D'Addario EXL110-7", GUITAR, (0.059, 0.046, 0.036, 0.026, 0.017, 0.013, 0.010)),
    ReadyMadeSet("Ernie Ball Regular Slinky 7", GUITAR, (0.056, 0.046, 0.036, 0.026, 0.017, 0.013, 0.010)),
    ReadyMadeSet("Ernie Ball Power Slinky 7", GUITAR, (0.058, 0.048, 0.038, 0.028, 0.018, 0.014, 0.011)),
    # Guitar, 8 strings
    ReadyMadeSet("D'Addario EXL120-8", GUITAR, (0.065, 0.054, 0.042, 0.032, 0.024, 0.016, 0.011, 0.009)),
    ReadyMadeSet("Ernie Ball Regular Slinky 8", GUITAR, (0.074, 0.056, 0.046, 0.036, 0.026, 0.017, 0.013, 0.010)),
    # Bass, 4 strings
    ReadyMadeSet("D'Addario EXL165", BASS, (0.105, 0.085, 0.065, 0.045)),
    ReadyMadeSet("D'Addario EXL170", BASS, (0.100, 0.080, 0.065, 0.045)),
    ReadyMadeSet("Ernie Ball Regular Slinky Bass", BASS, (0.105, 0.085, 0.065, 0.050)),
    # Bass, 5 strings
    ReadyMadeSet("D'Addario EXL165-5", BASS, (0.135, 0.105, 0.085, 0.065, 0.045)),
    ReadyMadeSet("Ernie Ball Regular Slinky 5", BASS, (0.130, 0.105, 0.085, 0.065, 0.045)),
    # Bass, 6 strings
    ReadyMadeSet("D'Addario EXL170-6", BASS, (0.130, 0.105, 0.085, 0.065, 0.045, 0.032)),
    ReadyMadeSet("Ernie Ball Regular Slinky 6", BASS, (0.130, 0.105, 0.085, 0.065, 0.045, 0.032)),
)


def supported_string_counts(instrument: str) -> list[int]:
    return sorted(
        string_count
        for (set_instrument, string_count) in REFERENCE_SETS
        if set_instrument == instrument
    )


def reference_profile(instrument: str, string_count: int) -> tuple[float, ...]:
    """Per-string target tension (lb) for the medium reference set."""
    reference = REFERENCE_SETS[(instrument, string_count)]
    return tuple(
        tension_lb(gauge, name, octave, reference.scale_length)
        for (name, octave), gauge in zip(reference.notes, reference.gauges)
    )


def format_gauge_range(gauges: tuple[float, ...]) -> str:
    """Format a low -> high gauge tuple the way guitarists read it: 10-46."""
    return f"{gauges[-1] * 1000:.0f}\u2013{gauges[0] * 1000:.0f}"
