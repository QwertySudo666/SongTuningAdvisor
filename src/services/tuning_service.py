import uuid
from typing import Annotated

from fastapi import Depends
from sqlalchemy.exc import IntegrityError

from errors.forbidden_error import ForbiddenError
from errors.not_found_error import NotFoundError
from errors.tuning_already_exists_error import TuningAlreadyExistsError
from models.tuning import Tuning
from repositories.db_config import SessionDep
from repositories.tuning_repository import TuningRepository
from schemas.note import Note
from schemas.tuning import TuningCreate, TuningResponse
from schemas.tuning_update import TuningUpdate


def to_tuning_response(db_tuning: Tuning) -> TuningResponse:
    return TuningResponse(
        id=str(db_tuning.id),
        creator_id=str(db_tuning.creator_id),
        name=db_tuning.name,
        notes=[Note(**note) for note in db_tuning.notes],
    )


class TuningService:
    def __init__(
            self,
            session: SessionDep,
            tuning_repository: Annotated[TuningRepository, Depends(TuningRepository)],
    ):
        self.session = session
        self.tuning_repository = tuning_repository

    def add_tuning(self, tuning: TuningCreate, creator_id: str) -> TuningResponse:
        notes_for_db = [note.model_dump(mode="json") for note in tuning.notes]
        db_tuning = Tuning(
            id=str(uuid.uuid7()),
            creator_id=creator_id,
            name=tuning.name,
            notes=notes_for_db,
        )

        try:
            with self.session.begin():
                self.tuning_repository.save(db_tuning, self.session)
        except IntegrityError as e:
            raise TuningAlreadyExistsError(tuning.name) from e

        return to_tuning_response(db_tuning)

    def update_tuning(
            self, tuning_id: str, user_id: str, tuning_update: TuningUpdate
    ) -> TuningResponse:
        updates = tuning_update.model_dump(exclude_unset=True, exclude_none=True)
        if "notes" in updates:
            updates["notes"] = [note.model_dump(mode="json") for note in tuning_update.notes]

        tuning_name = updates.get("name")

        try:
            with self.session.begin():
                db_tuning = self.tuning_repository.get_by_id(self.session, tuning_id)
                if db_tuning is None:
                    raise NotFoundError("Tuning", tuning_id)
                if db_tuning.creator_id != user_id:
                    raise ForbiddenError("You can only edit tunings you created")

                for field, value in updates.items():
                    setattr(db_tuning, field, value)

                tuning_name = db_tuning.name
                return to_tuning_response(db_tuning)
        except IntegrityError as e:
            raise TuningAlreadyExistsError(tuning_name) from e

    def get_tunings(self) -> list[TuningResponse]:
        db_tunings = self.tuning_repository.fetch_all(self.session)
        response_tunings = [to_tuning_response(db_tuning) for db_tuning in db_tunings]
        return response_tunings

    def get_stats(self, user_id):
        return self.tuning_repository.get_user_tuning_stats(self.session, user_id)
