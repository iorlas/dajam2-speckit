"""Fill-up service for CRUD operations.

This module provides business logic for fill-up operations:
- create: Create new fill-up entry with validation
- list: List fill-ups with pagination and filtering
- get: Get single fill-up by ID (with ownership check)
- Validation: Odometer monotonicity, date validation, positive values

All operations enforce tenant isolation - users can only access their own fill-ups
(via vehicle ownership check).

User Story 2: Recording First Fill-Up (T070-T071)
- Create first fill-up with all required fields
- Validation for required fields, odometer >= 0, volume > 0, amount > 0, date <= today
- First fill-up has no calculated metrics (baseline entry)
- Tenant isolation via vehicle ownership

User Story 3 (Phase 5) will add:
- Odometer monotonicity validation (new > previous)
- Calculated metrics computation
"""

import logging
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_, or_
from fastapi import HTTPException, status
from datetime import date
from decimal import Decimal
import math

from src.models.fillup import FillUp
from src.models.vehicle import Vehicle
from src.models.user import User
from src.schemas.fillup import CreateFillUpRequest, UpdateFillUpRequest

# Setup logger
logger = logging.getLogger(__name__)


class FillUpService:
    """Service class for fill-up operations."""

    @staticmethod
    def _verify_vehicle_ownership(db: Session, user: User, vehicle_id: int) -> Vehicle:
        """Verify vehicle exists and is owned by user.

        Args:
            db: Database session
            user: Authenticated user
            vehicle_id: Vehicle ID to check

        Returns:
            Vehicle object if found and owned by user

        Raises:
            HTTPException: 404 if vehicle not found or not owned by user

        Note:
            - Tenant isolation: Returns 404 for vehicles owned by other users
            - Generic 404 message for security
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
    def create(db: Session, user: User, fillup_data: CreateFillUpRequest) -> FillUp:
        """Create new fill-up entry with validation.

        Args:
            db: Database session
            user: Authenticated user
            fillup_data: Fill-up creation data

        Returns:
            Created FillUp object

        Raises:
            HTTPException: 404 if vehicle not found or not owned by user
            HTTPException: 400 for validation errors
            HTTPException: 500 for database errors

        Validation:
            - Vehicle exists and is owned by user (tenant isolation)
            - All required fields present (validated at schema level)
            - odometer_reading >= 0 (validated at schema level)
            - quantity_liters > 0 (validated at schema level)
            - total_amount_usd > 0 (validated at schema level)
            - date <= today (validated at schema level)
            - notes <= 500 characters (validated at schema level)
            - User Story 3 will add: odometer > previous reading

        Note:
            - First fill-up has no calculated metrics (baseline entry)
            - Subsequent fill-ups will have metrics in User Story 3
        """
        # Verify vehicle exists and is owned by user (tenant isolation)
        vehicle = FillUpService._verify_vehicle_ownership(db, user, fillup_data.vehicle_id)

        # User Story 3 (Phase 5): Check odometer monotonicity (T093)
        # Get previous fill-up for this vehicle
        previous_fillup = FillUpService.get_previous_fillup(
            db,
            fillup_data.vehicle_id,
            fillup_data.date,
            fillup_data.odometer_reading
        )

        # Validate odometer monotonicity: new > previous
        if previous_fillup is not None:
            if fillup_data.odometer_reading <= previous_fillup.odometer_reading:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Current odometer ({fillup_data.odometer_reading} km) must be greater than "
                           f"previous odometer ({previous_fillup.odometer_reading} km)"
                )

        try:
            new_fillup = FillUp(
                vehicle_id=fillup_data.vehicle_id,
                date=fillup_data.date,
                odometer_reading=fillup_data.odometer_reading,
                station_name=fillup_data.station_name.strip(),
                fuel_brand=fillup_data.fuel_brand.strip(),
                fuel_grade=fillup_data.fuel_grade.strip(),
                quantity_liters=fillup_data.quantity_liters,
                total_amount_usd=fillup_data.total_amount_usd,
                notes=fillup_data.notes.strip() if fillup_data.notes else None
            )

            db.add(new_fillup)
            db.commit()
            db.refresh(new_fillup)
            return new_fillup

        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            logger.error(
                f"Failed to create fill-up for user_id={user.id}, vehicle_id={fillup_data.vehicle_id}: {str(e)}",
                exc_info=True
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create fill-up. Please try again."
            )

    @staticmethod
    def list(
        db: Session,
        user: User,
        page: int = 1,
        limit: int = 25,
        vehicle_id: Optional[int] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        brand: Optional[str] = None,
        grade: Optional[str] = None,
        station: Optional[str] = None
    ) -> tuple[List[FillUp], int]:
        """List fill-ups with pagination and filters.

        Args:
            db: Database session
            user: Authenticated user
            page: Page number (1-indexed)
            limit: Entries per page (default 25)
            vehicle_id: Filter by vehicle ID (optional)
            start_date: Filter by date range start (optional)
            end_date: Filter by date range end (optional)
            brand: Filter by fuel brand (partial match, case-insensitive, optional)
            grade: Filter by fuel grade (partial match, case-insensitive, optional)
            station: Filter by station name (partial match, case-insensitive, optional)

        Returns:
            Tuple of (list of FillUp objects, total count)

        Note:
            - Enforces tenant isolation (user can only see their own fill-ups via vehicle ownership)
            - Sorted by date DESC (newest first) per FR-027
            - Returns empty list if no fill-ups match filters
            - Page is 1-indexed

        Examples:
            - list(db, user, page=1, limit=25) -> First 25 fill-ups
            - list(db, user, vehicle_id=1) -> All fill-ups for vehicle 1
            - list(db, user, brand="Shell") -> All Shell fill-ups
        """
        # Base query: Join with Vehicle to enforce tenant isolation
        query = db.query(FillUp).join(
            Vehicle, FillUp.vehicle_id == Vehicle.id
        ).filter(
            Vehicle.user_id == user.id  # Tenant isolation
        )

        # Apply filters
        if vehicle_id is not None:
            # Additional check: Verify vehicle ownership
            FillUpService._verify_vehicle_ownership(db, user, vehicle_id)
            query = query.filter(FillUp.vehicle_id == vehicle_id)

        if start_date is not None:
            query = query.filter(FillUp.date >= start_date)

        if end_date is not None:
            query = query.filter(FillUp.date <= end_date)

        if brand is not None:
            query = query.filter(FillUp.fuel_brand.ilike(f"%{brand}%"))

        if grade is not None:
            query = query.filter(FillUp.fuel_grade.ilike(f"%{grade}%"))

        if station is not None:
            query = query.filter(FillUp.station_name.ilike(f"%{station}%"))

        # Get total count before pagination
        total = query.count()

        # Apply sorting (newest first per FR-027)
        query = query.order_by(desc(FillUp.date), desc(FillUp.odometer_reading))

        # Apply pagination
        offset = (page - 1) * limit
        fillups = query.offset(offset).limit(limit).all()

        return fillups, total

    @staticmethod
    def get(db: Session, user: User, fillup_id: int) -> FillUp:
        """Get single fill-up by ID with ownership check.

        Args:
            db: Database session
            user: Authenticated user
            fillup_id: Fill-up ID to retrieve

        Returns:
            FillUp object if found and owned by user (via vehicle)

        Raises:
            HTTPException: 404 if fill-up not found or not owned by user

        Note:
            - Enforces tenant isolation via vehicle ownership check
            - Generic 404 message for security
        """
        fillup = db.query(FillUp).join(
            Vehicle, FillUp.vehicle_id == Vehicle.id
        ).filter(
            FillUp.id == fillup_id,
            Vehicle.user_id == user.id  # Tenant isolation
        ).first()

        if not fillup:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fill-up not found or you don't have permission to access it"
            )

        return fillup

    @staticmethod
    def get_previous_fillup(db: Session, vehicle_id: int, current_date: date, current_odometer: int) -> Optional[FillUp]:
        """Get the previous fill-up for a vehicle (ordered by date, then odometer).

        Args:
            db: Database session
            vehicle_id: Vehicle ID
            current_date: Current fill-up date
            current_odometer: Current fill-up odometer

        Returns:
            Previous FillUp object or None if no previous fill-up exists

        Note:
            - Used for User Story 3: Calculate metrics based on previous fill-up
            - Ordered by date DESC, odometer DESC
            - Returns most recent fill-up before current one
        """
        return db.query(FillUp).filter(
            FillUp.vehicle_id == vehicle_id,
            or_(
                FillUp.date < current_date,
                and_(FillUp.date == current_date, FillUp.odometer_reading < current_odometer)
            )
        ).order_by(
            desc(FillUp.date),
            desc(FillUp.odometer_reading)
        ).first()

    @staticmethod
    def calculate_pagination_metadata(total: int, page: int, limit: int) -> dict:
        """Calculate pagination metadata.

        Args:
            total: Total number of items
            page: Current page number (1-indexed)
            limit: Items per page

        Returns:
            Dictionary with pagination metadata:
            - total: Total number of items
            - page: Current page number
            - limit: Items per page
            - total_pages: Total number of pages

        Examples:
            - calculate_pagination_metadata(150, 1, 25) -> {total: 150, page: 1, limit: 25, total_pages: 6}
            - calculate_pagination_metadata(10, 1, 25) -> {total: 10, page: 1, limit: 25, total_pages: 1}
        """
        total_pages = math.ceil(total / limit) if limit > 0 else 0

        return {
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": total_pages
        }

    @staticmethod
    def update(db: Session, user: User, fillup_id: int, update_data: UpdateFillUpRequest) -> FillUp:
        """Update fill-up entry with validation and metric recalculation.

        Args:
            db: Database session
            user: Authenticated user
            fillup_id: Fill-up ID to update
            update_data: Fill-up update data (partial fields supported)

        Returns:
            Updated FillUp object

        Raises:
            HTTPException: 404 if fill-up not found or not owned by user
            HTTPException: 400 for validation errors (odometer sequence violations)

        Validation:
            - Fill-up exists and is owned by user (tenant isolation)
            - If odometer is updated: must maintain monotonic sequence
            - If date is updated: chronological order is maintained
            - Metrics are recalculated for updated fill-up and all subsequent fill-ups

        Note:
            - User Story 8 (Phase 10): T170
            - Partial updates supported (only specified fields are updated)
            - All affected fill-ups (current and subsequent) have metrics recalculated
        """
        # Get existing fill-up with ownership check
        fillup = FillUpService.get(db, user, fillup_id)

        # Store original values for comparison
        original_odometer = fillup.odometer_reading
        original_date = fillup.date

        try:
            # Update fields if provided (partial update support)
            if update_data.date is not None:
                fillup.date = update_data.date
            if update_data.odometer_reading is not None:
                fillup.odometer_reading = update_data.odometer_reading
            if update_data.station_name is not None:
                fillup.station_name = update_data.station_name.strip()
            if update_data.fuel_brand is not None:
                fillup.fuel_brand = update_data.fuel_brand.strip()
            if update_data.fuel_grade is not None:
                fillup.fuel_grade = update_data.fuel_grade.strip()
            if update_data.quantity_liters is not None:
                fillup.quantity_liters = update_data.quantity_liters
            if update_data.total_amount_usd is not None:
                fillup.total_amount_usd = update_data.total_amount_usd
            if update_data.notes is not None:
                fillup.notes = update_data.notes.strip() if update_data.notes else None

            # Validate odometer monotonicity if odometer or date changed
            if (update_data.odometer_reading is not None or update_data.date is not None):
                # Check against previous fill-up
                previous_fillup = FillUpService.get_previous_fillup(
                    db,
                    fillup.vehicle_id,
                    fillup.date,
                    fillup.odometer_reading
                )

                if previous_fillup is not None:
                    # Exclude the current fill-up from validation
                    if previous_fillup.id != fillup.id and fillup.odometer_reading <= previous_fillup.odometer_reading:
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Odometer reading ({fillup.odometer_reading} km) must be greater than "
                                   f"previous fill-up's odometer ({previous_fillup.odometer_reading} km)"
                        )

                # Check against next fill-up
                next_fillup = FillUpService.get_next_fillup(
                    db,
                    fillup.vehicle_id,
                    fillup.date,
                    fillup.odometer_reading,
                    exclude_id=fillup.id
                )

                if next_fillup is not None:
                    if fillup.odometer_reading >= next_fillup.odometer_reading:
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Odometer reading ({fillup.odometer_reading} km) must be less than "
                                   f"next fill-up's odometer ({next_fillup.odometer_reading} km)"
                        )

            db.commit()
            db.refresh(fillup)

            # Note: Metrics will be recalculated by the API endpoint when serializing responses
            # The recalculation happens at response time, not here in the service
            # This keeps the service layer focused on data operations

            return fillup

        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            logger.error(
                f"Failed to update fill-up id={fillup_id} for user_id={user.id}: {str(e)}",
                exc_info=True
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update fill-up. Please try again."
            )

    @staticmethod
    def get_next_fillup(db: Session, vehicle_id: int, current_date: date, current_odometer: int, exclude_id: Optional[int] = None) -> Optional[FillUp]:
        """Get the next fill-up for a vehicle (ordered by date, then odometer).

        Args:
            db: Database session
            vehicle_id: Vehicle ID
            current_date: Current fill-up date
            current_odometer: Current fill-up odometer
            exclude_id: Optional fill-up ID to exclude (for update validation)

        Returns:
            Next FillUp object or None if no next fill-up exists

        Note:
            - Used for User Story 8: Validate odometer monotonicity during updates
            - Ordered by date ASC, odometer ASC
            - Returns the next fill-up after current one
        """
        query = db.query(FillUp).filter(
            FillUp.vehicle_id == vehicle_id,
            or_(
                FillUp.date > current_date,
                and_(FillUp.date == current_date, FillUp.odometer_reading > current_odometer)
            )
        )

        if exclude_id is not None:
            query = query.filter(FillUp.id != exclude_id)

        return query.order_by(
            FillUp.date.asc(),
            FillUp.odometer_reading.asc()
        ).first()

    @staticmethod
    def delete(db: Session, user: User, fillup_id: int) -> None:
        """Delete fill-up entry with metric recalculation for subsequent entries.

        Args:
            db: Database session
            user: Authenticated user
            fillup_id: Fill-up ID to delete

        Raises:
            HTTPException: 404 if fill-up not found or not owned by user
            HTTPException: 500 for database errors

        Note:
            - User Story 8 (Phase 10): T171
            - Tenant isolation enforced (user must own the vehicle)
            - Subsequent fill-ups will have metrics recalculated
            - If deleting first fill-up, second becomes new baseline (no metrics)
        """
        # Get existing fill-up with ownership check
        fillup = FillUpService.get(db, user, fillup_id)

        try:
            db.delete(fillup)
            db.commit()

            # Note: Metrics will be recalculated for subsequent fill-ups
            # at response time when they are next retrieved
            # This avoids expensive recalculation during delete operation

        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            logger.error(
                f"Failed to delete fill-up id={fillup_id} for user_id={user.id}: {str(e)}",
                exc_info=True
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete fill-up. Please try again."
            )
