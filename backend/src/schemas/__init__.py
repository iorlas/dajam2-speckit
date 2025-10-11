"""Pydantic schemas for request/response validation.

This module exports all Pydantic schemas used for API endpoints.
"""

from .auth import (
    SignUpRequest,
    SignInRequest,
    UserResponse,
    UpdateUserPreferencesRequest,
    AuthErrorResponse
)
from .vehicle import (
    CreateVehicleRequest,
    UpdateVehicleRequest,
    VehicleResponse,
    VehicleListResponse,
    VehicleErrorResponse,
    DeleteVehicleResponse
)

__all__ = [
    # Auth schemas
    "SignUpRequest",
    "SignInRequest",
    "UserResponse",
    "UpdateUserPreferencesRequest",
    "AuthErrorResponse",
    # Vehicle schemas
    "CreateVehicleRequest",
    "UpdateVehicleRequest",
    "VehicleResponse",
    "VehicleListResponse",
    "VehicleErrorResponse",
    "DeleteVehicleResponse",
]
