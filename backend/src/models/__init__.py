"""SQLAlchemy declarative base and model imports.

This module provides the declarative base for all SQLAlchemy models
and exports all model classes for easy importing.
"""

from sqlalchemy.ext.declarative import declarative_base

# Declarative base for all ORM models
Base = declarative_base()

# Import all models for easy access and Alembic autogenerate
from .user import User, DistanceUnit, VolumeUnit
from .vehicle import Vehicle
from .fillup import FillUp
from .session import Session

__all__ = ["Base", "User", "Vehicle", "FillUp", "Session", "DistanceUnit", "VolumeUnit"]
