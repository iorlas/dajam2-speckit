"""
User profile and preferences API endpoints.

Endpoints:
- GET /api/v1/users/me - Get current user profile
- PATCH /api/v1/users/me - Update user preferences
- GET /api/v1/users/me/export - Export user data as CSV (T186)
- DELETE /api/v1/users/me - Delete user account (T187)
"""

from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from io import StringIO

from src.auth.dependencies import get_current_user
from src.db.session import get_db
from src.models.user import User
from src.schemas.auth import UserResponse, UpdateUserPreferencesRequest
from src.services.export import export_user_data
from src.services.user import delete_user_account

router = APIRouter()


@router.get("/me", response_model=UserResponse)
def get_current_user_profile(
    current_user: User = Depends(get_current_user),
):
    """
    Get current user's profile including preferences.

    Returns:
        UserResponse: User profile with preferences
    """
    return current_user


@router.patch("/me", response_model=UserResponse)
def update_user_preferences(
    updates: UpdateUserPreferencesRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update current user's preferences.

    Allows updating:
    - display_name
    - preferred_distance_unit (km | mi)
    - preferred_volume_unit (liters | gallons)
    - timezone

    Args:
        updates: User preference updates
        current_user: Authenticated user
        db: Database session

    Returns:
        UserResponse: Updated user profile

    Raises:
        HTTPException: 422 if validation fails
    """
    # Update only fields that are provided (not None)
    update_data = updates.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return current_user


@router.get("/me/export")
def export_user_data_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Export all user data as CSV file.

    Implements T186: GET /users/me/export endpoint

    Returns CSV file containing:
    - All fill-ups with associated vehicle information
    - Calculated metrics for each fill-up
    - Proper headers and formatting

    Business requirements:
    - FR-057: Users can download their fill-up history as CSV
    - SC-012: Export completes within 10 seconds for 5,000 entries

    Args:
        current_user: Authenticated user
        db: Database session

    Returns:
        StreamingResponse: CSV file download

    Raises:
        HTTPException: 500 if export fails
    """
    try:
        # Generate CSV export
        csv_content = export_user_data(db, current_user.id)

        # Return as downloadable file
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=fuel_tracker_data_{current_user.id}.csv"
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to export data: {str(e)}"
        )


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_account_endpoint(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Permanently delete user account and all associated data.

    Implements T187: DELETE /users/me endpoint

    Deletes:
    - All fill-ups belonging to user's vehicles
    - All vehicles belonging to user
    - User account itself
    - User session (cookie invalidation)

    Business requirements:
    - FR-058: Users can permanently delete their account
    - FR-059: Account deletion removes all associated data
    - SC-009: Account deletion removes all data within 24 hours

    Args:
        request: FastAPI request object (for session management)
        current_user: Authenticated user
        db: Database session

    Returns:
        None (204 No Content)

    Raises:
        HTTPException: 500 if deletion fails
    """
    try:
        # Delete user and all associated data
        delete_user_account(db, current_user.id)

        # Invalidate session by clearing the cookie
        response = Response(status_code=status.HTTP_204_NO_CONTENT)
        response.delete_cookie(
            key="session",
            path="/",
            domain=None,
            secure=False,  # Set to True in production with HTTPS
            httponly=True,
            samesite="lax"
        )

        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete account: {str(e)}"
        )
