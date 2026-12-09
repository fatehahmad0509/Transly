"""
Custom application exception hierarchy.

Services and repositories raise these exceptions instead of returning
HTTP-specific objects, keeping business logic decoupled from the web
framework. `exceptions.handlers` translates them into the standard API
error response shape.
"""

from typing import Any

from starlette import status

from app.constants.errors import ErrorCode


class AppException(Exception):
    """Base class for all application-level exceptions."""

    status_code: int = status.HTTP_400_BAD_REQUEST
    error_code: str = ErrorCode.INTERNAL_SERVER_ERROR

    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        self.message = message
        self.details = details
        super().__init__(message)


class ValidationException(AppException):
    status_code = 422  # HTTP_422_UNPROCESSABLE_{ENTITY,CONTENT} was renamed in Starlette
    error_code = ErrorCode.VALIDATION_ERROR


class ConflictException(AppException):
    status_code = status.HTTP_409_CONFLICT
    error_code = ErrorCode.CONFLICT


class AuthenticationException(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = ErrorCode.UNAUTHORIZED


class ForbiddenException(AppException):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = ErrorCode.FORBIDDEN


class UsageLimitExceededException(AppException):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    error_code = ErrorCode.DAILY_LIMIT_EXCEEDED


class InvalidImageException(AppException):
    status_code = status.HTTP_400_BAD_REQUEST
    error_code = ErrorCode.INVALID_IMAGE


class AIServiceException(AppException):
    status_code = status.HTTP_502_BAD_GATEWAY
    error_code = ErrorCode.AI_SERVICE_ERROR
