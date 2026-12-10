import uuid
from typing import Annotated

from fastapi import Depends

from errors.forbidden_error import ForbiddenError
from errors.not_found_error import NotFoundError
from models.song import Song
from repositories.db_config import SessionDep
from repositories.song_repository import SongRepository
from schemas.page import Page
from schemas.pagination_params import PaginationParams
from schemas.song_create import SongCreate, SongResponse
from schemas.song_filters import SongFilters
from schemas.song_update import SongUpdate


def to_song_response(db_song: Song) -> SongResponse:
    return SongResponse(
        id=str(db_song.id),
        artist=db_song.artist_id,
        title=db_song.title,
        tuning_id=db_song.tuning_id,
        creator_id=str(db_song.creator_id),
    )


class SongService:
    def __init__(
            self,
            session: SessionDep,
            song_repository: Annotated[SongRepository, Depends(SongRepository)],
    ):
        self.session = session
        self.song_repository = song_repository

    def add_song(self, song: SongCreate, creator_id: str):
        with self.session.begin():
            db_song = Song(
                id=uuid.uuid7().__str__(),
                artist_id=song.artist, #something wrong here
                tuning_id=song.tuning_id,
                creator_id=creator_id,
                title=song.title
            )
            self.song_repository.add_song(db_song, self.session)
        return db_song.id

    def update_song(
            self, song_id: str, user_id: str, song_update: SongUpdate
    ) -> SongResponse:
        with self.session.begin():
            db_song = self.song_repository.get_by_id(self.session, song_id)
            if db_song is None:
                raise NotFoundError("Song", song_id)
            if db_song.creator_id != user_id:
                raise ForbiddenError("You can only update your own songs")

            updates = song_update.model_dump(exclude_unset=True, exclude_none=True)
            if "artist" in updates:
                db_song.artist_id = updates.pop("artist")
            for field, value in updates.items():
                setattr(db_song, field, value)

            return to_song_response(db_song)

    def get_songs(self, filters: SongFilters, pagination_params: PaginationParams) -> Page[SongResponse]:
        db_songs = self.song_repository.get_songs(self.session, filters, pagination_params)
        items = [to_song_response(db_song) for db_song in db_songs.items]
        return Page(
            items=items,
            total=db_songs.total,
            page=db_songs.page,
            size=db_songs.size,
            pages=db_songs.pages,
        )

    def add_song_to_library(
            self, user_id: str, song_id: str
    ):
        with self.session.begin():
            self.song_repository.add_song_to_library(self.session, user_id=user_id, song_id=song_id)
