import pytest

from repositories.song_repository import SongRepository
from schemas.pagination_params import PaginationParams
from schemas.song_filters import SongFilters

USER_ID = "00000000-0000-4000-8000-000000000001"
OTHER_USER_ID = "00000000-0000-4000-8000-000000000002"
TUNING_ID = "10000000-0000-4000-8000-000000000001"


@pytest.fixture
def repository() -> SongRepository:
    return SongRepository()


def test_join_clause_is_empty_without_a_user_filter(repository):
    assert repository.build_join_clause(SongFilters()) == ""


def test_join_clause_added_for_user_filter(repository):
    clause = repository.build_join_clause(SongFilters(user_id=USER_ID))

    assert clause == "JOIN user_songs ON user_songs.song_id = songs.id"


def test_where_clause_is_empty_without_filters(repository):
    assert repository.build_where_clause(SongFilters()) == ("", {})


def test_where_clause_filters_by_user(repository):
    where, params = repository.build_where_clause(SongFilters(user_id=USER_ID))

    assert where == "WHERE user_songs.user_id = :user_id"
    assert params == {"user_id": USER_ID}


def test_where_clause_excludes_songs_already_in_library(repository):
    where, params = repository.build_where_clause(
        SongFilters(exclude_user_id=OTHER_USER_ID)
    )

    assert where.startswith("WHERE NOT EXISTS")
    assert params == {"exclude_user_id": OTHER_USER_ID}


def test_where_clause_filters_by_tuning(repository):
    where, params = repository.build_where_clause(SongFilters(tuning_id=TUNING_ID))

    assert where == "WHERE songs.tuning_id = :tuning_id"
    assert params == {"tuning_id": TUNING_ID}


def test_where_clause_title_uses_case_insensitive_like(repository):
    where, params = repository.build_where_clause(SongFilters(title="puppets"))

    assert where == "WHERE songs.title ILIKE :title"
    assert params == {"title": "%puppets%"}


def test_where_clause_combines_conditions_with_and(repository):
    where, params = repository.build_where_clause(
        SongFilters(user_id=USER_ID, tuning_id=TUNING_ID, title="one")
    )

    assert where == (
        "WHERE user_songs.user_id = :user_id "
        "AND songs.tuning_id = :tuning_id "
        "AND songs.title ILIKE :title"
    )
    assert params == {"user_id": USER_ID, "tuning_id": TUNING_ID, "title": "%one%"}


@pytest.mark.xfail(
    strict=True,
    reason="artist is accepted by SongFilters but never applied in build_where_clause",
)
def test_where_clause_filters_by_artist(repository):
    where, params = repository.build_where_clause(SongFilters(artist="Metallica"))

    assert where == "WHERE songs.artist_id ILIKE :artist"
    assert params == {"artist": "%Metallica%"}


@pytest.mark.parametrize(
    ("page", "size", "offset"),
    [(0, 20, 0), (1, 20, 20), (2, 10, 20)],
)
def test_pagination_translates_page_to_offset(repository, page, size, offset):
    clauses, params = repository.build_pagination(
        PaginationParams(page=page, size=size)
    )

    assert clauses == "ORDER BY title DESC LIMIT :limit OFFSET :offset"
    assert params == {"limit": size, "offset": offset}
