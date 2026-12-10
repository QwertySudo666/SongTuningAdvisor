from typing import Annotated

from fastapi import APIRouter, Depends
from starlette.status import HTTP_201_CREATED

from api.deps import CurrentUser
from schemas.page import Page
from schemas.pagination_params import PaginationParams
from schemas.song_create import SongCreate, SongResponse
from schemas.song_filters import SongFilters
from schemas.song_update import SongUpdate
from services.song_service import SongService

router = APIRouter()


@router.post("/songs", tags=["songs"])
def add_song(
    song: SongCreate,
    current_user: CurrentUser,
    song_service: Annotated[SongService, Depends(SongService)],
):
    return song_service.add_song(song, creator_id=current_user.id)


@router.patch("/songs/{song_id}", tags=["songs"])
def update_song(
    song_id: str,
    song_update: SongUpdate,
    current_user: CurrentUser,
    song_service: Annotated[SongService, Depends(SongService)],
) -> SongResponse:
    return song_service.update_song(song_id, current_user.id, song_update)


@router.post("/songs/search", tags=["songs"])
def get_songs(
    filters: SongFilters,
    pagination_params: PaginationParams,
    song_service: Annotated[SongService, Depends(SongService)],
) -> Page[SongResponse]:
    return song_service.get_songs(filters, pagination_params)


@router.post(
    "/library/songs/{song_id}",
    tags=["library"],
    status_code=HTTP_201_CREATED,
)
def add_song_to_library(
    song_id: str,
    current_user: CurrentUser,
    song_service: Annotated[SongService, Depends(SongService)],
):
    return song_service.add_song_to_library(
        user_id=current_user.id, song_id=song_id
    )
