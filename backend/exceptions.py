import logging
from fastapi import HTTPException, status

logger = logging.getLogger(__name__)


class ApplicationException(Exception):
    """Base exception for application."""
    def __init__(self, message: str, code: str = "APP_ERROR", status_code: int = 500):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(self.message)


class ValidationException(ApplicationException):
    """Raised when data validation fails."""
    def __init__(self, message: str, code: str = "VALIDATION_ERROR"):
        super().__init__(message, code, status.HTTP_422_UNPROCESSABLE_ENTITY)


class ResourceNotFoundException(ApplicationException):
    """Raised when a resource is not found."""
    def __init__(self, resource: str, resource_id: any = None):
        message = f"{resource} not found"
        if resource_id:
            message += f" (ID: {resource_id})"
        super().__init__(message, "RESOURCE_NOT_FOUND", status.HTTP_404_NOT_FOUND)


class DatabaseException(ApplicationException):
    """Raised when database operations fail."""
    def __init__(self, message: str = "Database operation failed", code: str = "DB_ERROR"):
        super().__init__(message, code, status.HTTP_500_INTERNAL_SERVER_ERROR)


class TelegramException(ApplicationException):
    """Raised when Telegram API calls fail."""
    def __init__(self, message: str = "Telegram API error", code: str = "TELEGRAM_ERROR"):
        super().__init__(message, code, status.HTTP_503_SERVICE_UNAVAILABLE)


class CircuitBreakerOpenException(TelegramException):
    """Raised when circuit breaker is open."""
    def __init__(self, service: str = "Telegram"):
        message = f"{service} circuit breaker is open. Service temporarily unavailable."
        super().__init__(message, "CIRCUIT_BREAKER_OPEN")


class TimeoutException(ApplicationException):
    """Raised when operation times out."""
    def __init__(self, operation: str, timeout_seconds: int = None):
        message = f"{operation} timed out"
        if timeout_seconds:
            message += f" after {timeout_seconds}s"
        super().__init__(message, "TIMEOUT_ERROR", status.HTTP_504_GATEWAY_TIMEOUT)


class RateLimitException(ApplicationException):
    """Raised when rate limit is exceeded."""
    def __init__(self, retry_after: int = None):
        message = "Rate limit exceeded"
        if retry_after:
            message += f". Retry after {retry_after}s"
        super().__init__(message, "RATE_LIMIT_EXCEEDED", status.HTTP_429_TOO_MANY_REQUESTS)


class AuthenticationException(ApplicationException):
    """Raised when authentication fails."""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, "AUTH_ERROR", status.HTTP_401_UNAUTHORIZED)


class AuthorizationException(ApplicationException):
    """Raised when user lacks permissions."""
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message, "AUTHZ_ERROR", status.HTTP_403_FORBIDDEN)


def to_http_exception(exc: ApplicationException) -> HTTPException:
    """Convert ApplicationException to HTTPException."""
    return HTTPException(
        status_code=exc.status_code,
        detail={
            "code": exc.code,
            "message": exc.message,
        },
    )
