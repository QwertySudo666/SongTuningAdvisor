from typing import Annotated

from fastapi import APIRouter, Depends, Query

from api.deps import CurrentUser
from schemas.recommendation import (
    Feel,
    Instrument,
    RecommendationRequest,
    RecommendationResponse,
    TuningRecommendation,
)
from services.recommendation_service import RecommendationService

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.post("", response_model=RecommendationResponse)
def create_recommendation(
    request: RecommendationRequest,
    recommendation_service: Annotated[
        RecommendationService, Depends(RecommendationService)
    ],
) -> RecommendationResponse:
    return recommendation_service.recommend(request)


@router.get("/for-me", response_model=list[TuningRecommendation])
def recommendations_for_user(
    current_user: CurrentUser,
    recommendation_service: Annotated[
        RecommendationService, Depends(RecommendationService)
    ],
    instrument: Instrument = Instrument.guitar,
    feel: Feel = Feel.medium,
    scale_length: Annotated[float | None, Query(gt=15, lt=40)] = None,
    limit: Annotated[int, Query(ge=1, le=10)] = 3,
) -> list[TuningRecommendation]:
    return recommendation_service.recommend_for_user(
        current_user.id,
        instrument=instrument,
        feel=feel,
        scale_length=scale_length,
        limit=limit,
    )
