"""Vehicle model for tracking cars and vehicles.

This module defines the Vehicle SQLAlchemy model representing vehicles
owned by users for fuel tracking.

Based on data-model.md specifications.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from . import Base


class Vehicle(Base):
    """Vehicle model representing a car or vehicle being tracked.

    Attributes:
        id: Unique identifier (primary key)
        user_id: Owner of the vehicle (foreign key to User.id)
        name: User-provided label (required, e.g., "My Honda", "Work Truck")
        make: Manufacturer (optional, e.g., "Honda", "Toyota")
        model: Model name (optional, e.g., "Civic", "Camry")
        year: Model year (optional, must be >= 1900 and <= current_year + 1)
        fuel_type: Fuel type (optional, e.g., "Gasoline", "Diesel", "Electric")
        created_at: Vehicle creation timestamp
        updated_at: Last modification timestamp

    Relationships:
        user: Many-to-one relationship with User model
        fillups: One-to-many relationship with FillUp model

    Constraints:
        - name is required (cannot be empty)
        - user_id must reference existing User (foreign key constraint)
        - year >= 1900 AND year <= current_year + 1 (if provided)
        - Cascade delete: When vehicle deleted, delete all associated fill-ups

    Indexes:
        - PRIMARY KEY on id
        - INDEX on user_id (frequent queries: fetch all vehicles for a user)
        - COMPOSITE INDEX on (user_id, created_at) for vehicle list ordering
    """

    __tablename__ = "vehicles"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Foreign key to User
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Owner of the vehicle"
    )

    # Vehicle identification fields
    name = Column(
        String(100),
        nullable=False,
        comment="User-provided label (required)"
    )
    make = Column(
        String(50),
        nullable=True,
        comment="Manufacturer (e.g., 'Honda', 'Toyota')"
    )
    model = Column(
        String(50),
        nullable=True,
        comment="Model name (e.g., 'Civic', 'Camry')"
    )
    year = Column(
        Integer,
        nullable=True,
        comment="Model year (e.g., 2020)"
    )
    fuel_type = Column(
        String(30),
        nullable=True,
        comment="Fuel type (e.g., 'Gasoline', 'Diesel', 'Electric')"
    )

    # Timestamps
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="Vehicle creation timestamp"
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="Last modification timestamp"
    )

    # Relationships
    # Many Vehicles belong to one User (N:1)
    user = relationship(
        "User",
        back_populates="vehicles",
        lazy="select"
    )

    # One Vehicle has many FillUps (1:N)
    # Cascade delete: When vehicle deleted, delete all associated fill-ups
    fillups = relationship(
        "FillUp",
        back_populates="vehicle",
        cascade="all, delete-orphan",
        lazy="select",
        order_by="FillUp.date.desc(), FillUp.odometer_reading.desc()"
    )

    # Table constraints
    __table_args__ = (
        CheckConstraint(
            "year >= 1900",
            name="check_year_minimum"
        ),
        # Note: CHECK constraint for year <= current_year + 1 is handled at application layer
        # due to SQLite limitations with dynamic values
    )

    def __repr__(self):
        """String representation of Vehicle."""
        return f"<Vehicle(id={self.id}, name='{self.name}', make='{self.make}', model='{self.model}', year={self.year})>"

    def to_dict(self):
        """Convert Vehicle to dictionary.

        Returns:
            Dictionary representation of Vehicle
        """
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "make": self.make,
            "model": self.model,
            "year": self.year,
            "fuel_type": self.fuel_type,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
