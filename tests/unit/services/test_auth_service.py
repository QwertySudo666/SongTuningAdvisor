import uuid

import pytest
from sqlalchemy.exc import IntegrityError

from core.security import decode_access_token
from errors.forbidden_error import ForbiddenError
from errors.invalid_credentials_error import InvalidCredentialsError
from errors.user_already_exists_error import UserAlreadyExistsError
from models.user import User
from schemas.user import UserRegister

EMAIL = "alex@example.com"
PASSWORD = "password123"


def test_register_persists_hashed_password_and_returns_response(
    auth_service, user_repository, session, monkeypatch
):
    generated = uuid.UUID("30000000-0000-4000-8000-000000000001")
    monkeypatch.setattr("services.auth_service.uuid.uuid7", lambda: generated)
    user_repository.get_by_email.return_value = None

    response = auth_service.register(
        UserRegister(email="Alex@Example.com", password=PASSWORD, name="Alex")
    )

    assert response.id == str(generated)
    assert response.email == EMAIL
    assert response.name == "Alex"

    saved = user_repository.add.call_args.args[0]
    assert isinstance(saved, User)
    assert saved.email == EMAIL
    assert saved.hashed_password != PASSWORD
    session.begin.assert_called_once()


def test_register_rejects_duplicate_email(auth_service, user_repository, make_user):
    user_repository.get_by_email.return_value = make_user()

    with pytest.raises(UserAlreadyExistsError, match=EMAIL):
        auth_service.register(UserRegister(email=EMAIL, password=PASSWORD))

    user_repository.add.assert_not_called()


def test_register_maps_unique_violation_to_conflict(
    auth_service, user_repository, session
):
    user_repository.get_by_email.return_value = None
    session.begin.return_value.__exit__.side_effect = IntegrityError(
        "INSERT", {}, Exception("duplicate")
    )

    with pytest.raises(UserAlreadyExistsError):
        auth_service.register(UserRegister(email=EMAIL, password=PASSWORD))


def test_login_returns_token_for_valid_credentials(
    auth_service, user_repository, make_user, monkeypatch
):
    user = make_user()
    user_repository.get_by_email.return_value = user
    monkeypatch.setattr(
        "services.auth_service.verify_password", lambda plain, hashed: True
    )

    token = auth_service.login("Alex@Example.com", PASSWORD)

    payload = decode_access_token(token.access_token)
    assert payload["sub"] == user.id
    assert token.token_type == "bearer"
    user_repository.get_by_email.assert_called_once_with(EMAIL)


def test_login_rejects_unknown_email(auth_service, user_repository):
    user_repository.get_by_email.return_value = None

    with pytest.raises(InvalidCredentialsError):
        auth_service.login(EMAIL, PASSWORD)


def test_login_rejects_wrong_password(
    auth_service, user_repository, make_user, monkeypatch
):
    user_repository.get_by_email.return_value = make_user()
    monkeypatch.setattr(
        "services.auth_service.verify_password", lambda plain, hashed: False
    )

    with pytest.raises(InvalidCredentialsError):
        auth_service.login(EMAIL, PASSWORD)


def test_login_rejects_inactive_user(
    auth_service, user_repository, make_user, monkeypatch
):
    user_repository.get_by_email.return_value = make_user(is_active=False)
    monkeypatch.setattr(
        "services.auth_service.verify_password", lambda plain, hashed: True
    )

    with pytest.raises(ForbiddenError, match="inactive"):
        auth_service.login(EMAIL, PASSWORD)
