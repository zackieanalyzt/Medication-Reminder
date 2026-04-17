import logging
import json
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from exceptions import ApplicationException, DatabaseException

logger = logging.getLogger(__name__)


async def application_exception_handler(request: Request, exc: ApplicationException):
    """Handle custom application exceptions."""
    logger.error(
        f"Application error: {exc.code} - {exc.message}",
        extra={"path": request.url.path, "method": request.method},
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "path": request.url.path,
            }
        },
    )


async def validation_exception_handler(request: Request, exc: Exception):
    """Handle validation exceptions."""
    logger.warning(f"Validation error: {str(exc)}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": str(exc),
                "path": request.url.path,
            }
        },
    )


async def generic_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions."""
    logger.exception(
        f"Unexpected error: {str(exc)}",
        extra={"path": request.url.path, "method": request.method},
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred",
                "path": request.url.path,
            }
        },
    )


def register_error_handlers(app: FastAPI):
    """Register error handlers with FastAPI app."""
    app.add_exception_handler(ApplicationException, application_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)
