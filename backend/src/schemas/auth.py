"""Pydantic schemas for authentication.

This module defines request and response schemas for authentication endpoints:
- SignUpRequest: User registration payload
- SignInRequest: User login payload
- UserResponse: User data returned in responses (excludes password)

Based on OpenAPI contract specifications.
"""

from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime


class SignUpRequest(BaseModel):
    """Schema for user sign-up request.

    Validates:
    - Email format (using EmailStr)
    - Password policy: minimum 8 characters, at least 1 letter and 1 number
    - Optional display_name
    """

    email: EmailStr = Field(
        ...,
        description="User's email address (used for login)",
        examples=["user@example.com"]
    )
    password: str = Field(
        ...,
        min_length=8,
        description="Password (minimum 8 characters, at least 1 letter and 1 number)",
        examples=["SecurePass123"]
    )
    display_name: Optional[str] = Field(
        None,
        max_length=100,
        description="User's display name (optional)",
        examples=["John Doe"]
    )

    @field_validator("password")
    @classmethod
    def validate_password_policy(cls, v: str) -> str:
        """Validate password meets policy requirements.

        Requirements (FR-003):
        - Minimum 8 characters (enforced by Field min_length)
        - At least 1 letter (a-z, A-Z)
        - At least 1 number (0-9)
        """
        if not any(c.isalpha() for c in v):
            raise ValueError("Password must contain at least one letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one number")
        return v

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        """Normalize email to lowercase for case-insensitive comparison."""
        return v.lower().strip()

    class Config:
        json_schema_extra = {
            "example": {
                "email": "newuser@example.com",
                "password": "SecurePass123",
                "display_name": "New User"
            }
        }


class SignInRequest(BaseModel):
    """Schema for user sign-in request."""

    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["user@example.com"]
    )
    password: str = Field(
        ...,
        description="User's password",
        examples=["SecurePass123"]
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        """Normalize email to lowercase for case-insensitive comparison."""
        return v.lower().strip()

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "SecurePass123"
            }
        }


class UserResponse(BaseModel):
    """Schema for user data in responses.

    IMPORTANT: Never include password or password_hash in responses.

    This schema is used for:
    - Sign-up response (auto sign-in)
    - Sign-in response
    - Session endpoint response
    - User profile endpoint response
    """

    id: int = Field(..., description="User's unique identifier")
    email: str = Field(..., description="User's email address")
    display_name: Optional[str] = Field(None, description="User's display name")
    preferred_distance_unit: str = Field(
        default="km",
        description="Preferred distance unit (km or mi)"
    )
    preferred_volume_unit: str = Field(
        default="liters",
        description="Preferred volume unit (liters or gallons)"
    )
    timezone: str = Field(
        default="UTC",
        description="User's timezone (IANA format, e.g., 'America/New_York')"
    )
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        from_attributes = True  # Allows creating from ORM models
        json_schema_extra = {
            "example": {
                "id": 1,
                "email": "user@example.com",
                "display_name": "John Doe",
                "preferred_distance_unit": "km",
                "preferred_volume_unit": "liters",
                "timezone": "America/New_York",
                "created_at": "2025-01-15T10:00:00Z",
                "updated_at": "2025-01-15T10:00:00Z"
            }
        }


class UpdateUserPreferencesRequest(BaseModel):
    """Schema for updating user preferences.

    All fields are optional - only provided fields will be updated.
    """

    display_name: Optional[str] = Field(
        None,
        max_length=100,
        description="User's display name"
    )
    preferred_distance_unit: Optional[str] = Field(
        None,
        description="Preferred distance unit (km or mi)",
        pattern="^(km|mi)$"
    )
    preferred_volume_unit: Optional[str] = Field(
        None,
        description="Preferred volume unit (liters or gallons)",
        pattern="^(liters|gallons)$"
    )
    timezone: Optional[str] = Field(
        None,
        max_length=50,
        description="User's timezone (IANA format)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "display_name": "Updated Name",
                "preferred_distance_unit": "mi",
                "preferred_volume_unit": "gallons",
                "timezone": "America/Los_Angeles"
            }
        }


class AuthErrorResponse(BaseModel):
    """Schema for authentication error responses."""

    detail: str = Field(..., description="Error message")

    class Config:
        json_schema_extra = {
            "example": {
                "detail": "Invalid email or password"
            }
        }
