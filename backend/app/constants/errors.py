"""
Centralized error codes used across the API.

Keeping these in one place ensures clients (mobile / web apps) can rely on
a stable, documented set of machine-readable error codes instead of
parsing human-readable messages.
"""


class ErrorCode:
    VALIDATION_ERROR = "VALIDATION_ERROR"
    USER_BLOCKED = "USER_BLOCKED"
    UNAUTHORIZED = "UNAUTHORIZED"
    FORBIDDEN = "FORBIDDEN"
    DAILY_LIMIT_EXCEEDED = "DAILY_LIMIT_EXCEEDED"
    INVALID_IMAGE = "INVALID_IMAGE"
    AI_SERVICE_ERROR = "AI_SERVICE_ERROR"
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"
    PAYLOAD_TOO_LARGE = "PAYLOAD_TOO_LARGE"
    CONFLICT = "CONFLICT"
    INTERNAL_SERVER_ERROR = "INTERNAL_SERVER_ERROR"
