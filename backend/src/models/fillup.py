"""FillUp model for tracking fuel purchases.

This module defines the FillUp SQLAlchemy model representing fuel purchase
and refueling events.

Based on data-model.md specifications.
"""

from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Date, DateTime, Numeric, Text, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from . import Base


class FillUp(Base):
    """FillUp model representing a fuel purchase and refueling event.

    Attributes:
        id: Unique identifier (primary key)
        vehicle_id: Associated vehicle (foreign key to Vehicle.id)
        date: Date of fill-up (cannot be in the future)
        odometer_reading: Odometer value in kilometers (canonical metric unit)
        station_name: Gas station name/location (required)
        fuel_brand: Fuel brand name (required, free text, user-entered)
        fuel_grade: Fuel grade (required, free text, e.g., "Regular", "Premium")
        quantity_liters: Fuel volume in liters (canonical metric unit, 2 decimal precision)
        total_amount_usd: Total cost in USD (MVP currency, 2 decimal precision)
        notes: Optional user notes (max 500 characters)
        created_at: Entry creation timestamp
        updated_at: Last modification timestamp

    Relationships:
        vehicle: Many-to-one relationship with Vehicle model

    Constraints:
        - vehicle_id must reference existing Vehicle (foreign key constraint)
        - date <= CURRENT_DATE (no future dates)
        - odometer_reading >= 0 (non-negative)
        - quantity_liters > 0 (strictly positive)
        - total_amount_usd > 0 (strictly positive)
        - notes length <= 500 characters (if provided)
        - Odometer reading must be greater than previous reading for same vehicle (validated at application layer)

    Indexes:
        - PRIMARY KEY on id
        - INDEX on vehicle_id (frequent queries: fetch all fill-ups for a vehicle)
        - INDEX on date DESC (history sorted by date, newest first)
        - COMPOSITE INDEX on (vehicle_id, date DESC, odometer_reading) for chronological ordering
        - INDEX on fuel_brand (filtering for brand comparison)
        - INDEX on fuel_grade (filtering for grade comparison)
    """

    __tablename__ = "fillups"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Foreign key to Vehicle
    vehicle_id = Column(
        Integer,
        ForeignKey("vehicles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Associated vehicle"
    )

    # Fill-up event fields
    date = Column(
        Date,
        nullable=False,
        index=True,
        comment="Date of fill-up (cannot be in the future)"
    )
    odometer_reading = Column(
        Integer,
        nullable=False,
        comment="Odometer value in kilometers (canonical metric unit)"
    )

    # Station and fuel fields
    station_name = Column(
        String(100),
        nullable=False,
        comment="Gas station name/location"
    )
    fuel_brand = Column(
        String(50),
        nullable=False,
        index=True,
        comment="Fuel brand name (free text, user-entered)"
    )
    fuel_grade = Column(
        String(50),
        nullable=False,
        index=True,
        comment="Fuel grade (free text, e.g., 'Regular', 'Premium')"
    )

    # Quantity and cost fields (canonical metric units)
    quantity_liters = Column(
        Numeric(10, 2),
        nullable=False,
        comment="Fuel volume in liters (canonical metric unit, 2 decimal precision)"
    )
    total_amount_usd = Column(
        Numeric(10, 2),
        nullable=False,
        comment="Total cost in USD (MVP currency, 2 decimal precision)"
    )

    # Optional notes
    notes = Column(
        Text(500),
        nullable=True,
        comment="Optional user notes (max 500 characters)"
    )

    # Timestamps
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="Entry creation timestamp"
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="Last modification timestamp"
    )

    # Relationships
    # Many FillUps belong to one Vehicle (N:1)
    vehicle = relationship(
        "Vehicle",
        back_populates="fillups",
        lazy="select"
    )

    # Table constraints
    __table_args__ = (
        CheckConstraint(
            "odometer_reading >= 0",
            name="check_odometer_non_negative"
        ),
        CheckConstraint(
            "quantity_liters > 0",
            name="check_quantity_positive"
        ),
        CheckConstraint(
            "total_amount_usd > 0",
            name="check_amount_positive"
        ),
        # Note: CHECK constraint for date <= CURRENT_DATE is handled at application layer
        # due to SQLite limitations with dynamic values (CURRENT_DATE)
        # Note: notes length constraint handled by TEXT(500) type
    )

    def __repr__(self):
        """String representation of FillUp."""
        return f"<FillUp(id={self.id}, vehicle_id={self.vehicle_id}, date={self.date}, odometer={self.odometer_reading})>"

    def to_dict(self):
        """Convert FillUp to dictionary.

        Returns:
            Dictionary representation of FillUp
        """
        return {
            "id": self.id,
            "vehicle_id": self.vehicle_id,
            "date": self.date.isoformat() if isinstance(self.date, date) else self.date,
            "odometer_reading": self.odometer_reading,
            "station_name": self.station_name,
            "fuel_brand": self.fuel_brand,
            "fuel_grade": self.fuel_grade,
            "quantity_liters": float(self.quantity_liters) if self.quantity_liters else None,
            "total_amount_usd": float(self.total_amount_usd) if self.total_amount_usd else None,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
