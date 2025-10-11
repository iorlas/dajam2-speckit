"""FastAPI application entry point for Fuel Tracker MVP."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.config import settings
from src.utils.logging import setup_logging, set_correlation_id, clear_correlation_id
from src.api import api_router
from src.api.errors import (
    APIException,
    api_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler,
)

# Setup logging
setup_logging()

# Create FastAPI app
app = FastAPI(
    title="Fuel Tracker API",
    description="API for tracking fuel consumption and costs",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Middleware to add correlation ID to each request
@app.middleware("http")
async def correlation_id_middleware(request: Request, call_next):
    """Add correlation ID to each request for tracing."""
    # Get correlation ID from header or generate new one
    correlation_id = request.headers.get("X-Correlation-ID")
    set_correlation_id(correlation_id)

    try:
        response = await call_next(request)
        # Add correlation ID to response headers
        response.headers["X-Correlation-ID"] = correlation_id or "no-correlation-id"
        return response
    finally:
        clear_correlation_id()


# Register exception handlers
app.add_exception_handler(APIException, api_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Include API router with versioned routes
app.include_router(api_router)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "fuel-tracker-backend"}


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Fuel Tracker API",
        "docs": "/docs",
        "health": "/health",
    }
