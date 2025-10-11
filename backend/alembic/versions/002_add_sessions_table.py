"""Add sessions table for persistent session storage

Revision ID: 002
Revises: 001
Create Date: 2025-10-11 18:30:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add sessions table for database-backed session storage."""
    op.create_table(
        'sessions',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('session_token', sa.String(length=64), nullable=False, comment='Unique session token'),
        sa.Column('user_id', sa.Integer(), nullable=False, comment='Associated user'),
        sa.Column('expires_at', sa.DateTime(), nullable=False, comment='Session expiration timestamp'),
        sa.Column('created_at', sa.DateTime(), nullable=False, comment='Session creation timestamp'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create indexes
    op.create_index(op.f('ix_sessions_id'), 'sessions', ['id'], unique=False)
    op.create_index(op.f('ix_sessions_session_token'), 'sessions', ['session_token'], unique=True)
    op.create_index(op.f('ix_sessions_user_id'), 'sessions', ['user_id'], unique=False)
    op.create_index(op.f('ix_sessions_expires_at'), 'sessions', ['expires_at'], unique=False)


def downgrade() -> None:
    """Remove sessions table."""
    op.drop_index(op.f('ix_sessions_expires_at'), table_name='sessions')
    op.drop_index(op.f('ix_sessions_user_id'), table_name='sessions')
    op.drop_index(op.f('ix_sessions_session_token'), table_name='sessions')
    op.drop_index(op.f('ix_sessions_id'), table_name='sessions')
    op.drop_table('sessions')
