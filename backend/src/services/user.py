"""User management service for profile updates and account deletion.

This module implements T185: Account deletion service with cascade delete for all user data.

Following business requirements:
- FR-058: Users can permanently delete their account
- FR-059: Account deletion removes all associated data (vehicles, fill-ups)
- SC-009: Account deletion removes all data within 24 hours
- SC-010: Zero cross-user data leakage (tenant isolation)
"""

from sqlalchemy.orm import Session
from src.models.user import User
from src.models.vehicle import Vehicle
from src.models.fillup import FillUp


def delete_user_account(db: Session, user_id: int) -> None:
    """Permanently delete user account and all associated data.

    This function implements cascade deletion of:
    1. All fill-ups belonging to user's vehicles
    2. All vehicles belonging to user
    3. The user account itself

    Args:
        db: Database session
        user_id: ID of user to delete

    Raises:
        ValueError: If user_id is invalid or user not found

    Notes:
        - Deletion is permanent and cannot be undone
        - All associated data is deleted to comply with data privacy requirements
        - Transaction is committed within this function
        - Caller should invalidate user's session after deletion
    """
    if not user_id or user_id < 1:
        raise ValueError("Invalid user ID")

    # Fetch user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ValueError(f"User with ID {user_id} not found")

    # Get all vehicles belonging to this user
    vehicles = db.query(Vehicle).filter(Vehicle.user_id == user_id).all()
    vehicle_ids = [v.id for v in vehicles]

    # Delete all fill-ups for these vehicles
    if vehicle_ids:
        db.query(FillUp).filter(FillUp.vehicle_id.in_(vehicle_ids)).delete(
            synchronize_session=False
        )

    # Delete all vehicles
    db.query(Vehicle).filter(Vehicle.user_id == user_id).delete(
        synchronize_session=False
    )

    # Delete user
    db.delete(user)

    # Commit transaction
    db.commit()


def get_user_profile(db: Session, user_id: int) -> User:
    """Get user profile by ID.

    Args:
        db: Database session
        user_id: ID of user to retrieve

    Returns:
        User object

    Raises:
        ValueError: If user not found
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ValueError(f"User with ID {user_id} not found")
    return user


def update_user_profile(
    db: Session,
    user_id: int,
    display_name: str = None,
    preferred_distance_unit: str = None,
    preferred_volume_unit: str = None,
    timezone: str = None
) -> User:
    """Update user profile and preferences.

    Args:
        db: Database session
        user_id: ID of user to update
        display_name: Optional new display name
        preferred_distance_unit: Optional unit preference ('km' or 'mi')
        preferred_volume_unit: Optional unit preference ('liters' or 'gallons')
        timezone: Optional IANA timezone string

    Returns:
        Updated User object

    Raises:
        ValueError: If user not found or invalid input
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ValueError(f"User with ID {user_id} not found")

    # Update fields if provided
    if display_name is not None:
        user.display_name = display_name

    if preferred_distance_unit is not None:
        if preferred_distance_unit not in ["km", "mi"]:
            raise ValueError("Invalid distance unit. Must be 'km' or 'mi'")
        user.preferred_distance_unit = preferred_distance_unit

    if preferred_volume_unit is not None:
        if preferred_volume_unit not in ["liters", "gallons"]:
            raise ValueError("Invalid volume unit. Must be 'liters' or 'gallons'")
        user.preferred_volume_unit = preferred_volume_unit

    if timezone is not None:
        # Basic validation - could be enhanced with pytz
        if not timezone or len(timezone) < 3:
            raise ValueError("Invalid timezone")
        user.timezone = timezone

    db.commit()
    db.refresh(user)

    return user
