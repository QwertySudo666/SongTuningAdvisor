from typing import Annotated

from fastapi import APIRouter, Depends

from api.deps import CurrentUser
from schemas.tuning import TuningCreate, TuningResponse
from schemas.tuning_update import TuningUpdate
from services.tuning_service import TuningService

router = APIRouter()


@router.post("/tunings", tags=["tunings"])
def add_tuning(
    tuning: TuningCreate,
    current_user: CurrentUser,
    tuning_service: Annotated[TuningService, Depends(TuningService)],
):
    return tuning_service.add_tuning(tuning, creator_id=current_user.id)


@router.patch("/tunings/{tuning_id}", tags=["tunings"])
def update_tuning(
    tuning_id: str,
    tuning_update: TuningUpdate,
    current_user: CurrentUser,
    tuning_service: Annotated[TuningService, Depends(TuningService)],
) -> TuningResponse:
    return tuning_service.update_tuning(tuning_id, current_user.id, tuning_update)


@router.get("/tunings", tags=["tunings"])
def get_tunings(tuning_service: Annotated[TuningService, Depends(TuningService)]):
    return tuning_service.get_tunings()


@router.get("/tunings/stats", tags=["tunings"])
def get_stats(
    current_user: CurrentUser,
    tuning_service: Annotated[TuningService, Depends(TuningService)],
):
    return tuning_service.get_stats(current_user.id)
