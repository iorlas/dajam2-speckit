"""Logging configuration with correlation IDs for request tracking.

This module sets up structured logging with correlation IDs to trace requests
across the application. Each request gets a unique correlation ID that appears
in all log messages for that request.
"""

import logging
import sys
import uuid
from contextvars import ContextVar
from typing import Optional

from src.config import settings


# Context variable to store correlation ID for each request
correlation_id_var: ContextVar[Optional[str]] = ContextVar(
    'correlation_id',
    default=None
)


class CorrelationIdFilter(logging.Filter):
    """Add correlation ID to log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Add correlation_id field to log record.

        Args:
            record: Log record to modify

        Returns:
            True (don't filter out the record)
        """
        record.correlation_id = correlation_id_var.get() or "no-correlation-id"
        return True


def setup_logging() -> None:
    """Configure logging for the application.

    Sets up:
    - Log level from config
    - JSON-structured logging format with correlation IDs
    - Console output to stderr
    """
    # Create formatter with correlation ID
    log_format = (
        "%(asctime)s - %(name)s - %(levelname)s - "
        "[%(correlation_id)s] - %(message)s"
    )
    formatter = logging.Formatter(log_format)

    # Setup console handler
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(CorrelationIdFilter())

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(settings.LOG_LEVEL)
    root_logger.addHandler(console_handler)

    # Reduce noise from third-party libraries
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


def get_correlation_id() -> str:
    """Get the current correlation ID.

    Returns:
        Current correlation ID or "no-correlation-id" if not set
    """
    return correlation_id_var.get() or "no-correlation-id"


def set_correlation_id(correlation_id: Optional[str] = None) -> str:
    """Set the correlation ID for the current context.

    Args:
        correlation_id: Correlation ID to set (generates new UUID if None)

    Returns:
        The correlation ID that was set
    """
    if correlation_id is None:
        correlation_id = str(uuid.uuid4())

    correlation_id_var.set(correlation_id)
    return correlation_id


def clear_correlation_id() -> None:
    """Clear the correlation ID for the current context."""
    correlation_id_var.set(None)
