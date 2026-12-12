import uuid

import pytest
from sqlalchemy.exc import IntegrityError

from errors.forbidden_error import ForbiddenError
from errors.not_found_error import NotFoundError
from errors.tuning_already_exists_error import TuningAlreadyExistsError
from models.tuning import Tuning
from schemas.note import Note
from schemas.stats import UserTuningStatsResponse
from schemas.tuning import TuningCreate
from schemas.tuning_update import TuningUpdate

USER_ID = "00000000-0000-4000-8000-000000000001"
OTHER_USER_ID = "00000000-0000-4000-8000-000000000002"
TUNING_ID = "10000000-0000-4000-8000-000000000001"
OTHER_TUNING_ID = "10000000-0000-4000-8000-000000000002"

VALID_NOTES = [
    Note(name="E", octave=2),
    Note(name="A", octave=2),
    Note(name="D", octave=3),
    Note(name="G", octave=3),
    Note(name="B", octave=3),
    Note(name="E", octave=4),
]


def test_update_tuning_renames_own_tuning(
    tuning_service, tuning_repository, make_tuning
):
    db_tuning = make_tuning(name="Old name")
    tuning_repository.get_by_id.return_value = db_tuning

    response = tuning_service.update_tuning(
        TUNING_ID, USER_ID, TuningUpdate(name="Drop D")
    )

    assert response.name == "Drop D"
    assert db_tuning.name == "Drop D"
    tuning_repository.get_by_id.assert_called_once()


def test_update_tuning_replaces_notes_as_json(
    tuning_service, tuning_repository, make_tuning
):
    db_tuning = make_tuning()
    tuning_repository.get_by_id.return_value = db_tuning

    tuning_service.update_tuning(
        TUNING_ID, USER_ID, TuningUpdate(notes=VALID_NOTES)
    )

    assert db_tuning.notes == [note.model_dump(mode="json") for note in VALID_NOTES]


def test_update_tuning_raises_not_found(tuning_service, tuning_repository):
    tuning_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError, match=f"Tuning with id '{TUNING_ID}'"):
        tuning_service.update_tuning(TUNING_ID, USER_ID, TuningUpdate(name="Drop D"))


def test_update_tuning_rejects_non_creator(
    tuning_service, tuning_repository, make_tuning
):
    db_tuning = make_tuning(creator_id=OTHER_USER_ID, name="Old name")
    tuning_repository.get_by_id.return_value = db_tuning

    with pytest.raises(ForbiddenError):
        tuning_service.update_tuning(TUNING_ID, USER_ID, TuningUpdate(name="Hijacked"))

    assert db_tuning.name == "Old name"


def test_update_tuning_duplicate_name_raises_conflict(
    tuning_service, tuning_repository, session, make_tuning
):
    db_tuning = make_tuning(name="Old name")
    tuning_repository.get_by_id.return_value = db_tuning
    session.begin.return_value.__exit__.side_effect = IntegrityError(
        "UPDATE", {}, Exception("duplicate")
    )

    with pytest.raises(TuningAlreadyExistsError):
        tuning_service.update_tuning(
            TUNING_ID, USER_ID, TuningUpdate(name="Standard E")
        )


def test_add_tuning_persists_and_returns_response(
    tuning_service, tuning_repository, monkeypatch
):
    generated = uuid.UUID("30000000-0000-4000-8000-000000000001")
    monkeypatch.setattr("services.tuning_service.uuid.uuid7", lambda: generated)

    response = tuning_service.add_tuning(
        TuningCreate(name="Standard E", notes=VALID_NOTES),
        creator_id=USER_ID,
    )

    assert response.id == str(generated)
    saved = tuning_repository.save.call_args.args[0]
    assert isinstance(saved, Tuning)
    assert saved.creator_id == USER_ID
    assert saved.name == "Standard E"
    assert saved.notes == [note.model_dump(mode="json") for note in VALID_NOTES]


def test_add_tuning_duplicate_name_raises_conflict(
    tuning_service, tuning_repository, session
):
    session.begin.return_value.__exit__.side_effect = IntegrityError(
        "INSERT", {}, Exception("duplicate")
    )

    with pytest.raises(TuningAlreadyExistsError):
        tuning_service.add_tuning(
            TuningCreate(name="Standard E", notes=VALID_NOTES),
            creator_id=USER_ID,
        )


def test_get_tunings_maps_rows(tuning_service, tuning_repository, make_tuning):
    tuning_repository.fetch_all.return_value = [
        make_tuning(),
        make_tuning(id=OTHER_TUNING_ID, name="Drop D"),
    ]

    result = tuning_service.get_tunings()

    assert [tuning.name for tuning in result] == ["Standard E", "Drop D"]
    assert result[0].notes == VALID_NOTES


def test_get_stats_delegates_to_repository(tuning_service, tuning_repository, session):
    expected = [
        UserTuningStatsResponse(
            tuning_id=TUNING_ID,
            tuning_name="Standard E",
            songs=3,
            percent=100,
        )
    ]
    tuning_repository.get_user_tuning_stats.return_value = expected

    result = tuning_service.get_stats(USER_ID)

    assert result == expected
    tuning_repository.get_user_tuning_stats.assert_called_once_with(session, USER_ID)
