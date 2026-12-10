from collections.abc import Iterator
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from core.security import decode_access_token
from models.user import User
from repositories.db_config import engine

# The path must match the login endpoint so Swagger's "Authorize" button works.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_auth_session() -> Iterator[Session]:
    """Session for the identity lookup only.

    Keeping it separate from ``SessionDep`` matters: ``session.get()`` below
    autobegins a transaction, and services open their own ``with session.begin()``
    block on the request session. Sharing one session would make that fail.
    """
    with Session(engine) as session:
        yield session


AuthSessionDep = Annotated[Session, Depends(get_auth_session)]


def credentials_exception() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    session: AuthSessionDep,
    token: Annotated[str, Depends(oauth2_scheme)],
) -> User:
    try:
        payload = decode_access_token(token)
    except jwt.InvalidTokenError as exc:
        raise credentials_exception() from exc

    user_id = payload.get("sub")
    if not user_id:
        raise credentials_exception()

    user = session.get(User, user_id)
    if user is None:
        raise credentials_exception()
    return user


def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )
    return current_user


# Reusable dependency alias for routers.
CurrentUser = Annotated[User, Depends(get_current_active_user)]
