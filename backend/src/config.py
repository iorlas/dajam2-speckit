"""Environment configuration for the application.

This module loads configuration from environment variables with sensible defaults.
All settings are loaded at application startup.
"""

import os
from typing import Optional


class Settings:
    """Application settings loaded from environment variables."""

    # Database configuration
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./fueltracker.db"
    )

    # Session configuration
    SESSION_SECRET_KEY: str = os.getenv(
        "SESSION_SECRET_KEY",
        "change-this-secret-key-in-production-use-secrets-generate-key"
    )
    SESSION_TIMEOUT_HOURS: int = int(os.getenv("SESSION_TIMEOUT_HOURS", "24"))
    SESSION_COOKIE_NAME: str = "fuel_tracker_session"
    SESSION_COOKIE_HTTPONLY: bool = True
    SESSION_COOKIE_SECURE: bool = os.getenv("ENV", "development") == "production"
    SESSION_COOKIE_SAMESITE: str = "lax"

    # CORS configuration
    CORS_ORIGINS: list[str] = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://localhost:5173"
    ).split(",")

    # Logging configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # API configuration
    API_V1_PREFIX: str = "/api/v1"

    # Environment
    ENV: str = os.getenv("ENV", "development")
    DEBUG: bool = ENV == "development"


# Global settings instance
settings = Settings()
