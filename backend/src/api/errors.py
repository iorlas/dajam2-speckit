"""Error handling middleware and exception handlers.

This module provides consistent error responses across the API.
All exceptions are caught and formatted into a standard error response.
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from typing import Any, Dict
import logging

logger = logging.getLogger(__name__)


class APIException(Exception):
    """Base exception for API errors.

    Use this for custom business logic exceptions.

    Example:
        raise APIException(
            status_code=400,
            detail="Odometer reading cannot be less than previous reading",
            error_code="INVALID_ODOMETER"
        )
    """

    def __init__(
        self,
        status_code: int,
        detail: str,
        error_code: str = "API_ERROR"
    ):
        self.status_code = status_code
        self.detail = detail
        self.error_code = error_code
        super().__init__(detail)


def create_error_response(
    status_code: int,
    detail: str,
    error_code: str = "ERROR",
    errors: list[Dict[str, Any]] | None = None
) -> Dict[str, Any]:
    """Create a standardized error response.

    Args:
        status_code: HTTP status code
        detail: Human-readable error message
        error_code: Machine-readable error code
        errors: Optional list of field-level errors (for validation)

    Returns:
        Error response dictionary
    """
    response = {
        "error": {
            "code": error_code,
            "message": detail,
            "status": status_code,
        }
    }

    if errors:
        response["error"]["errors"] = errors

    return response


async def api_exception_handler(request: Request, exc: APIException) -> JSONResponse:
    """Handle custom API exceptions.

    Args:
        request: FastAPI request
        exc: Custom API exception

    Returns:
        JSON error response
    """
    logger.warning(
        f"API Exception: {exc.error_code} - {exc.detail}",
        extra={"path": request.url.path, "method": request.method}
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=create_error_response(
            status_code=exc.status_code,
            detail=exc.detail,
            error_code=exc.error_code
        )
    )


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException
) -> JSONResponse:
    """Handle HTTP exceptions from FastAPI/Starlette.

    Args:
        request: FastAPI request
        exc: HTTP exception

    Returns:
        JSON error response
    """
    logger.warning(
        f"HTTP Exception: {exc.status_code} - {exc.detail}",
        extra={"path": request.url.path, "method": request.method}
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=create_error_response(
            status_code=exc.status_code,
            detail=str(exc.detail),
            error_code=f"HTTP_{exc.status_code}"
        )
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    """Handle Pydantic validation errors.

    Args:
        request: FastAPI request
        exc: Validation error from Pydantic

    Returns:
        JSON error response with field-level errors
    """
    # Extract field-level errors from Pydantic validation
    errors = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"] if loc != "body")
        errors.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"]
        })

    logger.warning(
        f"Validation Error: {len(errors)} field(s) failed validation",
        extra={
            "path": request.url.path,
            "method": request.method,
            "errors": errors
        }
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=create_error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Validation failed for one or more fields",
            error_code="VALIDATION_ERROR",
            errors=errors
        )
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions.

    Args:
        request: FastAPI request
        exc: Unexpected exception

    Returns:
        JSON error response (500 Internal Server Error)
    """
    logger.error(
        f"Unexpected error: {exc.__class__.__name__}: {str(exc)}",
        extra={"path": request.url.path, "method": request.method},
        exc_info=True
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=create_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred. Please try again later.",
            error_code="INTERNAL_SERVER_ERROR"
        )
    )
