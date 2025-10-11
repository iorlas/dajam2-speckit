"""Authentication API endpoints.

This module defines REST API endpoints for authentication:
- POST /api/v1/auth/signup - Create new user account (auto sign-in)
- POST /api/v1/auth/signin - Sign in with email and password
- POST /api/v1/auth/signout - Sign out and invalidate session
- GET /api/v1/auth/session - Get current session info

All endpoints use session-based authentication with HTTP-only cookies.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.services.auth import AuthService
from src.schemas.auth import SignUpRequest, SignInRequest, UserResponse, AuthErrorResponse
from src.auth.dependencies import get_current_user, create_session, delete_session
from src.models.user import User


router = APIRouter()


@router.post(
    "/signup",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new user account",
    description="Register a new user account with email and password. Auto signs in after successful registration.",
    responses={
        201: {"description": "User created successfully and signed in"},
        400: {"model": AuthErrorResponse, "description": "Email already registered or validation error"},
        422: {"description": "Validation error (invalid email format, weak password, etc.)"}
    }
)
async def signup(
    signup_data: SignUpRequest,
    response: Response,
    db: Session = Depends(get_db)
) -> UserResponse:
    """Create new user account with auto sign-in.

    Args:
        signup_data: User registration data (email, password, display_name)
        response: FastAPI response object for setting cookies
        db: Database session

    Returns:
        UserResponse with user data (excludes password)

    Raises:
        HTTPException: 400 if email already exists
        HTTPException: 422 for validation errors

    Note:
        - Email is case-insensitive
        - Password policy: minimum 8 characters, at least 1 letter and 1 number
        - Sets session cookie for auto sign-in
    """
    # Create user (raises HTTPException if email exists)
    user = AuthService.sign_up(db, signup_data)

    # Create session (auto sign-in)
    create_session(response, db, user.id)

    # Return user data (password excluded by schema)
    return UserResponse.model_validate(user)


@router.post(
    "/signin",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Sign in with email and password",
    description="Authenticate user and create session",
    responses={
        200: {"description": "Signed in successfully"},
        401: {"model": AuthErrorResponse, "description": "Invalid email or password"},
        422: {"description": "Validation error"}
    }
)
async def signin(
    signin_data: SignInRequest,
    response: Response,
    db: Session = Depends(get_db)
) -> UserResponse:
    """Sign in with email and password.

    Args:
        signin_data: Sign-in credentials (email, password)
        response: FastAPI response object for setting cookies
        db: Database session

    Returns:
        UserResponse with user data (excludes password)

    Raises:
        HTTPException: 401 for invalid credentials

    Note:
        - Email comparison is case-insensitive
        - Sets session cookie with 24-hour timeout
    """
    # Authenticate user (raises HTTPException if invalid)
    user = AuthService.sign_in(db, signin_data)

    # Create session
    create_session(response, db, user.id)

    # Return user data
    return UserResponse.model_validate(user)


@router.post(
    "/signout",
    status_code=status.HTTP_200_OK,
    summary="Sign out and invalidate session",
    description="Sign out current user and clear session cookie",
    responses={
        200: {"description": "Signed out successfully"},
        401: {"description": "Not authenticated (ignored for idempotency)"}
    }
)
async def signout(
    response: Response,
    request: Request
) -> dict:
    """Sign out and invalidate session.

    Args:
        response: FastAPI response object for clearing cookies
        request: FastAPI request object for reading cookies

    Returns:
        Success message

    Note:
        - Idempotent: succeeds even if not signed in
        - Clears session cookie
    """
    # Delete session cookie
    delete_session(response)

    return {"message": "Signed out successfully"}


@router.get(
    "/session",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current session information",
    description="Retrieve authenticated user's profile data",
    responses={
        200: {"description": "Session is valid, returns user data"},
        401: {"model": AuthErrorResponse, "description": "Not authenticated or session expired"}
    }
)
async def get_session(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> UserResponse:
    """Get current authenticated user's session information.

    Args:
        current_user: Authenticated user from session (dependency injection)
        db: Database session

    Returns:
        UserResponse with user data

    Raises:
        HTTPException: 401 if not authenticated

    Note:
        - Requires valid session cookie
        - Used by frontend to check authentication status
    """
    return UserResponse.model_validate(current_user)
