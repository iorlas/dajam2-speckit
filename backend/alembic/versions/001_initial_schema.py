"""Initial schema: Create users, vehicles, and fillups tables

Revision ID: 001_initial_schema
Revises:
Create Date: 2025-10-11 12:00:00.000000

This migration creates the initial database schema for the Fuel Tracker MVP:
- users table: User accounts with authentication and preferences
- vehicles table: Vehicles tracked by users
- fillups table: Fuel fill-up entries for vehicles

All tables include appropriate constraints, foreign keys, and indexes
as specified in data-model.md.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create users, vehicles, and fillups tables."""

    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('email', sa.String(length=255), nullable=False, comment='Login identifier, validated email format'),
        sa.Column('password_hash', sa.String(length=255), nullable=False, comment='Bcrypt/Argon2 hashed password, never plain text'),
        sa.Column('display_name', sa.String(length=100), nullable=True, comment="User's preferred name for display"),
        sa.Column('preferred_distance_unit', sa.Enum('km', 'mi', name='distanceunit'), nullable=False, server_default='km', comment='Display preference for distances (km/mi)'),
        sa.Column('preferred_volume_unit', sa.Enum('liters', 'gallons', name='volumeunit'), nullable=False, server_default='liters', comment='Display preference for fuel volumes (liters/gallons)'),
        sa.Column('timezone', sa.String(length=50), nullable=False, server_default='UTC', comment="User's timezone for date/time display (IANA format)"),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP'), comment='Account creation timestamp'),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP'), comment='Last modification timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
        comment='User accounts with authentication credentials and preferences'
    )

    # Create indexes for users table
    op.create_index('ix_users_id', 'users', ['id'], unique=False)
    op.create_index('ix_users_email', 'users', ['email'], unique=True)

    # Create vehicles table
    op.create_table(
        'vehicles',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('user_id', sa.Integer(), nullable=False, comment='Owner of the vehicle'),
        sa.Column('name', sa.String(length=100), nullable=False, comment='User-provided label (required)'),
        sa.Column('make', sa.String(length=50), nullable=True, comment="Manufacturer (e.g., 'Honda', 'Toyota')"),
        sa.Column('model', sa.String(length=50), nullable=True, comment="Model name (e.g., 'Civic', 'Camry')"),
        sa.Column('year', sa.Integer(), nullable=True, comment='Model year (e.g., 2020)'),
        sa.Column('fuel_type', sa.String(length=30), nullable=True, comment="Fuel type (e.g., 'Gasoline', 'Diesel', 'Electric')"),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP'), comment='Vehicle creation timestamp'),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP'), comment='Last modification timestamp'),
        sa.CheckConstraint('year >= 1900', name='check_year_minimum'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment='Vehicles tracked by users for fuel consumption monitoring'
    )

    # Create indexes for vehicles table
    op.create_index('ix_vehicles_id', 'vehicles', ['id'], unique=False)
    op.create_index('ix_vehicles_user_id', 'vehicles', ['user_id'], unique=False)
    op.create_index('ix_vehicles_user_id_created_at', 'vehicles', ['user_id', 'created_at'], unique=False)

    # Create fillups table
    op.create_table(
        'fillups',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('vehicle_id', sa.Integer(), nullable=False, comment='Associated vehicle'),
        sa.Column('date', sa.Date(), nullable=False, comment='Date of fill-up (cannot be in the future)'),
        sa.Column('odometer_reading', sa.Integer(), nullable=False, comment='Odometer value in kilometers (canonical metric unit)'),
        sa.Column('station_name', sa.String(length=100), nullable=False, comment='Gas station name/location'),
        sa.Column('fuel_brand', sa.String(length=50), nullable=False, comment='Fuel brand name (free text, user-entered)'),
        sa.Column('fuel_grade', sa.String(length=50), nullable=False, comment="Fuel grade (free text, e.g., 'Regular', 'Premium')"),
        sa.Column('quantity_liters', sa.Numeric(precision=10, scale=2), nullable=False, comment='Fuel volume in liters (canonical metric unit, 2 decimal precision)'),
        sa.Column('total_amount_usd', sa.Numeric(precision=10, scale=2), nullable=False, comment='Total cost in USD (MVP currency, 2 decimal precision)'),
        sa.Column('notes', sa.Text(), nullable=True, comment='Optional user notes (max 500 characters)'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP'), comment='Entry creation timestamp'),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP'), comment='Last modification timestamp'),
        sa.CheckConstraint('odometer_reading >= 0', name='check_odometer_non_negative'),
        sa.CheckConstraint('quantity_liters > 0', name='check_quantity_positive'),
        sa.CheckConstraint('total_amount_usd > 0', name='check_amount_positive'),
        sa.ForeignKeyConstraint(['vehicle_id'], ['vehicles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        comment='Fuel fill-up entries for tracking consumption and costs'
    )

    # Create indexes for fillups table
    op.create_index('ix_fillups_id', 'fillups', ['id'], unique=False)
    op.create_index('ix_fillups_vehicle_id', 'fillups', ['vehicle_id'], unique=False)
    op.create_index('ix_fillups_date', 'fillups', ['date'], unique=False)
    op.create_index('ix_fillups_fuel_brand', 'fillups', ['fuel_brand'], unique=False)
    op.create_index('ix_fillups_fuel_grade', 'fillups', ['fuel_grade'], unique=False)
    op.create_index('ix_fillups_vehicle_id_date_odometer', 'fillups', ['vehicle_id', 'date', 'odometer_reading'], unique=False)


def downgrade() -> None:
    """Drop all tables in reverse order."""

    # Drop fillups table and its indexes
    op.drop_index('ix_fillups_vehicle_id_date_odometer', table_name='fillups')
    op.drop_index('ix_fillups_fuel_grade', table_name='fillups')
    op.drop_index('ix_fillups_fuel_brand', table_name='fillups')
    op.drop_index('ix_fillups_date', table_name='fillups')
    op.drop_index('ix_fillups_vehicle_id', table_name='fillups')
    op.drop_index('ix_fillups_id', table_name='fillups')
    op.drop_table('fillups')

    # Drop vehicles table and its indexes
    op.drop_index('ix_vehicles_user_id_created_at', table_name='vehicles')
    op.drop_index('ix_vehicles_user_id', table_name='vehicles')
    op.drop_index('ix_vehicles_id', table_name='vehicles')
    op.drop_table('vehicles')

    # Drop users table and its indexes
    op.drop_index('ix_users_email', table_name='users')
    op.drop_index('ix_users_id', table_name='users')
    op.drop_table('users')

    # Drop enum types (if database supports them, e.g., PostgreSQL)
    # SQLite doesn't have enum types, so these are no-ops for SQLite
    op.execute('DROP TYPE IF EXISTS distanceunit')
    op.execute('DROP TYPE IF EXISTS volumeunit')
