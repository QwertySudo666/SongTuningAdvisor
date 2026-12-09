from typing import Annotated

from fastapi import APIRouter, Depends, Query

from schemas.tuning import TuningBase, TuningCreate, TuningResponse
from schemas.tuning_update import TuningUpdate
from services import tuning_service
from services.tuning_service import TuningService

router = APIRouter()


@router.post("/tunings/", tags=["tunings"])
def add_tuning(
        tuning: TuningCreate,
        tuning_service: Annotated[TuningService, Depends(TuningService)],
):
    return tuning_service.add_tuning(tuning)


@router.patch("/tunings/{tuning_id}", tags=["tunings"])
def update_tuning(
        tuning_id: str,
        tuning_update: TuningUpdate,
        user_id: Annotated[str, Query()],
        tuning_service: Annotated[TuningService, Depends(TuningService)],
) -> TuningResponse:
    return tuning_service.update_tuning(tuning_id, user_id, tuning_update)


@router.get("/tunings/", tags=["tunings"])
def get_tunings(tuning_service: Annotated[TuningService, Depends(TuningService)]):
    return tuning_service.get_tunings()


@router.get("/tunings/stats", tags=["tunings"])
def get_stats(
        tuning_service: Annotated[TuningService, Depends(TuningService)],
        user_id: Annotated[str, Query()],
):
    return tuning_service.get_stats(user_id)
