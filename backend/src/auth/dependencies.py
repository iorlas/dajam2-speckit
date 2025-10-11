"""Authentication dependency injection for FastAPI routes.

This module provides dependency functions for FastAPI routes that require authentication.
Use these dependencies to protect endpoints and get the current authenticated user.
"""

from fastapi import Depends, HTTPException, status, Request, Response
from sqlalchemy.orm import Session
from typing import Optional
import secrets

from src.db.session import get_db
from src.auth.session import session_manager
from src.models.user import User
from src.services.auth import AuthService
from src.config import settings


def create_session(response: Response, db: Session, user_id: int) -> None:
    """Create session and set session cookie.

    Args:
        response: FastAPI response object
        db: Database session
        user_id: User ID to associate with session

    Note:
        - Generates secure random session token
        - Stores session in database for persistence across restarts
        - Sets HTTP-only cookie with session token
        - Cookie expires based on SESSION_TIMEOUT_HOURS setting
    """
    # Generate secure session token
    session_token = secrets.token_urlsafe(32)

    # Store session in database
    session_manager.create_session(db, session_token, user_id)

    # Set session cookie
    response.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value=session_token,
        httponly=settings.SESSION_COOKIE_HTTPONLY,
        secure=settings.SESSION_COOKIE_SECURE,
        samesite=settings.SESSION_COOKIE_SAMESITE,
        max_age=settings.SESSION_TIMEOUT_HOURS * 3600  # Convert hours to seconds
    )


def delete_session(response: Response) -> None:
    """Delete session and clear session cookie.

    Args:
        response: FastAPI response object

    Note:
        - Clears session cookie by setting max_age=0
        - Session is automatically cleaned up by expiry in session manager
    """
    # Clear session cookie
    response.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value="",
        httponly=True,
        secure=settings.SESSION_COOKIE_SECURE,
        samesite=settings.SESSION_COOKIE_SAMESITE,
        max_age=0  # Expire immediately
    )


async def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
) -> User:
    """Get the current authenticated user from session.

    This dependency checks for a valid session token and returns the user.
    Use this in route handlers that require authentication.

    Args:
        request: FastAPI request object (contains cookies)
        db: Database session from dependency injection

    Returns:
        Current authenticated User object

    Raises:
        HTTPException: 401 Unauthorized if session is invalid or expired

    Example:
        @app.get("/protected")
        def protected_route(current_user: User = Depends(get_current_user)):
            return {"user_id": current_user.id}
    """
    # Get session token from cookie
    session_token = request.cookies.get(settings.SESSION_COOKIE_NAME)

    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Please sign in.",
        )

    # Validate session and get user_id
    user_id = session_manager.validate_session(db, session_token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or invalid. Please sign in again.",
        )

    # Get user from database
    user = AuthService.get_user_by_id(db, user_id)

    if not user:
        # User was deleted but session still exists
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found. Please sign in again.",
        )

    return user


async def get_current_user_optional(
    request: Request,
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Get current user if authenticated, None otherwise.

    This dependency allows optional authentication - doesn't raise exception
    if user is not authenticated. Useful for endpoints that behave differently
    for authenticated vs anonymous users.

    Args:
        request: FastAPI request object
        db: Database session

    Returns:
        Current user if authenticated, None otherwise
    """
    try:
        return await get_current_user(request, db)
    except HTTPException:
        return None
