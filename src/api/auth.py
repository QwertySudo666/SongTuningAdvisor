from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from api.deps import CurrentUser
from schemas.user import Token, UserRegister, UserResponse
from services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: UserRegister,
    auth_service: Annotated[AuthService, Depends(AuthService)],
) -> UserResponse:
    return auth_service.register(data)


@router.post("/login", response_model=Token)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    auth_service: Annotated[AuthService, Depends(AuthService)],
) -> Token:
    # OAuth2's form uses "username"; we treat it as the email address.
    return auth_service.login(form.username, form.password)


# TODO(auth): implement POST /auth/logout. Logout is currently frontend-only:
# the client deletes its token, but the JWT stays valid until it expires.
# Server-side logout needs revocation, e.g. a refresh-token rotation flow or a
# denylist keyed by the token's "jti" claim.


@router.get("/me", response_model=UserResponse)
def read_current_user(current_user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(current_user)
