from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from errors.forbidden_error import ForbiddenError
from errors.invalid_credentials_error import InvalidCredentialsError
from errors.not_found_error import NotFoundError
from errors.tuning_already_exists_error import TuningAlreadyExistsError
from errors.unsupported_string_count_error import UnsupportedStringCountError
from errors.user_already_exists_error import UserAlreadyExistsError


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(UserAlreadyExistsError)
    async def user_already_exists_handler(
        request: Request, exc: UserAlreadyExistsError
    ):
        return JSONResponse(
            status_code=409,
            content={
                "error": "CONFLICT",
                "detail": exc.detail,
            },
        )

    @app.exception_handler(TuningAlreadyExistsError)
    async def tuning_already_exists_handler(
        request: Request, exc: TuningAlreadyExistsError
    ):
        return JSONResponse(
            status_code=409,
            content={
                "error": "CONFLICT",
                "detail": exc.detail,
            },
        )

    @app.exception_handler(InvalidCredentialsError)
    async def invalid_credentials_handler(
        request: Request, exc: InvalidCredentialsError
    ):
        return JSONResponse(
            status_code=401,
            content={
                "error": "UNAUTHORIZED",
                "detail": exc.detail,
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    @app.exception_handler(NotFoundError)
    async def not_found_handler(request: Request, exc: NotFoundError):
        return JSONResponse(
            status_code=404,
            content={
                "error": "NOT_FOUND",
                "detail": exc.detail,
            },
        )

    @app.exception_handler(ForbiddenError)
    async def forbidden_handler(request: Request, exc: ForbiddenError):
        return JSONResponse(
            status_code=403,
            content={
                "error": "FORBIDDEN",
                "detail": exc.detail,
            },
        )

    @app.exception_handler(UnsupportedStringCountError)
    async def unsupported_string_count_handler(
        request: Request, exc: UnsupportedStringCountError
    ):
        return JSONResponse(
            status_code=422,
            content={
                "error": "UNPROCESSABLE_ENTITY",
                "detail": exc.detail,
            },
        )
