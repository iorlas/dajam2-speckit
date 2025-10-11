"""API router initialization and versioned route setup.

This module creates the main API router with versioned endpoints.
All API routes are prefixed with /api/v1.
"""

from fastapi import APIRouter

from src.config import settings

# Create main API router with version prefix
api_router = APIRouter(prefix=settings.API_V1_PREFIX)

# Import and include individual route routers
from src.api import auth, vehicles, fillups, stats

# User Story 1: Authentication and Vehicles
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(vehicles.router, prefix="/vehicles", tags=["Vehicles"])

# User Story 2: Fill-ups
api_router.include_router(fillups.router, prefix="/fillups", tags=["Fill-ups"])

# User Story 4: Statistics and Dashboard
# Note: stats.router already has prefix="/statistics", so don't add it again
api_router.include_router(stats.router, tags=["Statistics"])

# Additional routers will be added as they are implemented:
# from api import users
# api_router.include_router(users.router, prefix="/users", tags=["Users"])

__all__ = ["api_router"]
