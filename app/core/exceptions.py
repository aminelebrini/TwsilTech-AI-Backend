from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.core.logging import logger


class SDMSTAWSILTechException(Exception):
    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        headers: dict[str, str] | None = None,
    ):
        self.message = message
        self.status_code = status_code
        self.headers = headers
        super().__init__(self.message)


class ENTITYNotFoundException(SDMSTAWSILTechException):
    def __init__(self, entity_name: str, entity_id: int | str | None = None):
        label = f"{entity_name} {entity_id}" if entity_id is not None else entity_name
        super().__init__(f"{label} not found.", status.HTTP_404_NOT_FOUND)


class BadRequestException(SDMSTAWSILTechException):
    def __init__(self, message: str):
        super().__init__(message, status.HTTP_400_BAD_REQUEST)


class UnauthorizedException(SDMSTAWSILTechException):
    def __init__(self, message: str = "Could not validate credentials."):
        super().__init__(
            message,
            status.HTTP_401_UNAUTHORIZED,
            headers={"WWW-Authenticate": "Bearer"},
        )


class ForbiddenException(SDMSTAWSILTechException):
    def __init__(
        self, message: str = "You do not have permission to access this resource."
    ):
        super().__init__(message, status.HTTP_403_FORBIDDEN)


class ConflictException(SDMSTAWSILTechException):
    def __init__(self, message: str):
        super().__init__(message, status.HTTP_409_CONFLICT)


class ValidationException(SDMSTAWSILTechException):
    def __init__(self, message: str):
        super().__init__(message, status.HTTP_422_UNPROCESSABLE_ENTITY)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(SDMSTAWSILTechException)
    async def sdmstawsiltech_exception_handler(
        request: Request, exc: SDMSTAWSILTechException
    ) -> JSONResponse:
        logger.error("SDMSTAWSILTechException: %s", exc.message)
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
            headers=exc.headers,
        )

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(
        request: Request, exc: IntegrityError
    ) -> JSONResponse:
        logger.error("IntegrityError: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": "Database integrity constraint violated."},
        )
