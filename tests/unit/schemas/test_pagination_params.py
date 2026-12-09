import pytest
from pydantic import ValidationError

from schemas.pagination_params import PaginationParams


def test_defaults():
    params = PaginationParams()

    assert params.page == 0
    assert params.size == 20


@pytest.mark.parametrize("size", [0, 101])
def test_size_bounds(size):
    with pytest.raises(ValidationError):
        PaginationParams(size=size)


def test_page_cannot_be_negative():
    with pytest.raises(ValidationError):
        PaginationParams(page=-1)
