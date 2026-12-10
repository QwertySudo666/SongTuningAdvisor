from datetime import timedelta

import jwt
import pytest
from fastapi import HTTPException

from api.deps import get_current_active_user, get_current_user
from core.config import settings
from core.security import create_access_token


def test_get_current_user_returns_authenticated_user(session, make_user):
    user = make_user()
    session.get.return_value = user
    token = create_access_token(user.id)

    result = get_current_user(session=session, token=token)

    assert result is user
    session.get.assert_called_once()


@pytest.mark.parametrize("token", ["not-a-token", ""])
def test_get_current_user_rejects_invalid_token(session, token):
    with pytest.raises(HTTPException) as exc_info:
        get_current_user(session=session, token=token)

    assert exc_info.value.status_code == 401
    assert exc_info.value.headers == {"WWW-Authenticate": "Bearer"}


def test_get_current_user_rejects_expired_token(session):
    token = create_access_token("someone", expires_delta=timedelta(seconds=-1))

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(session=session, token=token)

    assert exc_info.value.status_code == 401


def test_get_current_user_rejects_deleted_user(session):
    session.get.return_value = None
    token = create_access_token("missing-user")

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(session=session, token=token)

    assert exc_info.value.status_code == 401


def test_get_current_user_rejects_token_without_subject(session):
    token = jwt.encode(
        {"exp": 9999999999},
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(session=session, token=token)

    assert exc_info.value.status_code == 401


def test_get_current_active_user_returns_active_user(make_user):
    user = make_user()

    assert get_current_active_user(current_user=user) is user


def test_get_current_active_user_rejects_inactive_user(make_user):
    with pytest.raises(HTTPException) as exc_info:
        get_current_active_user(current_user=make_user(is_active=False))

    assert exc_info.value.status_code == 403
