import uuid
from typing import Annotated

from fastapi import Depends
from sqlalchemy.exc import IntegrityError

from core.security import create_access_token, hash_password, verify_password
from errors.forbidden_error import ForbiddenError
from errors.invalid_credentials_error import InvalidCredentialsError
from errors.user_already_exists_error import UserAlreadyExistsError
from models.user import User
from repositories.db_config import SessionDep
from repositories.user_repository import UserRepository
from schemas.user import Token, UserRegister, UserResponse


class AuthService:
    def __init__(
        self,
        session: SessionDep,
        user_repository: Annotated[UserRepository, Depends(UserRepository)],
    ):
        self.session = session
        self.user_repository = user_repository

    def register(self, data: UserRegister) -> UserResponse:
        user = User(
            id=str(uuid.uuid7()),
            email=data.email,
            hashed_password=hash_password(data.password),
            name=data.name,
        )
        response = UserResponse.model_validate(user)

        try:
            with self.session.begin():
                # The check must run inside the transaction: a SELECT would
                # otherwise autobegin one and make session.begin() fail.
                if self.user_repository.get_by_email(data.email) is not None:
                    raise UserAlreadyExistsError(data.email)
                self.user_repository.add(user)
        except IntegrityError as exc:
            # Unique constraint is the final authority if two registrations race.
            raise UserAlreadyExistsError(data.email) from exc

        return response

    def authenticate(self, email: str, password: str) -> User:
        user = self.user_repository.get_by_email(email.strip().lower())
        if user is None or not verify_password(password, user.hashed_password):
            # Same error for "unknown email" and "wrong password" on purpose.
            raise InvalidCredentialsError()
        if not user.is_active:
            raise ForbiddenError("Account is inactive")
        return user

    def login(self, email: str, password: str) -> Token:
        user = self.authenticate(email, password)
        return Token(access_token=create_access_token(user.id))
