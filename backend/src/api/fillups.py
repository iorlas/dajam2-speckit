"""Fill-up API endpoints.

This module defines REST API endpoints for fill-up management:
- GET /api/v1/fillups - List fill-ups with pagination and filters
- POST /api/v1/fillups - Create new fill-up
- GET /api/v1/fillups/{id} - Get single fill-up by ID

User Story 2 (Phase 4): Recording First Fill-Up
- Create first fill-up with all required fields
- List fill-ups with pagination (FR-027, FR-029)
- Get single fill-up by ID
- Tenant isolation enforced

User Story 8 (Phase 10) will add:
- PATCH /api/v1/fillups/{id} - Update fill-up
- DELETE /api/v1/fillups/{id} - Delete fill-up

All endpoints enforce tenant isolation - users can only access their own fill-ups
(via vehicle ownership check).
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import date

from src.db.session import get_db
from src.services.fillup import FillUpService
from src.services.calculations import calculate_metrics_for_fillup
from src.schemas.fillup import (
    CreateFillUpRequest,
    UpdateFillUpRequest,
    FillUpResponse,
    PaginatedFillUpsResponse,
    FillUpErrorResponse
)
from src.auth.dependencies import get_current_user
from src.models.user import User


router = APIRouter()


@router.get(
    "",
    response_model=PaginatedFillUpsResponse,
    status_code=status.HTTP_200_OK,
    summary="List fill-ups with pagination and filters",
    description="Retrieve fill-ups for authenticated user with sorting, filtering, and pagination",
    responses={
        200: {"description": "Paginated list of fill-ups"},
        401: {"description": "Not authenticated"}
    }
)
async def list_fillups(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    limit: int = Query(25, ge=1, le=100, description="Entries per page (max 100)"),
    vehicle_id: Optional[int] = Query(None, description="Filter by vehicle ID"),
    start_date: Optional[date] = Query(None, description="Filter by date range (start)"),
    end_date: Optional[date] = Query(None, description="Filter by date range (end)"),
    brand: Optional[str] = Query(None, description="Filter by fuel brand (partial match, case-insensitive)"),
    grade: Optional[str] = Query(None, description="Filter by fuel grade (partial match, case-insensitive)"),
    station: Optional[str] = Query(None, description="Filter by station name (partial match, case-insensitive)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> PaginatedFillUpsResponse:
    """List fill-ups with pagination and filters.

    Args:
        page: Page number (1-indexed, default 1)
        limit: Entries per page (default 25, max 100)
        vehicle_id: Optional filter by vehicle ID
        start_date: Optional filter by date range start
        end_date: Optional filter by date range end
        brand: Optional filter by fuel brand (partial match)
        grade: Optional filter by fuel grade (partial match)
        station: Optional filter by station name (partial match)
        current_user: Authenticated user from session
        db: Database session

    Returns:
        PaginatedFillUpsResponse with items, total, page, limit, total_pages

    Note:
        - Enforces tenant isolation (user only sees their own fill-ups)
        - Sorted by date DESC (newest first) per FR-027
        - Returns empty list if no fill-ups match filters
        - User Story 2: No calculated metrics yet (baseline fill-ups)
        - User Story 3 will add: Calculated metrics (distance, consumption, etc.)
    """
    fillups, total = FillUpService.list(
        db=db,
        user=current_user,
        page=page,
        limit=limit,
        vehicle_id=vehicle_id,
        start_date=start_date,
        end_date=end_date,
        brand=brand,
        grade=grade,
        station=station
    )

    # Calculate pagination metadata
    pagination = FillUpService.calculate_pagination_metadata(total, page, limit)

    # Convert to response models with calculated metrics (User Story 3 - Phase 5)
    items = []
    for fillup in fillups:
        # Get previous fill-up for metric calculation
        previous_fillup = FillUpService.get_previous_fillup(
            db,
            fillup.vehicle_id,
            fillup.date,
            fillup.odometer_reading
        )

        # Calculate metrics
        fillup_data_dict = {
            "odometer_reading": fillup.odometer_reading,
            "quantity_liters": float(fillup.quantity_liters),
            "total_amount_usd": float(fillup.total_amount_usd)
        }
        previous_fillup_dict = None
        if previous_fillup:
            previous_fillup_dict = {
                "odometer_reading": previous_fillup.odometer_reading
            }

        metrics = calculate_metrics_for_fillup(fillup_data_dict, previous_fillup_dict)

        # Build response
        fillup_dict = fillup.to_dict()
        fillup_dict.update(metrics)

        # Imperial conversions (placeholder for User Story 7)
        fillup_dict.update({
            "consumption_imperial": None,
            "cost_per_mile": None
        })

        items.append(FillUpResponse(**fillup_dict))

    return PaginatedFillUpsResponse(
        items=items,
        total=pagination["total"],
        page=pagination["page"],
        limit=pagination["limit"],
        total_pages=pagination["total_pages"]
    )


@router.post(
    "",
    response_model=FillUpResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new fill-up entry",
    description="Record a new fuel fill-up with validation (odometer > previous, no future dates)",
    responses={
        201: {"description": "Fill-up created successfully"},
        400: {"model": FillUpErrorResponse, "description": "Validation error (odometer, date, etc.)"},
        401: {"description": "Not authenticated"},
        404: {"model": FillUpErrorResponse, "description": "Vehicle not found or not owned by user"},
        422: {"description": "Invalid request payload"}
    }
)
async def create_fillup(
    fillup_data: CreateFillUpRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> FillUpResponse:
    """Create new fill-up entry with validation.

    Args:
        fillup_data: Fill-up creation data (all required fields)
        current_user: Authenticated user from session
        db: Database session

    Returns:
        Created FillUpResponse object

    Raises:
        HTTPException: 404 if vehicle not found or not owned by user
        HTTPException: 400 for validation errors

    Validation:
        - Vehicle exists and is owned by user (tenant isolation)
        - All required fields present
        - odometer_reading >= 0
        - quantity_liters > 0
        - total_amount_usd > 0
        - date <= today
        - notes <= 500 characters
        - User Story 3 will add: odometer > previous reading

    Note:
        - User Story 2: First fill-up has no calculated metrics (baseline entry)
        - User Story 3 will add: Calculated metrics for subsequent fill-ups
        - Fill-up is automatically associated with vehicle (tenant isolation via vehicle ownership)
    """
    fillup = FillUpService.create(db, current_user, fillup_data)

    # User Story 3 (Phase 5): Calculate metrics (T094)
    # Get previous fill-up to calculate metrics
    previous_fillup = FillUpService.get_previous_fillup(
        db,
        fillup.vehicle_id,
        fillup.date,
        fillup.odometer_reading
    )

    # Calculate metrics using calculation service
    fillup_data_dict = {
        "odometer_reading": fillup.odometer_reading,
        "quantity_liters": float(fillup.quantity_liters),
        "total_amount_usd": float(fillup.total_amount_usd)
    }
    previous_fillup_dict = None
    if previous_fillup:
        previous_fillup_dict = {
            "odometer_reading": previous_fillup.odometer_reading
        }

    metrics = calculate_metrics_for_fillup(fillup_data_dict, previous_fillup_dict)

    # Convert to response model
    fillup_dict = fillup.to_dict()
    fillup_dict.update(metrics)

    # Imperial conversions (placeholder for User Story 7)
    fillup_dict.update({
        "consumption_imperial": None,
        "cost_per_mile": None
    })

    return FillUpResponse(**fillup_dict)


@router.get(
    "/{fillup_id}",
    response_model=FillUpResponse,
    status_code=status.HTTP_200_OK,
    summary="Get fill-up by ID",
    description="Retrieve a single fill-up entry by ID with ownership check",
    responses={
        200: {"description": "Fill-up found"},
        401: {"description": "Not authenticated"},
        404: {"model": FillUpErrorResponse, "description": "Fill-up not found or not owned by user"}
    }
)
async def get_fillup(
    fillup_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> FillUpResponse:
    """Get single fill-up by ID with ownership check.

    Args:
        fillup_id: Fill-up ID to retrieve
        current_user: Authenticated user from session
        db: Database session

    Returns:
        FillUpResponse object

    Raises:
        HTTPException: 404 if fill-up not found or not owned by user

    Note:
        - Enforces tenant isolation via vehicle ownership check
        - Returns 404 for fill-ups owned by other users (security)
        - User Story 2: No calculated metrics yet
        - User Story 3 will add: Calculated metrics
    """
    fillup = FillUpService.get(db, current_user, fillup_id)

    # User Story 3 (Phase 5): Calculate metrics
    previous_fillup = FillUpService.get_previous_fillup(
        db,
        fillup.vehicle_id,
        fillup.date,
        fillup.odometer_reading
    )

    # Calculate metrics
    fillup_data_dict = {
        "odometer_reading": fillup.odometer_reading,
        "quantity_liters": float(fillup.quantity_liters),
        "total_amount_usd": float(fillup.total_amount_usd)
    }
    previous_fillup_dict = None
    if previous_fillup:
        previous_fillup_dict = {
            "odometer_reading": previous_fillup.odometer_reading
        }

    metrics = calculate_metrics_for_fillup(fillup_data_dict, previous_fillup_dict)

    # Convert to response model
    fillup_dict = fillup.to_dict()
    fillup_dict.update(metrics)

    # Imperial conversions (placeholder for User Story 7)
    fillup_dict.update({
        "consumption_imperial": None,
        "cost_per_mile": None
    })

    return FillUpResponse(**fillup_dict)


@router.patch(
    "/{fillup_id}",
    response_model=FillUpResponse,
    status_code=status.HTTP_200_OK,
    summary="Update fill-up entry",
    description="Update fill-up with validation and automatic metric recalculation",
    responses={
        200: {"description": "Fill-up updated successfully"},
        400: {"model": FillUpErrorResponse, "description": "Validation error (odometer sequence violation)"},
        401: {"description": "Not authenticated"},
        404: {"model": FillUpErrorResponse, "description": "Fill-up not found or not owned by user"},
        422: {"description": "Invalid request payload"}
    }
)
async def update_fillup(
    fillup_id: int,
    update_data: UpdateFillUpRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> FillUpResponse:
    """Update fill-up entry with validation and metric recalculation.

    Args:
        fillup_id: Fill-up ID to update
        update_data: Fill-up update data (partial fields supported)
        current_user: Authenticated user from session
        db: Database session

    Returns:
        Updated FillUpResponse object with recalculated metrics

    Raises:
        HTTPException: 404 if fill-up not found or not owned by user
        HTTPException: 400 for validation errors (odometer sequence violations)

    Validation:
        - Fill-up exists and is owned by user (tenant isolation)
        - If odometer is updated: must maintain monotonic sequence with previous/next fill-ups
        - If date is updated: chronological order is maintained
        - All affected fill-ups (current and subsequent) have metrics recalculated

    Note:
        - User Story 8 (Phase 10): T172
        - Partial updates supported (only specified fields are updated)
        - Metrics are automatically recalculated after update
    """
    fillup = FillUpService.update(db, current_user, fillup_id, update_data)

    # Recalculate metrics for updated fill-up
    previous_fillup = FillUpService.get_previous_fillup(
        db,
        fillup.vehicle_id,
        fillup.date,
        fillup.odometer_reading
    )

    # Calculate metrics
    fillup_data_dict = {
        "odometer_reading": fillup.odometer_reading,
        "quantity_liters": float(fillup.quantity_liters),
        "total_amount_usd": float(fillup.total_amount_usd)
    }
    previous_fillup_dict = None
    if previous_fillup:
        previous_fillup_dict = {
            "odometer_reading": previous_fillup.odometer_reading
        }

    metrics = calculate_metrics_for_fillup(fillup_data_dict, previous_fillup_dict)

    # Convert to response model
    fillup_dict = fillup.to_dict()
    fillup_dict.update(metrics)

    # Imperial conversions (placeholder for User Story 7)
    fillup_dict.update({
        "consumption_imperial": None,
        "cost_per_mile": None
    })

    return FillUpResponse(**fillup_dict)


@router.delete(
    "/{fillup_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete fill-up entry",
    description="Delete fill-up with automatic metric recalculation for subsequent entries",
    responses={
        204: {"description": "Fill-up deleted successfully (no content returned)"},
        401: {"description": "Not authenticated"},
        404: {"model": FillUpErrorResponse, "description": "Fill-up not found or not owned by user"}
    }
)
async def delete_fillup(
    fillup_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> None:
    """Delete fill-up entry with automatic metric recalculation.

    Args:
        fillup_id: Fill-up ID to delete
        current_user: Authenticated user from session
        db: Session: Database session

    Returns:
        None (204 No Content)

    Raises:
        HTTPException: 404 if fill-up not found or not owned by user

    Note:
        - User Story 8 (Phase 10): T173
        - Tenant isolation enforced (user must own the vehicle)
        - Subsequent fill-ups will have metrics recalculated automatically
        - If deleting first fill-up, second becomes new baseline (no distance metrics)
        - Returns 204 No Content on success (no response body)
    """
    FillUpService.delete(db, current_user, fillup_id)
