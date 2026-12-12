import math
from typing import Annotated

from fastapi import Depends

from core import string_catalog as catalog
from core.tension import gauge_for_tension, is_wound, tension_lb
from errors.not_found_error import NotFoundError
from errors.unsupported_string_count_error import UnsupportedStringCountError
from repositories.db_config import SessionDep
from repositories.tuning_repository import TuningRepository
from schemas.note import Note
from schemas.recommendation import (
    Feel,
    Instrument,
    ReadyMadeSet,
    RecommendationRequest,
    RecommendationResponse,
    ScaleOption,
    StringSetup,
    TuningRecommendation,
)
from services.tuning_service import to_tuning_response

GAUGE_MISMATCH_THRESHOLD = 0.08
HEAVY_GAUGE = 0.070
# Errors are aggregated with a power mean so that one badly matched string
# counts more than several tiny misses: (mean(error^p))^(1/p). p=1 is the
# plain average, p=2 is RMS, and larger p approaches the worst string.
#
# TODO(scoring): keep the comparison error-based. Do NOT collapse to signed
# total tension: one over-tensioned string can hide one under-tensioned string
# and the total still looks right. Possible refinements, not implemented yet:
#   - asymmetric penalty: over-tension (error > 0) is riskier than
#     under-tension (buzz), e.g. weight +1.2 / -0.8, or the reverse;
#   - per-string weights, e.g. heavier/bass strings count more than high E;
#   - use total tension only as a tie-breaker between near-equal options.
ERROR_POWER = 2.0
WARNING_PENALTY = 0.02


def _note_label(note: Note) -> str:
    name = getattr(note.name, "value", note.name)
    return f"{name}{note.octave}"


def _power_mean(values: list[float], power: float = ERROR_POWER) -> float:
    if not values:
        return 0.0
    return (sum(value**power for value in values) / len(values)) ** (1 / power)


class RecommendationService:
    def __init__(
        self,
        session: SessionDep,
        tuning_repository: Annotated[
            TuningRepository, Depends(TuningRepository)
        ],
    ):
        self.session = session
        self.tuning_repository = tuning_repository

    def recommend(self, request: RecommendationRequest) -> RecommendationResponse:
        notes, tuning_name = self._resolve_tuning(request)
        instrument = request.instrument.value

        supported = catalog.supported_string_counts(instrument)
        if len(notes) not in supported:
            raise UnsupportedStringCountError(instrument, len(notes), supported)

        profile = catalog.reference_profile(instrument, len(notes))
        factor = catalog.FEEL_FACTORS[request.feel.value]
        targets = [target * factor for target in profile]

        if request.scale_length is not None:
            primary = request.scale_length
            scales = [primary]
            if request.include_alternatives:
                scales.extend(
                    scale
                    for scale in catalog.COMMON_SCALES[instrument]
                    if scale != primary
                )
        else:
            primary = None
            scales = list(catalog.COMMON_SCALES[instrument])

        options = [
            self._build_option(notes, targets, scale, instrument)
            for scale in scales
        ]

        if primary is not None:
            options[0].recommended = True
            options = [options[0], *sorted(options[1:], key=lambda option: option.score)]
        else:
            options.sort(key=lambda option: option.score)
            options[0].recommended = True

        return RecommendationResponse(
            tuning_name=tuning_name,
            instrument=request.instrument,
            feel=request.feel,
            options=options,
        )

    def recommend_for_user(
        self,
        user_id: str,
        *,
        instrument: Instrument,
        feel: Feel | None = None,
        scale_length: float | None = None,
        limit: int = 3,
    ) -> list[TuningRecommendation]:
        stats = self.tuning_repository.get_user_tuning_stats(self.session, user_id)
        if not stats:
            return []

        results: list[TuningRecommendation] = []
        for stat in stats:
            db_tuning = self.tuning_repository.get_by_id(
                self.session, stat.tuning_id
            )
            if db_tuning is None:
                continue

            request = RecommendationRequest(
                notes=[Note(**note) for note in db_tuning.notes],
                tuning_name=db_tuning.name,
                instrument=instrument,
                feel=feel or Feel.medium,
                scale_length=scale_length,
            )
            results.append(
                TuningRecommendation(
                    tuning=to_tuning_response(db_tuning),
                    recommendation=self.recommend(request),
                )
            )
            if len(results) >= limit:
                break

        return results

    def _resolve_tuning(
        self, request: RecommendationRequest
    ) -> tuple[list[Note], str]:
        if request.tuning_id is not None:
            db_tuning = self.tuning_repository.get_by_id(
                self.session, request.tuning_id
            )
            if db_tuning is None:
                raise NotFoundError("Tuning", request.tuning_id)
            notes = [Note(**note) for note in db_tuning.notes]
            return notes, db_tuning.name

        return list(request.notes or []), request.tuning_name or "Custom tuning"

    def _build_option(
        self,
        notes: list[Note],
        targets: list[float],
        scale_length: float,
        instrument: str,
    ) -> ScaleOption:
        gauges = catalog.GAUGES_BY_INSTRUMENT[instrument]
        lightest, heaviest = gauges[0], gauges[-1]
        string_count = len(notes)

        strings: list[StringSetup] = []
        warnings: list[str] = []
        total = 0.0
        errors: list[float] = []

        for index, (note, target) in enumerate(zip(notes, targets)):
            ideal = gauge_for_tension(target, note.name, note.octave, scale_length)
            gauge = self._snap_gauge(ideal, instrument)
            actual = tension_lb(gauge, note.name, note.octave, scale_length)
            error = abs(actual - target) / target

            total += actual
            errors.append(error)

            if ideal > heaviest:
                warnings.append(
                    f"{_note_label(note)} needs a {ideal:.3f}\" gauge for "
                    f"{target:.1f} lb, heavier than the supported {heaviest:.3f}\"."
                )
            elif ideal < lightest:
                warnings.append(
                    f"{_note_label(note)} needs a {ideal:.3f}\" gauge for "
                    f"{target:.1f} lb, lighter than the supported {lightest:.3f}\"."
                )

            if instrument == catalog.GUITAR and gauge >= HEAVY_GAUGE:
                warnings.append(
                    f"{gauge:.3f}\" is a heavy gauge; check the nut slot and tuner."
                )

            if error > GAUGE_MISMATCH_THRESHOLD:
                warnings.append(
                    f"{_note_label(note)} lands at {actual:.1f} lb vs a "
                    f"{target:.1f} lb target."
                )

            strings.append(
                StringSetup(
                    number=string_count - index,
                    note=note,
                    gauge=round(gauge, 3),
                    tension_lb=round(actual, 2),
                    target_tension_lb=round(target, 2),
                    wound=is_wound(gauge),
                )
            )

        warnings = list(dict.fromkeys(warnings))

        return ScaleOption(
            scale_length=scale_length,
            strings=strings,
            total_tension_lb=round(total, 1),
            score=round(
                _power_mean(errors) + WARNING_PENALTY * len(warnings), 4
            ),
            warnings=warnings,
            closest_sets=self._match_sets(notes, targets, scale_length, instrument),
        )

    @staticmethod
    def _snap_gauge(ideal: float, instrument: str) -> float:
        gauges = catalog.GAUGES_BY_INSTRUMENT[instrument]
        wound = is_wound(ideal)
        candidates = [gauge for gauge in gauges if is_wound(gauge) == wound]
        if not candidates:
            candidates = list(gauges)
        return min(candidates, key=lambda gauge: abs(math.log(gauge) - math.log(ideal)))

    @staticmethod
    def _match_sets(
        notes: list[Note],
        targets: list[float],
        scale_length: float,
        instrument: str,
    ) -> list[ReadyMadeSet]:
        target_total = sum(targets)
        matches: list[tuple[float, ReadyMadeSet]] = []

        for ready_set in catalog.SET_CATALOG:
            if ready_set.instrument != instrument:
                continue
            if len(ready_set.gauges) != len(notes):
                continue

            total = 0.0
            errors: list[float] = []
            for note, target, gauge in zip(notes, targets, ready_set.gauges):
                actual = tension_lb(gauge, note.name, note.octave, scale_length)
                total += actual
                errors.append(abs(actual - target) / target)

            matches.append(
                (
                    _power_mean(errors),
                    ReadyMadeSet(
                        name=ready_set.name,
                        gauges=catalog.format_gauge_range(ready_set.gauges),
                        total_tension_lb=round(total, 1),
                        delta_lb=round(total - target_total, 1),
                    ),
                )
            )

        matches.sort(key=lambda match: match[0])
        return [ready_set for _, ready_set in matches[:3]]
