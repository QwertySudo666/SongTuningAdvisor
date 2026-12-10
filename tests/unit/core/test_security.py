from datetime import timedelta

import jwt
import pytest

from core.config import settings
from core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_round_trip():
    hashed = hash_password("secret123")

    assert hashed != "secret123"
    assert verify_password("secret123", hashed) is True
    assert verify_password("wrong-password", hashed) is False


def test_unreadable_hash_fails_closed():
    # Legacy rows were backfilled with an unusable marker during migration.
    assert verify_password("anything", "!") is False


def test_token_contains_subject_and_timestamps():
    token = create_access_token("00000000-0000-4000-8000-000000000001")

    payload = decode_access_token(token)

    assert payload["sub"] == "00000000-0000-4000-8000-000000000001"
    assert "iat" in payload
    assert "exp" in payload


def test_expired_token_is_rejected():
    token = create_access_token(
        "00000000-0000-4000-8000-000000000001",
        expires_delta=timedelta(seconds=-1),
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_token_without_required_claims_is_rejected():
    token = jwt.encode(
        {"foo": "bar"},
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(jwt.MissingRequiredClaimError):
        decode_access_token(token)


def test_token_signed_with_another_key_is_rejected():
    token = jwt.encode(
        {"sub": "someone", "exp": 9999999999},
        "another-secret-that-is-at-least-32-bytes",
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(token)
