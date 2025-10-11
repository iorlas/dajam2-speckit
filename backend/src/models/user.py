"""User model for authentication and user management.

This module defines the User SQLAlchemy model with authentication credentials
and display preferences.

Based on data-model.md specifications.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum
from . import Base


class DistanceUnit(str, enum.Enum):
    """Distance unit preferences."""
    KM = "km"
    MI = "mi"


class VolumeUnit(str, enum.Enum):
    """Volume unit preferences."""
    LITERS = "liters"
    GALLONS = "gallons"


class User(Base):
    """User model representing a driver account.

    Attributes:
        id: Unique identifier (primary key)
        email: Login identifier, validated email format (unique)
        password_hash: Bcrypt/Argon2 hashed password (never plain text)
        display_name: User's preferred name for display (optional)
        preferred_distance_unit: Display preference for distances (km/mi)
        preferred_volume_unit: Display preference for fuel volumes (liters/gallons)
        timezone: User's timezone for date/time display (IANA format)
        created_at: Account creation timestamp
        updated_at: Last modification timestamp

    Relationships:
        vehicles: One-to-many relationship with Vehicle model

    Constraints:
        - email must be unique across all users
        - email must match standard email regex pattern (validated at application layer)
        - password must be hashed before storage (never plain text)

    Indexes:
        - PRIMARY KEY on id
        - UNIQUE INDEX on email
    """

    __tablename__ = "users"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Authentication fields
    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
        comment="Login identifier, validated email format"
    )
    password_hash = Column(
        String(255),
        nullable=False,
        comment="Bcrypt/Argon2 hashed password, never plain text"
    )

    # User profile fields
    display_name = Column(
        String(100),
        nullable=True,
        comment="User's preferred name for display"
    )

    # Preference fields
    preferred_distance_unit = Column(
        SQLEnum(DistanceUnit, values_callable=lambda x: [e.value for e in x]),
        nullable=False,
        default=DistanceUnit.KM,
        comment="Display preference for distances (km/mi)"
    )
    preferred_volume_unit = Column(
        SQLEnum(VolumeUnit, values_callable=lambda x: [e.value for e in x]),
        nullable=False,
        default=VolumeUnit.LITERS,
        comment="Display preference for fuel volumes (liters/gallons)"
    )
    timezone = Column(
        String(50),
        nullable=False,
        default="UTC",
        comment="User's timezone for date/time display (IANA format, e.g., 'America/New_York')"
    )

    # Timestamps
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="Account creation timestamp"
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="Last modification timestamp"
    )

    # Relationships
    # One User has many Vehicles (1:N)
    # Cascade delete: When user deleted, delete all associated vehicles and fill-ups
    vehicles = relationship(
        "Vehicle",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="select"
    )

    # One User has many Sessions (1:N)
    # Cascade delete: When user deleted, delete all associated sessions
    sessions = relationship(
        "Session",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="select"
    )

    def __repr__(self):
        """String representation of User."""
        return f"<User(id={self.id}, email='{self.email}', display_name='{self.display_name}')>"

    def to_dict(self, include_sensitive=False):
        """Convert User to dictionary.

        Args:
            include_sensitive: If True, include password_hash (use with caution)

        Returns:
            Dictionary representation of User (excludes password_hash by default)
        """
        user_dict = {
            "id": self.id,
            "email": self.email,
            "display_name": self.display_name,
            "preferred_distance_unit": self.preferred_distance_unit.value if self.preferred_distance_unit else "km",
            "preferred_volume_unit": self.preferred_volume_unit.value if self.preferred_volume_unit else "liters",
            "timezone": self.timezone,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

        if include_sensitive:
            user_dict["password_hash"] = self.password_hash

        return user_dict
