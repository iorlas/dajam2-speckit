"""Vehicle service for CRUD operations.

This module provides business logic for vehicle operations:
- create: Create new vehicle for user
- list: List all vehicles for user
- get: Get single vehicle by ID (with ownership check)
- update: Update vehicle details (with ownership check)
- delete: Delete vehicle and cascade delete fill-ups (with ownership check)

All operations enforce tenant isolation - users can only access their own vehicles.
"""

import logging
from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from src.models.vehicle import Vehicle
from src.models.user import User
from src.schemas.vehicle import CreateVehicleRequest, UpdateVehicleRequest

# Setup logger
logger = logging.getLogger(__name__)


class VehicleService:
    """Service class for vehicle operations."""

    @staticmethod
    def create(db: Session, user: User, vehicle_data: CreateVehicleRequest) -> Vehicle:
        """Create new vehicle for user.

        Args:
            db: Database session
            user: Authenticated user (vehicle owner)
            vehicle_data: Vehicle creation data

        Returns:
            Created Vehicle object

        Raises:
            HTTPException: 400 for validation errors
            HTTPException: 500 for database errors

        Note:
            - Vehicle name is required and cannot be empty (validated at schema level)
            - Optional fields: make, model, year, fuel_type
            - Vehicle is automatically associated with the authenticated user
        """
        try:
            new_vehicle = Vehicle(
                user_id=user.id,
                name=vehicle_data.name.strip(),
                make=vehicle_data.make.strip() if vehicle_data.make else None,
                model=vehicle_data.model.strip() if vehicle_data.model else None,
                year=vehicle_data.year,
                fuel_type=vehicle_data.fuel_type.strip() if vehicle_data.fuel_type else None
            )

            db.add(new_vehicle)
            db.commit()
            db.refresh(new_vehicle)
            return new_vehicle

        except Exception as e:
            db.rollback()
            logger.error(
                f"Failed to create vehicle for user_id={user.id}: {str(e)}",
                exc_info=True
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create vehicle. Please try again."
            )

    @staticmethod
    def list(db: Session, user: User) -> List[Vehicle]:
        """List all vehicles for authenticated user.

        Args:
            db: Database session
            user: Authenticated user

        Returns:
            List of Vehicle objects belonging to user (may be empty)

        Note:
            - Enforces tenant isolation (user can only see their own vehicles)
            - Returns empty list if user has no vehicles
            - Ordered by created_at ascending (oldest first)
        """
        return db.query(Vehicle).filter(
            Vehicle.user_id == user.id
        ).order_by(Vehicle.created_at.asc()).all()

    @staticmethod
    def get(db: Session, user: User, vehicle_id: int) -> Vehicle:
        """Get single vehicle by ID with ownership check.

        Args:
            db: Database session
            user: Authenticated user
            vehicle_id: Vehicle ID to retrieve

        Returns:
            Vehicle object if found and owned by user

        Raises:
            HTTPException: 404 if vehicle not found or not owned by user

        Note:
            - Enforces tenant isolation (404 for vehicles owned by other users)
            - Generic 404 message for security (doesn't reveal if vehicle exists)
        """
        vehicle = db.query(Vehicle).filter(
            Vehicle.id == vehicle_id,
            Vehicle.user_id == user.id  # Tenant isolation
        ).first()

        if not vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vehicle not found or you don't have permission to access it"
            )

        return vehicle

    @staticmethod
    def update(db: Session, user: User, vehicle_id: int, update_data: UpdateVehicleRequest) -> Vehicle:
        """Update vehicle details with ownership check.

        Args:
            db: Database session
            user: Authenticated user
            vehicle_id: Vehicle ID to update
            update_data: Fields to update (all optional)

        Returns:
            Updated Vehicle object

        Raises:
            HTTPException: 404 if vehicle not found or not owned by user
            HTTPException: 400 for validation errors
            HTTPException: 500 for database errors

        Note:
            - Only provided fields are updated (partial update)
            - Enforces tenant isolation
            - updated_at timestamp is automatically updated by ORM
        """
        # Get vehicle with ownership check
        vehicle = VehicleService.get(db, user, vehicle_id)

        try:
            # Update fields if provided
            if update_data.name is not None:
                vehicle.name = update_data.name.strip()

            if update_data.make is not None:
                vehicle.make = update_data.make.strip() if update_data.make else None

            if update_data.model is not None:
                vehicle.model = update_data.model.strip() if update_data.model else None

            if update_data.year is not None:
                vehicle.year = update_data.year

            if update_data.fuel_type is not None:
                vehicle.fuel_type = update_data.fuel_type.strip() if update_data.fuel_type else None

            db.commit()
            db.refresh(vehicle)
            return vehicle

        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            logger.error(
                f"Failed to update vehicle id={vehicle_id} for user_id={user.id}: {str(e)}",
                exc_info=True
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update vehicle. Please try again."
            )

    @staticmethod
    def delete(db: Session, user: User, vehicle_id: int, confirm: bool = False) -> dict:
        """Delete vehicle and cascade delete fill-ups with ownership check.

        Args:
            db: Database session
            user: Authenticated user
            vehicle_id: Vehicle ID to delete
            confirm: Whether user has confirmed deletion (required if fill-ups exist)

        Returns:
            Dictionary with deletion summary:
            - deleted_vehicle_id: ID of deleted vehicle
            - deleted_fillups_count: Number of fill-ups deleted (cascade)

        Raises:
            HTTPException: 404 if vehicle not found or not owned by user
            HTTPException: 400 if confirmation required but not provided
            HTTPException: 500 for database errors

        Note:
            - Enforces tenant isolation
            - Cascade deletes all fill-ups associated with vehicle
            - Requires confirmation if vehicle has fill-ups (per FR-019a)
        """
        # Get vehicle with ownership check
        vehicle = VehicleService.get(db, user, vehicle_id)

        try:
            # Count fill-ups before deletion
            fillups_count = len(vehicle.fillups) if hasattr(vehicle, 'fillups') else 0

            # Require confirmation if vehicle has fill-ups (per FR-019a)
            if fillups_count > 0 and not confirm:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Vehicle has {fillups_count} fill-up(s). Deleting this vehicle will also delete all associated fill-ups. Add '?confirm=true' to confirm deletion."
                )

            # Delete vehicle (cascade deletes fill-ups via ORM relationship)
            db.delete(vehicle)
            db.commit()

            return {
                "deleted_vehicle_id": vehicle_id,
                "deleted_fillups_count": fillups_count
            }

        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            logger.error(
                f"Failed to delete vehicle id={vehicle_id} for user_id={user.id}: {str(e)}",
                exc_info=True
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete vehicle. Please try again."
            )

    @staticmethod
    def count_fillups(db: Session, user: User, vehicle_id: int) -> int:
        """Count number of fill-ups for a vehicle.

        Args:
            db: Database session
            user: Authenticated user
            vehicle_id: Vehicle ID

        Returns:
            Number of fill-ups for the vehicle

        Raises:
            HTTPException: 404 if vehicle not found or not owned by user

        Note:
            - Used for deletion confirmation UI (warn if fill-ups exist)
        """
        vehicle = VehicleService.get(db, user, vehicle_id)
        return len(vehicle.fillups) if hasattr(vehicle, 'fillups') else 0
