"""Vehicle API endpoints.

This module defines REST API endpoints for vehicle management:
- GET /api/v1/vehicles - List all user's vehicles
- POST /api/v1/vehicles - Create new vehicle
- GET /api/v1/vehicles/{id} - Get single vehicle by ID
- PATCH /api/v1/vehicles/{id} - Update vehicle
- DELETE /api/v1/vehicles/{id} - Delete vehicle (cascade deletes fill-ups)

All endpoints enforce tenant isolation - users can only access their own vehicles.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.services.vehicle import VehicleService
from src.schemas.vehicle import (
    CreateVehicleRequest,
    UpdateVehicleRequest,
    VehicleResponse,
    DeleteVehicleResponse,
    VehicleErrorResponse
)
from src.auth.dependencies import get_current_user
from src.models.user import User


router = APIRouter()


@router.get(
    "",
    response_model=List[VehicleResponse],
    status_code=status.HTTP_200_OK,
    summary="List all user's vehicles",
    description="Retrieve all vehicles for the authenticated user",
    responses={
        200: {"description": "List of vehicles (may be empty)"},
        401: {"description": "Not authenticated"}
    }
)
async def list_vehicles(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> List[VehicleResponse]:
    """List all vehicles for authenticated user.

    Args:
        current_user: Authenticated user from session
        db: Database session

    Returns:
        List of VehicleResponse objects (may be empty)

    Note:
        - Enforces tenant isolation (user only sees their own vehicles)
        - Returns empty list if user has no vehicles
        - Ordered by created_at ascending
    """
    vehicles = VehicleService.list(db, current_user)
    return [VehicleResponse.model_validate(v) for v in vehicles]


@router.post(
    "",
    response_model=VehicleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new vehicle",
    description="Create a new vehicle for the authenticated user",
    responses={
        201: {"description": "Vehicle created successfully"},
        400: {"model": VehicleErrorResponse, "description": "Validation error"},
        401: {"description": "Not authenticated"},
        422: {"description": "Validation error"}
    }
)
async def create_vehicle(
    vehicle_data: CreateVehicleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> VehicleResponse:
    """Create new vehicle for authenticated user.

    Args:
        vehicle_data: Vehicle creation data (name required, others optional)
        current_user: Authenticated user from session
        db: Database session

    Returns:
        Created VehicleResponse object

    Note:
        - Vehicle name is required and cannot be empty
        - Vehicle is automatically associated with authenticated user
        - Optional fields: make, model, year, fuel_type
    """
    vehicle = VehicleService.create(db, current_user, vehicle_data)
    return VehicleResponse.model_validate(vehicle)


@router.get(
    "/{vehicle_id}",
    response_model=VehicleResponse,
    status_code=status.HTTP_200_OK,
    summary="Get vehicle by ID",
    description="Retrieve a single vehicle by ID with ownership check",
    responses={
        200: {"description": "Vehicle found"},
        401: {"description": "Not authenticated"},
        404: {"model": VehicleErrorResponse, "description": "Vehicle not found or not owned by user"}
    }
)
async def get_vehicle(
    vehicle_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> VehicleResponse:
    """Get single vehicle by ID with ownership check.

    Args:
        vehicle_id: Vehicle ID to retrieve
        current_user: Authenticated user from session
        db: Database session

    Returns:
        VehicleResponse object

    Raises:
        HTTPException: 404 if vehicle not found or not owned by user

    Note:
        - Enforces tenant isolation
        - Returns 404 for vehicles owned by other users (security)
    """
    vehicle = VehicleService.get(db, current_user, vehicle_id)
    return VehicleResponse.model_validate(vehicle)


@router.patch(
    "/{vehicle_id}",
    response_model=VehicleResponse,
    status_code=status.HTTP_200_OK,
    summary="Update vehicle",
    description="Update vehicle details with ownership check",
    responses={
        200: {"description": "Vehicle updated successfully"},
        400: {"model": VehicleErrorResponse, "description": "Validation error"},
        401: {"description": "Not authenticated"},
        404: {"model": VehicleErrorResponse, "description": "Vehicle not found or not owned by user"},
        422: {"description": "Validation error"}
    }
)
async def update_vehicle(
    vehicle_id: int,
    update_data: UpdateVehicleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> VehicleResponse:
    """Update vehicle details with ownership check.

    Args:
        vehicle_id: Vehicle ID to update
        update_data: Fields to update (all optional)
        current_user: Authenticated user from session
        db: Database session

    Returns:
        Updated VehicleResponse object

    Raises:
        HTTPException: 404 if vehicle not found or not owned by user
        HTTPException: 400 for validation errors

    Note:
        - Partial update: only provided fields are updated
        - Enforces tenant isolation
        - updated_at timestamp is automatically updated
    """
    vehicle = VehicleService.update(db, current_user, vehicle_id, update_data)
    return VehicleResponse.model_validate(vehicle)


@router.delete(
    "/{vehicle_id}",
    response_model=DeleteVehicleResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete vehicle",
    description="Delete vehicle and cascade delete all fill-ups with ownership check. Requires confirm=true if vehicle has fill-ups.",
    responses={
        200: {"description": "Vehicle deleted successfully"},
        400: {"model": VehicleErrorResponse, "description": "Confirmation required (vehicle has fill-ups)"},
        401: {"description": "Not authenticated"},
        404: {"model": VehicleErrorResponse, "description": "Vehicle not found or not owned by user"}
    }
)
async def delete_vehicle(
    vehicle_id: int,
    confirm: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> DeleteVehicleResponse:
    """Delete vehicle and cascade delete fill-ups with ownership check.

    Args:
        vehicle_id: Vehicle ID to delete
        confirm: Whether user has confirmed deletion (required if vehicle has fill-ups)
        current_user: Authenticated user from session
        db: Database session

    Returns:
        DeleteVehicleResponse with deletion summary

    Raises:
        HTTPException: 404 if vehicle not found or not owned by user
        HTTPException: 400 if confirmation required but not provided

    Note:
        - Enforces tenant isolation
        - Cascade deletes all fill-ups associated with vehicle
        - Requires confirm=true query parameter if vehicle has fill-ups (FR-019a)
        - Returns count of deleted fill-ups for user information
    """
    result = VehicleService.delete(db, current_user, vehicle_id, confirm)
    return DeleteVehicleResponse(
        message="Vehicle deleted successfully",
        deleted_vehicle_id=result["deleted_vehicle_id"],
        deleted_fillups_count=result["deleted_fillups_count"]
    )
