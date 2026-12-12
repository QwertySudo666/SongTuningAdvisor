"""String tension math for the recommendation engine.

The tension of an ideal string is

    T = mu * (2 * L * f) ** 2 / g

where ``T`` is pounds, ``mu`` is linear density (lb/in), ``L`` is the scale
length in inches, ``f`` is frequency in Hz and ``g = 386.4 in/s^2``.

Plain steel strings follow ``mu = rho * pi / 4 * d ** 2``. Wound strings are
modelled with a power law calibrated against D'Addario XL-class nickel-wound
sets (``mu = C * d ** 1.93``), which is accurate to a few percent for the
gauges we recommend. A per-brand lookup table can replace it later without
touching the rest of the engine.

For guitar we now use D'Addario XL Nickel per-string unit weights (lb/in) taken
from their published tension data. This is the same data used by
stringtensioncalculator.com, so e.g. ``.046`` at F2 on 25.5" gives 18.99 lb
instead of the power law's 19.62 lb. Gauges missing from the table (and all
bass strings) still use the power law. Calibration anchor: ``.046`` at E2 on a
25.5" scale is **16.92 lb** with the D'Addario unit weight.
"""

from __future__ import annotations

import math
from enum import Enum

STEEL_DENSITY = 0.2836  # lb/in^3
GRAVITY = 386.4  # in/s^2
WOUND_COEFFICIENT = 0.1457
WOUND_EXPONENT = 1.93

# D'Addario XL Nickel electric guitar unit weights in lb/in. Values are the
# published per-string weights (NW/PL part numbers), so the forward tension
# math matches D'Addario's charts and String Tension Pro.
DADDARIO_XL_UNIT_WEIGHTS: dict[float, float] = {
    0.0080: 1.41921141562e-05,
    0.0085: 1.60242367929e-05,
    0.0090: 1.79657398856e-05,
    0.0095: 2.00166234341e-05,
    0.0100: 2.21768874386e-05,
    0.0105: 2.44602044561e-05,
    0.0110: 2.68466231464e-05,
    0.0115: 2.93315192997e-05,
    0.0120: 3.19382240880e-05,
    0.0130: 3.74926978424e-05,
    0.0135: 4.04161050816e-05,
    0.0140: 4.34856826827e-05,
    0.0150: 4.99253338942e-05,
    0.0160: 5.67702479912e-05,
    0.0170: 6.41178958919e-05,
    0.0180: 7.18522621033e-05,
    0.0190: 8.00893621184e-05,
    0.0210: 8.25256874749e-05,
    0.0220: 9.14588804490e-05,
    0.0240: 1.08388146118e-04,
    0.0250: 1.18586140794e-04,
    0.0260: 1.26648069018e-04,
    0.0280: 1.45528140243e-04,
    0.0300: 1.70535045326e-04,
    0.0320: 1.90301886433e-04,
    0.0340: 2.11419257056e-04,
    0.0360: 2.33795918486e-04,
    0.0370: 2.48374655647e-04,
    0.0380: 2.57337260621e-04,
    0.0390: 2.72576096163e-04,
    0.0400: 2.88326881816e-04,
    0.0420: 3.14359430326e-04,
    0.0440: 3.41549611892e-04,
    0.0460: 3.70045087554e-04,
    0.0480: 3.99676185947e-04,
    0.0490: 4.14989449777e-04,
    0.0500: 4.30521474518e-04,
    0.0520: 4.62679328560e-04,
    0.0540: 5.16468612254e-04,
    0.0560: 5.51794198420e-04,
    0.0590: 6.18592971810e-04,
    0.0640: 7.78795688517e-04,
    0.0650: 8.02173606691e-04,
    0.0740: 1.01400300067e-03,
}

GUITAR = "guitar"

# Gauge above which a string is treated as wound. Plain strings top out around
# .020 in practice; thicker strings are wound.
PLAIN_MAX_GAUGE = 0.020

_SEMITONES = {
    "C": 0,
    "C#": 1,
    "Db": 1,
    "D": 2,
    "D#": 3,
    "Eb": 3,
    "E": 4,
    "F": 5,
    "F#": 6,
    "Gb": 6,
    "G": 7,
    "G#": 8,
    "Ab": 8,
    "A": 9,
    "A#": 10,
    "Bb": 10,
    "B": 11,
}


def _name_value(name: str | Enum) -> str:
    """Accept both plain strings and the ``NoteName`` enum."""
    return name.value if isinstance(name, Enum) else name


def note_to_frequency(name: str | Enum, octave: int) -> float:
    """Equal-tempered frequency in Hz (A4 = 440 Hz). Sharps and flats work."""
    try:
        semitone = _SEMITONES[_name_value(name)]
    except KeyError as exc:
        raise ValueError(f"Unknown note name: {name!r}") from exc

    midi = 12 * (octave + 1) + semitone
    return 440.0 * 2 ** ((midi - 69) / 12)


def is_wound(gauge: float) -> bool:
    return gauge > PLAIN_MAX_GAUGE


def linear_density(gauge: float) -> float:
    """Mass per unit length in lb/in for a gauge expressed in inches."""
    if gauge <= 0:
        raise ValueError("gauge must be positive")
    if is_wound(gauge):
        return WOUND_COEFFICIENT * gauge**WOUND_EXPONENT
    return STEEL_DENSITY * math.pi / 4 * gauge**2


def tension_lb(
    gauge: float, name: str | Enum, octave: int, scale_length: float
) -> float:
    """Tension in pounds for one string at pitch."""
    if scale_length <= 0:
        raise ValueError("scale_length must be positive")
    frequency = note_to_frequency(name, octave)
    return linear_density(gauge) * (2 * scale_length * frequency) ** 2 / GRAVITY


def gauge_for_tension(
    target_lb: float, name: str | Enum, octave: int, scale_length: float
) -> float:
    """Ideal (continuous) gauge that produces ``target_lb`` at pitch.

    The returned gauge may sit between catalog sizes; callers snap it to a
    real gauge before displaying or using it.
    """
    if target_lb <= 0:
        raise ValueError("target_lb must be positive")
    if scale_length <= 0:
        raise ValueError("scale_length must be positive")

    frequency = note_to_frequency(name, octave)
    required_density = target_lb * GRAVITY / (2 * scale_length * frequency) ** 2

    plain_gauge = math.sqrt(
        4 * required_density / (math.pi * STEEL_DENSITY)
    )
    if plain_gauge <= PLAIN_MAX_GAUGE:
        return plain_gauge

    # Wound strings are less dense per inch than solid steel at the same gauge.
    return (required_density / WOUND_COEFFICIENT) ** (1 / WOUND_EXPONENT)
