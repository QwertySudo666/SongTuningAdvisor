import pytest

from core import string_catalog as catalog
from errors.not_found_error import NotFoundError
from errors.unsupported_string_count_error import UnsupportedStringCountError
from schemas.note import Note
from schemas.recommendation import Feel, Instrument, RecommendationRequest
from schemas.stats import UserTuningStatsResponse
from services.recommendation_service import _power_mean

USER_ID = "00000000-0000-4000-8000-000000000001"
TUNING_ID = "10000000-0000-4000-8000-000000000001"
EN_DASH = "\u2013"

E_STANDARD = [
    Note(name="E", octave=2),
    Note(name="A", octave=2),
    Note(name="D", octave=3),
    Note(name="G", octave=3),
    Note(name="B", octave=3),
    Note(name="E", octave=4),
]

DROP_C = [
    Note(name="C", octave=2),
    Note(name="G", octave=2),
    Note(name="C", octave=3),
    Note(name="F", octave=3),
    Note(name="A", octave=3),
    Note(name="D", octave=4),
]

BASS_STANDARD = [
    Note(name="E", octave=1),
    Note(name="A", octave=1),
    Note(name="D", octave=2),
    Note(name="G", octave=2),
]


def recommend(service, notes=E_STANDARD, **overrides):
    request = RecommendationRequest(
        notes=notes,
        instrument=overrides.pop("instrument", Instrument.guitar),
        feel=overrides.pop("feel", Feel.medium),
        scale_length=overrides.pop("scale_length", 25.5),
        include_alternatives=overrides.pop("include_alternatives", False),
        **overrides,
    )
    return service.recommend(request)


def test_power_mean_matches_arithmetic_mean_when_errors_are_equal():
    assert _power_mean([0.1, 0.1, 0.1, 0.1]) == pytest.approx(0.1)


def test_power_mean_punishes_one_bad_string_more_than_spread_errors():
    concentrated = _power_mean([0.2, 0.0, 0.0, 0.0])
    spread = _power_mean([0.05, 0.05, 0.05, 0.05])

    assert concentrated == pytest.approx(0.1)
    assert concentrated > spread


def test_power_mean_of_no_values_is_zero():
    assert _power_mean([]) == 0.0


def test_medium_e_standard_matches_the_reference_set(recommendation_service):
    response = recommend(recommendation_service)

    option = response.options[0]

    assert response.tuning_name == "Custom tuning"
    assert [string.gauge for string in option.strings] == [
        0.046,
        0.036,
        0.026,
        0.017,
        0.013,
        0.010,
    ]
    assert [string.number for string in option.strings] == [6, 5, 4, 3, 2, 1]
    assert option.total_tension_lb == pytest.approx(103.7, abs=0.3)
    assert option.recommended is True
    assert option.warnings == []


def test_drop_c_needs_heavier_strings_than_e_standard(recommendation_service):
    standard = recommend(recommendation_service).options[0]
    drop_c = recommend(recommendation_service, notes=DROP_C).options[0]

    assert drop_c.strings[0].gauge == pytest.approx(0.058)
    assert drop_c.strings[0].gauge > standard.strings[0].gauge
    assert drop_c.total_tension_lb == pytest.approx(
        standard.total_tension_lb, abs=2.0
    )


def test_longer_scale_uses_thinner_gauges(recommendation_service):
    short = recommend(recommendation_service, scale_length=24.75).options[0]
    long = recommend(recommendation_service, scale_length=27.0).options[0]

    assert all(
        long_string.gauge <= short_string.gauge
        for long_string, short_string in zip(long.strings, short.strings)
    )
    assert any(
        long_string.gauge < short_string.gauge
        for long_string, short_string in zip(long.strings, short.strings)
    )


def test_feel_scales_tension_light_medium_firm(recommendation_service):
    light = recommend(recommendation_service, feel=Feel.light).options[0]
    medium = recommend(recommendation_service, feel=Feel.medium).options[0]
    firm = recommend(recommendation_service, feel=Feel.firm).options[0]

    assert light.total_tension_lb < medium.total_tension_lb < firm.total_tension_lb


def test_returns_all_common_scales_when_no_scale_is_given(recommendation_service):
    request = RecommendationRequest(
        notes=E_STANDARD,
        instrument=Instrument.guitar,
        include_alternatives=True,
    )

    response = recommendation_service.recommend(request)

    assert len(response.options) == len(catalog.COMMON_SCALES[catalog.GUITAR])
    assert sum(option.recommended for option in response.options) == 1


def test_requested_scale_is_first_and_recommended(recommendation_service):
    response = recommend(
        recommendation_service, scale_length=27.0, include_alternatives=True
    )

    assert response.options[0].scale_length == 27.0
    assert response.options[0].recommended is True
    assert all(not option.recommended for option in response.options[1:])
    assert {option.scale_length for option in response.options} == {
        27.0,
        *catalog.COMMON_SCALES[catalog.GUITAR],
    }


def test_includes_closest_ready_made_sets(recommendation_service):
    option = recommend(recommendation_service).options[0]

    closest = option.closest_sets[0]

    assert closest.name == "D'Addario EXL110"
    assert closest.gauges == f"10{EN_DASH}46"
    assert closest.delta_lb == pytest.approx(0.0, abs=0.2)


def test_resolves_tuning_from_database(
    recommendation_service, tuning_repository, make_tuning
):
    tuning_repository.get_by_id.return_value = make_tuning()

    response = recommendation_service.recommend(
        RecommendationRequest(
            tuning_id=TUNING_ID,
            instrument=Instrument.guitar,
            scale_length=25.5,
            include_alternatives=False,
        )
    )

    assert response.tuning_name == "Standard E"
    assert len(response.options[0].strings) == 6


def test_missing_tuning_raises_not_found(recommendation_service, tuning_repository):
    tuning_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        recommendation_service.recommend(
            RecommendationRequest(tuning_id=TUNING_ID)
        )


def test_custom_tuning_name_is_passed_through(recommendation_service):
    response = recommend(recommendation_service, tuning_name="My Drop C")

    assert response.tuning_name == "My Drop C"


def test_unsupported_string_count_is_rejected(recommendation_service):
    five_strings = E_STANDARD[:5]

    with pytest.raises(UnsupportedStringCountError, match="support 6, 7, 8"):
        recommend(recommendation_service, notes=five_strings)


def test_bass_uses_bass_reference_profile(recommendation_service):
    response = recommend(
        recommendation_service,
        notes=BASS_STANDARD,
        instrument=Instrument.bass,
        scale_length=34.0,
    )

    option = response.options[0]

    assert [string.gauge for string in option.strings] == [
        0.105,
        0.085,
        0.065,
        0.045,
    ]
    assert option.total_tension_lb == pytest.approx(173.7, abs=1.5)


def test_warns_when_target_gauge_is_out_of_range(recommendation_service):
    very_low = [
        Note(name="B", octave=0),
        Note(name="E", octave=1),
        Note(name="A", octave=1),
        Note(name="D", octave=2),
        Note(name="G", octave=2),
        Note(name="B", octave=2),
    ]

    option = recommend(
        recommendation_service, notes=very_low, scale_length=24.75
    ).options[0]

    assert any("heavier than the supported" in warning for warning in option.warnings)


def test_recommend_for_user_uses_song_stats(
    recommendation_service, tuning_repository, make_tuning
):
    tuning_repository.get_user_tuning_stats.return_value = [
        UserTuningStatsResponse(
            tuning_id=TUNING_ID,
            tuning_name="Standard E",
            songs=3,
            percent=100,
        )
    ]
    tuning_repository.get_by_id.return_value = make_tuning()

    results = recommendation_service.recommend_for_user(
        USER_ID,
        instrument=Instrument.guitar,
        feel=Feel.medium,
        scale_length=25.5,
        limit=3,
    )

    assert len(results) == 1
    assert results[0].tuning.name == "Standard E"
    assert results[0].recommendation.options[0].scale_length == 25.5


def test_recommend_for_user_without_songs_returns_empty(
    recommendation_service, tuning_repository
):
    tuning_repository.get_user_tuning_stats.return_value = []

    results = recommendation_service.recommend_for_user(
        USER_ID, instrument=Instrument.guitar
    )

    assert results == []
