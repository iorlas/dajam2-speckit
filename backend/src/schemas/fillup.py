"""Pydantic schemas for fill-ups.

This module defines request and response schemas for fill-up endpoints:
- CreateFillUpRequest: Create new fill-up payload
- UpdateFillUpRequest: Update existing fill-up payload
- FillUpResponse: Fill-up data returned in responses (includes calculated metrics)
- PaginatedFillUpsResponse: Paginated list of fill-ups

Based on OpenAPI contract specifications and data-model.md.
"""

from typing import Optional
from pydantic import BaseModel, Field, field_validator
from datetime import datetime, date as DateType
from decimal import Decimal


class CreateFillUpRequest(BaseModel):
    """Schema for creating a new fill-up entry.

    Required fields:
    - vehicle_id, date, odometer_reading, station_name, fuel_brand, fuel_grade,
      quantity_liters, total_amount_usd

    Optional fields:
    - notes (max 500 characters)

    Validation:
    - odometer_reading >= 0 (and > previous reading for same vehicle, checked in service)
    - quantity_liters > 0
    - total_amount_usd > 0
    - date <= today
    - notes <= 500 characters
    """

    vehicle_id: int = Field(
        ...,
        gt=0,
        description="ID of vehicle for this fill-up",
        examples=[1, 2, 3]
    )
    date: DateType = Field(
        ...,
        description="Fill-up date (cannot be in the future)",
        examples=["2025-10-01", "2025-09-15"]
    )
    odometer_reading: int = Field(
        ...,
        ge=0,
        description="Odometer value in kilometers (must be greater than previous for same vehicle)",
        examples=[45000, 45450, 50000]
    )
    station_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Gas station name/location",
        examples=["Shell Downtown", "BP Highway", "Costco Fuel"]
    )
    fuel_brand: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Fuel brand name (free text)",
        examples=["Shell", "BP", "Exxon", "Chevron"]
    )
    fuel_grade: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Fuel grade (free text)",
        examples=["Regular", "Premium", "Diesel", "91 Octane"]
    )
    quantity_liters: Decimal = Field(
        ...,
        gt=0,
        max_digits=10,
        decimal_places=2,
        description="Fuel volume in liters (2 decimal places, must be > 0)",
        examples=[40.00, 38.50, 45.75]
    )
    total_amount_usd: Decimal = Field(
        ...,
        gt=0,
        max_digits=10,
        decimal_places=2,
        description="Total cost in USD (2 decimal places, must be > 0)",
        examples=[50.00, 55.50, 60.25]
    )
    notes: Optional[str] = Field(
        None,
        max_length=500,
        description="Optional user notes (max 500 characters)",
        examples=["First fill-up for tracking", "Premium fuel for highway trip"]
    )

    @field_validator("date")
    @classmethod
    def validate_date_not_future(cls, v: DateType) -> DateType:
        """Validate date is not in the future."""
        if v > DateType.today():
            raise ValueError("Fill-up date cannot be in the future")
        return v

    @field_validator("station_name", "fuel_brand", "fuel_grade")
    @classmethod
    def validate_required_strings(cls, v: str) -> str:
        """Validate required string fields are not empty after stripping."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty or whitespace only")
        return v.strip()

    @field_validator("notes")
    @classmethod
    def validate_notes(cls, v: Optional[str]) -> Optional[str]:
        """Validate notes length and strip whitespace."""
        if v is not None:
            if len(v) > 500:
                raise ValueError("Notes cannot exceed 500 characters")
            stripped = v.strip()
            return stripped if stripped else None
        return v

    @field_validator("quantity_liters", "total_amount_usd")
    @classmethod
    def validate_positive_decimals(cls, v: Decimal) -> Decimal:
        """Validate decimal fields are positive."""
        if v <= 0:
            raise ValueError("Value must be greater than 0")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "vehicle_id": 1,
                "date": "2025-10-01",
                "odometer_reading": 45450,
                "station_name": "BP Highway",
                "fuel_brand": "BP",
                "fuel_grade": "Premium",
                "quantity_liters": 38.50,
                "total_amount_usd": 55.00,
                "notes": "Premium fuel for highway trip"
            }
        }


class UpdateFillUpRequest(BaseModel):
    """Schema for updating an existing fill-up entry.

    All fields are optional - only provided fields will be updated.
    Same validation rules as CreateFillUpRequest apply to provided fields.
    """

    date: Optional[DateType] = Field(
        None,
        description="Fill-up date (cannot be in the future)"
    )
    odometer_reading: Optional[int] = Field(
        None,
        ge=0,
        description="Odometer value in kilometers"
    )
    station_name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="Gas station name/location"
    )
    fuel_brand: Optional[str] = Field(
        None,
        min_length=1,
        max_length=50,
        description="Fuel brand name"
    )
    fuel_grade: Optional[str] = Field(
        None,
        min_length=1,
        max_length=50,
        description="Fuel grade"
    )
    quantity_liters: Optional[Decimal] = Field(
        None,
        gt=0,
        max_digits=10,
        decimal_places=2,
        description="Fuel volume in liters (must be > 0)"
    )
    total_amount_usd: Optional[Decimal] = Field(
        None,
        gt=0,
        max_digits=10,
        decimal_places=2,
        description="Total cost in USD (must be > 0)"
    )
    notes: Optional[str] = Field(
        None,
        max_length=500,
        description="Optional user notes"
    )

    @field_validator("date")
    @classmethod
    def validate_date_not_future(cls, v: Optional[DateType]) -> Optional[DateType]:
        """Validate date is not in the future."""
        if v is not None and v > DateType.today():
            raise ValueError("Fill-up date cannot be in the future")
        return v

    @field_validator("station_name", "fuel_brand", "fuel_grade")
    @classmethod
    def validate_optional_strings(cls, v: Optional[str]) -> Optional[str]:
        """Validate optional string fields are not empty after stripping."""
        if v is not None:
            if not v or not v.strip():
                raise ValueError("Field cannot be empty or whitespace only")
            return v.strip()
        return v

    @field_validator("notes")
    @classmethod
    def validate_notes(cls, v: Optional[str]) -> Optional[str]:
        """Validate notes length and strip whitespace."""
        if v is not None:
            if len(v) > 500:
                raise ValueError("Notes cannot exceed 500 characters")
            stripped = v.strip()
            return stripped if stripped else None
        return v

    @field_validator("quantity_liters", "total_amount_usd")
    @classmethod
    def validate_positive_decimals(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Validate decimal fields are positive if provided."""
        if v is not None and v <= 0:
            raise ValueError("Value must be greater than 0")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "date": "2025-10-02",
                "odometer_reading": 45500,
                "notes": "Updated notes"
            }
        }


class FillUpResponse(BaseModel):
    """Schema for fill-up data in responses.

    This schema is used for:
    - Create fill-up response
    - Update fill-up response
    - Get fill-up response
    - List fill-ups response items

    Includes calculated metrics:
    - distance_since_last: Distance traveled since previous fill-up (km), null if first entry
    - unit_price: Price per liter (USD/L)
    - consumption_metric: Fuel consumption in L/100km, null if first entry or distance=0
    - consumption_imperial: Fuel efficiency in MPG, null if first entry or distance=0
    - cost_per_km: Cost per km (USD/km), null if distance=0
    - cost_per_mile: Cost per mile (USD/mi), null if distance=0
    """

    # Database fields
    id: int = Field(..., description="Fill-up's unique identifier")
    vehicle_id: int = Field(..., description="Associated vehicle ID")
    date: DateType = Field(..., description="Fill-up date")
    odometer_reading: int = Field(..., description="Odometer value in kilometers")
    station_name: str = Field(..., description="Gas station name/location")
    fuel_brand: str = Field(..., description="Fuel brand name")
    fuel_grade: str = Field(..., description="Fuel grade")
    quantity_liters: Decimal = Field(..., description="Fuel volume in liters")
    total_amount_usd: Decimal = Field(..., description="Total cost in USD")
    notes: Optional[str] = Field(None, description="Optional user notes")
    created_at: datetime = Field(..., description="Entry creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    # Calculated metrics (computed in service layer)
    distance_since_last: Optional[int] = Field(
        None,
        description="Distance traveled since previous fill-up (km), null if first entry"
    )
    unit_price: Optional[Decimal] = Field(
        None,
        description="Price per liter (USD/L)"
    )
    consumption_metric: Optional[Decimal] = Field(
        None,
        description="Fuel consumption in L/100km, null if first entry or distance=0"
    )
    consumption_imperial: Optional[Decimal] = Field(
        None,
        description="Fuel efficiency in MPG, null if first entry or distance=0"
    )
    cost_per_km: Optional[Decimal] = Field(
        None,
        description="Cost per km (USD/km), null if distance=0"
    )
    cost_per_mile: Optional[Decimal] = Field(
        None,
        description="Cost per mile (USD/mi), null if distance=0"
    )

    class Config:
        from_attributes = True  # Allows creating from ORM models
        json_schema_extra = {
            "example": {
                "id": 2,
                "vehicle_id": 1,
                "date": "2025-10-01",
                "odometer_reading": 45450,
                "station_name": "BP Highway",
                "fuel_brand": "BP",
                "fuel_grade": "Premium",
                "quantity_liters": 38.50,
                "total_amount_usd": 55.00,
                "notes": None,
                "created_at": "2025-10-01T07:15:00Z",
                "updated_at": "2025-10-01T07:15:00Z",
                "distance_since_last": 450,
                "unit_price": 1.43,
                "consumption_metric": 8.6,
                "consumption_imperial": 27.4,
                "cost_per_km": 0.12,
                "cost_per_mile": 0.20
            }
        }


class PaginatedFillUpsResponse(BaseModel):
    """Schema for paginated list of fill-ups response.

    Used for GET /fillups endpoint with pagination support.
    """

    items: list[FillUpResponse] = Field(
        default_factory=list,
        description="List of fill-ups for current page"
    )
    total: int = Field(..., description="Total number of fill-ups matching filters")
    page: int = Field(..., description="Current page number (1-indexed)")
    limit: int = Field(..., description="Entries per page")
    total_pages: int = Field(..., description="Total number of pages")

    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": 2,
                        "vehicle_id": 1,
                        "date": "2025-10-01",
                        "odometer_reading": 45450,
                        "station_name": "BP Highway",
                        "fuel_brand": "BP",
                        "fuel_grade": "Premium",
                        "quantity_liters": 38.50,
                        "total_amount_usd": 55.00,
                        "notes": None,
                        "created_at": "2025-10-01T07:15:00Z",
                        "updated_at": "2025-10-01T07:15:00Z",
                        "distance_since_last": 450,
                        "unit_price": 1.43,
                        "consumption_metric": 8.6,
                        "consumption_imperial": 27.4,
                        "cost_per_km": 0.12,
                        "cost_per_mile": 0.20
                    }
                ],
                "total": 150,
                "page": 1,
                "limit": 25,
                "total_pages": 6
            }
        }


class FillUpErrorResponse(BaseModel):
    """Schema for fill-up error responses."""

    detail: str = Field(..., description="Error message")
    correlation_id: Optional[str] = Field(None, description="Correlation ID for tracking")

    class Config:
        json_schema_extra = {
            "example": {
                "detail": "Odometer reading must be greater than previous reading (45,450 km)",
                "correlation_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }


class DeleteFillUpResponse(BaseModel):
    """Schema for successful fill-up deletion response."""

    message: str = Field(..., description="Success message")
    deleted_fillup_id: int = Field(..., description="ID of deleted fill-up")
    recalculated_count: int = Field(
        default=0,
        description="Number of subsequent fill-ups recalculated"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Fill-up deleted successfully",
                "deleted_fillup_id": 5,
                "recalculated_count": 3
            }
        }
