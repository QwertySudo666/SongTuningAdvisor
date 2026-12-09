import math
from typing import Any

from certifi import where
from sqlmodel import Session

from models.song import Song
from models.user_songs import UserSongs
from schemas.page import Page
from schemas.pagination_params import PaginationParams
from schemas.song_filters import SongFilters
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert


class SongRepository:

    def add_song(self, song: Song, session: Session):
        session.add(song)

    def get_by_id(self, session: Session, song_id: str) -> Song | None:
        return session.get(Song, song_id)

    def get_songs(
            self,
            session: Session,
            filters: SongFilters,
            pagination_params: PaginationParams,
    ) -> Page[Song]:
        join_sql = self.build_join_clause(filters)
        where_sql, where_params = self.build_where_clause(filters)
        pagination_sql, pagination_params_dict = self.build_pagination(
            pagination_params
        )

        count_sql = " ".join(
            part
            for part in [
                "SELECT COUNT(songs.id) FROM songs",
                join_sql,
                where_sql,
            ] if part
        )
        total = session.connection().execute(text(count_sql), where_params).scalar_one()
        page = pagination_params.page
        size = pagination_params.size
        pages = math.ceil(total / pagination_params.size)
        page = Page(
            items=[],
            total=total,
            page=page,
            size=size,
            pages=pages,
        )
        if total == 0:
            return page

        sql = " ".join(
            part
            for part in [
                "SELECT songs.* FROM songs",
                join_sql,
                where_sql,
                pagination_sql,
            ]
            if part
        )
        params = {**where_params, **pagination_params_dict}

        rows = session.connection().execute(text(sql), params).mappings().all()
        page.items += [Song.model_validate(row) for row in rows]
        return page

    def add_song_to_library(
            self, session: Session, user_id: str, song_id: str
    ) -> None:
        stmt = (
            insert(UserSongs)
            .values(user_id=user_id, song_id=song_id)
            .on_conflict_do_nothing(index_elements=["user_id", "song_id"])
        )
        session.connection().execute(stmt)

    def build_join_clause(self, filters: SongFilters) -> str:
        if filters.user_id is not None:
            return "JOIN user_songs ON user_songs.song_id = songs.id"
        return ""

    def build_where_clause(
            self, filters: SongFilters
    ) -> tuple[str, dict[str, object]]:
        conditions: list[str] = []
        params: dict[str, object] = {}

        if filters.user_id is not None:
            conditions.append("user_songs.user_id = :user_id")
            params["user_id"] = filters.user_id

        if filters.exclude_user_id is not None:
            conditions.append(
                """
                NOT EXISTS (
                    SELECT 1
                    FROM user_songs
                    WHERE user_songs.song_id = songs.id
                      AND user_songs.user_id = :exclude_user_id
                )
                """.strip()
            )
            params["exclude_user_id"] = filters.exclude_user_id

        if filters.tuning_id is not None:
            conditions.append("songs.tuning_id = :tuning_id")
            params["tuning_id"] = filters.tuning_id

        if filters.title is not None:
            conditions.append("songs.title ILIKE :title")
            params["title"] = f"%{filters.title}%"

        if not conditions:
            return "", params

        return "WHERE " + " AND ".join(conditions), params

    def build_pagination(
            self, pagination_params: PaginationParams
    ) -> tuple[str, dict[str, int]]:
        clauses: list[str] = []
        params: dict[str, int] = {}

        clauses.append("ORDER BY title DESC")

        if pagination_params.size is not None:
            clauses.append("LIMIT :limit")
            params["limit"] = pagination_params.size

        if pagination_params.page is not None:
            clauses.append("OFFSET :offset")
            params["offset"] = pagination_params.page

        return " ".join(clauses), params
