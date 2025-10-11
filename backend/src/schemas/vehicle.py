"""Pydantic schemas for vehicles.

This module defines request and response schemas for vehicle endpoints:
- CreateVehicleRequest: Create new vehicle payload
- UpdateVehicleRequest: Update existing vehicle payload
- VehicleResponse: Vehicle data returned in responses

Based on OpenAPI contract specifications and data-model.md.
"""

from typing import Optional
from pydantic import BaseModel, Field, field_validator
from datetime import datetime


class CreateVehicleRequest(BaseModel):
    """Schema for creating a new vehicle.

    Required fields:
    - name: User-provided label for the vehicle

    Optional fields:
    - make, model, year, fuel_type
    """

    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="User-provided label for the vehicle (required)",
        examples=["My Honda Civic", "Work Truck"]
    )
    make: Optional[str] = Field(
        None,
        max_length=50,
        description="Vehicle manufacturer (optional)",
        examples=["Honda", "Toyota", "Ford"]
    )
    model: Optional[str] = Field(
        None,
        max_length=50,
        description="Vehicle model (optional)",
        examples=["Civic", "Camry", "F-150"]
    )
    year: Optional[int] = Field(
        None,
        ge=1900,
        description="Model year (optional, must be >= 1900 and <= current_year + 1)",
        examples=[2020, 2023, 2024]
    )
    fuel_type: Optional[str] = Field(
        None,
        max_length=30,
        description="Fuel type (optional)",
        examples=["Gasoline", "Diesel", "Electric", "Hybrid"]
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate vehicle name is not empty after stripping whitespace."""
        if not v or not v.strip():
            raise ValueError("Vehicle name cannot be empty or whitespace only")
        return v.strip()

    @field_validator("year")
    @classmethod
    def validate_year(cls, v: Optional[int]) -> Optional[int]:
        """Validate year is not in the future (beyond current_year + 1)."""
        if v is not None:
            from datetime import datetime
            current_year = datetime.now().year
            if v > current_year + 1:
                raise ValueError(f"Year cannot be more than one year in the future (max: {current_year + 1})")
        return v

    @field_validator("make", "model", "fuel_type")
    @classmethod
    def strip_optional_strings(cls, v: Optional[str]) -> Optional[str]:
        """Strip whitespace from optional string fields."""
        if v:
            stripped = v.strip()
            return stripped if stripped else None
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "name": "My Honda Civic",
                "make": "Honda",
                "model": "Civic",
                "year": 2020,
                "fuel_type": "Gasoline"
            }
        }


class UpdateVehicleRequest(BaseModel):
    """Schema for updating an existing vehicle.

    All fields are optional - only provided fields will be updated.
    """

    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="User-provided label for the vehicle"
    )
    make: Optional[str] = Field(
        None,
        max_length=50,
        description="Vehicle manufacturer"
    )
    model: Optional[str] = Field(
        None,
        max_length=50,
        description="Vehicle model"
    )
    year: Optional[int] = Field(
        None,
        ge=1900,
        description="Model year"
    )
    fuel_type: Optional[str] = Field(
        None,
        max_length=30,
        description="Fuel type"
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        """Validate vehicle name is not empty after stripping whitespace."""
        if v is not None:
            if not v or not v.strip():
                raise ValueError("Vehicle name cannot be empty or whitespace only")
            return v.strip()
        return v

    @field_validator("year")
    @classmethod
    def validate_year(cls, v: Optional[int]) -> Optional[int]:
        """Validate year is not in the future (beyond current_year + 1)."""
        if v is not None:
            from datetime import datetime
            current_year = datetime.now().year
            if v > current_year + 1:
                raise ValueError(f"Year cannot be more than one year in the future (max: {current_year + 1})")
        return v

    @field_validator("make", "model", "fuel_type")
    @classmethod
    def strip_optional_strings(cls, v: Optional[str]) -> Optional[str]:
        """Strip whitespace from optional string fields."""
        if v:
            stripped = v.strip()
            return stripped if stripped else None
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Updated Vehicle Name",
                "year": 2021
            }
        }


class VehicleResponse(BaseModel):
    """Schema for vehicle data in responses.

    This schema is used for:
    - Create vehicle response
    - Update vehicle response
    - Get vehicle response
    - List vehicles response (array of VehicleResponse)
    """

    id: int = Field(..., description="Vehicle's unique identifier")
    user_id: int = Field(..., description="Owner's user ID")
    name: str = Field(..., description="User-provided label for the vehicle")
    make: Optional[str] = Field(None, description="Vehicle manufacturer")
    model: Optional[str] = Field(None, description="Vehicle model")
    year: Optional[int] = Field(None, description="Model year")
    fuel_type: Optional[str] = Field(None, description="Fuel type")
    created_at: datetime = Field(..., description="Vehicle creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        from_attributes = True  # Allows creating from ORM models
        json_schema_extra = {
            "example": {
                "id": 1,
                "user_id": 1,
                "name": "My Honda Civic",
                "make": "Honda",
                "model": "Civic",
                "year": 2020,
                "fuel_type": "Gasoline",
                "created_at": "2025-01-15T10:05:00Z",
                "updated_at": "2025-01-15T10:05:00Z"
            }
        }


class VehicleListResponse(BaseModel):
    """Schema for list of vehicles response.

    Wrapper for consistency with paginated responses in future.
    For MVP, returns all vehicles without pagination.
    """

    vehicles: list[VehicleResponse] = Field(
        default_factory=list,
        description="List of user's vehicles"
    )
    total: int = Field(..., description="Total number of vehicles")

    class Config:
        json_schema_extra = {
            "example": {
                "vehicles": [
                    {
                        "id": 1,
                        "user_id": 1,
                        "name": "My Honda Civic",
                        "make": "Honda",
                        "model": "Civic",
                        "year": 2020,
                        "fuel_type": "Gasoline",
                        "created_at": "2025-01-15T10:05:00Z",
                        "updated_at": "2025-01-15T10:05:00Z"
                    },
                    {
                        "id": 2,
                        "user_id": 1,
                        "name": "Work Truck",
                        "make": "Ford",
                        "model": "F-150",
                        "year": 2018,
                        "fuel_type": "Diesel",
                        "created_at": "2025-01-16T08:00:00Z",
                        "updated_at": "2025-01-16T08:00:00Z"
                    }
                ],
                "total": 2
            }
        }


class VehicleErrorResponse(BaseModel):
    """Schema for vehicle error responses."""

    detail: str = Field(..., description="Error message")

    class Config:
        json_schema_extra = {
            "example": {
                "detail": "Vehicle not found or you don't have permission to access it"
            }
        }


class DeleteVehicleResponse(BaseModel):
    """Schema for successful vehicle deletion response."""

    message: str = Field(..., description="Success message")
    deleted_vehicle_id: int = Field(..., description="ID of deleted vehicle")
    deleted_fillups_count: int = Field(
        default=0,
        description="Number of fill-ups deleted (cascade)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Vehicle deleted successfully",
                "deleted_vehicle_id": 1,
                "deleted_fillups_count": 5
            }
        }
