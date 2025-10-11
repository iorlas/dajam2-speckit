"""Authentication service for user sign-up, sign-in, and sign-out.

This module provides business logic for authentication operations:
- sign_up: Create new user account with auto sign-in
- sign_in: Authenticate user with email and password
- sign_out: Invalidate user session
- get_user_by_email: Retrieve user by email
- get_user_by_id: Retrieve user by ID

All password hashing is handled via backend/src/auth/password.py utilities.
"""

import logging
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from src.models.user import User, DistanceUnit, VolumeUnit
from src.auth.password import hash_password, verify_password
from src.schemas.auth import SignUpRequest, SignInRequest, UserResponse

# Setup logger for auth events
logger = logging.getLogger(__name__)


class AuthService:
    """Service class for authentication operations."""

    @staticmethod
    def sign_up(db: Session, signup_data: SignUpRequest) -> User:
        """Create new user account.

        Args:
            db: Database session
            signup_data: Sign-up request data (email, password, display_name)

        Returns:
            Created User object

        Raises:
            HTTPException: 400 if email already exists
            HTTPException: 500 for other database errors

        Note:
            - Email is normalized to lowercase
            - Password is hashed before storage (never stored in plain text)
            - Default preferences are set (km, liters, UTC)
            - Password policy validation is done at Pydantic schema level
        """
        # Normalize email to lowercase for case-insensitive comparison
        email = signup_data.email.lower().strip()

        # Check if email already exists
        existing_user = AuthService.get_user_by_email(db, email)
        if existing_user:
            logger.warning(f"Sign-up attempt with existing email: {email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered. Please use a different email or sign in."
            )

        # Hash password (never store plain text)
        password_hash = hash_password(signup_data.password)

        # Create new user with default preferences
        new_user = User(
            email=email,
            password_hash=password_hash,
            display_name=signup_data.display_name.strip() if signup_data.display_name else None,
            preferred_distance_unit=DistanceUnit.KM,
            preferred_volume_unit=VolumeUnit.LITERS,
            timezone="UTC"  # Default timezone, can be updated later
        )

        try:
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            logger.info(f"User sign-up successful: user_id={new_user.id}, email={email}")
            return new_user
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Sign-up IntegrityError for email {email}: {str(e)}")
            # Handle race condition where email was registered between check and insert
            if "email" in str(e).lower() or "unique" in str(e).lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered. Please use a different email or sign in."
                )
            # Other integrity errors
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user account. Please try again."
            )
        except Exception as e:
            db.rollback()
            logger.error(f"Unexpected sign-up error for email {email}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An unexpected error occurred. Please try again."
            )

    @staticmethod
    def sign_in(db: Session, signin_data: SignInRequest) -> User:
        """Authenticate user with email and password.

        Args:
            db: Database session
            signin_data: Sign-in request data (email, password)

        Returns:
            Authenticated User object

        Raises:
            HTTPException: 401 for invalid credentials (email not found or wrong password)

        Note:
            - Email comparison is case-insensitive
            - Returns generic error message for security (doesn't reveal if email exists)
            - Uses constant-time password comparison via bcrypt
        """
        # Normalize email to lowercase
        email = signin_data.email.lower().strip()

        # Get user by email
        user = AuthService.get_user_by_email(db, email)

        # User not found or wrong password - return generic error for security
        if not user:
            logger.warning(f"Sign-in attempt with non-existent email: {email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Verify password
        if not verify_password(signin_data.password, user.password_hash):
            logger.warning(f"Sign-in attempt with wrong password: user_id={user.id}, email={email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        logger.info(f"User sign-in successful: user_id={user.id}, email={email}")
        return user

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Retrieve user by email address.

        Args:
            db: Database session
            email: User's email address (case-insensitive)

        Returns:
            User object if found, None otherwise
        """
        # Normalize email to lowercase for case-insensitive lookup
        email = email.lower().strip()
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Retrieve user by ID.

        Args:
            db: Database session
            user_id: User's unique identifier

        Returns:
            User object if found, None otherwise
        """
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def update_user_preferences(
        db: Session,
        user: User,
        display_name: Optional[str] = None,
        preferred_distance_unit: Optional[str] = None,
        preferred_volume_unit: Optional[str] = None,
        timezone: Optional[str] = None
    ) -> User:
        """Update user preferences.

        Args:
            db: Database session
            user: User object to update
            display_name: Updated display name (optional)
            preferred_distance_unit: Updated distance unit preference (optional)
            preferred_volume_unit: Updated volume unit preference (optional)
            timezone: Updated timezone (optional)

        Returns:
            Updated User object

        Raises:
            HTTPException: 400 for invalid enum values
            HTTPException: 500 for database errors
        """
        try:
            # Update fields if provided
            if display_name is not None:
                user.display_name = display_name.strip() if display_name else None

            if preferred_distance_unit is not None:
                try:
                    user.preferred_distance_unit = DistanceUnit(preferred_distance_unit)
                except ValueError:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Invalid distance unit. Must be 'km' or 'mi'."
                    )

            if preferred_volume_unit is not None:
                try:
                    user.preferred_volume_unit = VolumeUnit(preferred_volume_unit)
                except ValueError:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Invalid volume unit. Must be 'liters' or 'gallons'."
                    )

            if timezone is not None:
                user.timezone = timezone.strip()

            db.commit()
            db.refresh(user)
            return user

        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user preferences. Please try again."
            )
