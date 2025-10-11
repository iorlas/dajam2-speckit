"""Session model for persistent session storage.

This module defines the Session SQLAlchemy model for storing user sessions
in the database instead of in-memory.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from . import Base


class Session(Base):
    """Session model for storing user sessions in database.

    Attributes:
        id: Unique identifier (primary key)
        session_token: Unique session token (indexed for fast lookup)
        user_id: Associated user (foreign key to User.id)
        expires_at: Session expiration timestamp
        created_at: Session creation timestamp

    Relationships:
        user: Many-to-one relationship with User model

    Indexes:
        - PRIMARY KEY on id
        - UNIQUE INDEX on session_token (fast lookup during authentication)
        - INDEX on expires_at (for cleaning up expired sessions)
        - INDEX on user_id (for listing user's active sessions)
    """

    __tablename__ = "sessions"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Session token (unique, indexed)
    session_token = Column(
        String(64),
        unique=True,
        nullable=False,
        index=True,
        comment="Unique session token"
    )

    # Foreign key to User
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Associated user"
    )

    # Expiration timestamp
    expires_at = Column(
        DateTime,
        nullable=False,
        index=True,
        comment="Session expiration timestamp"
    )

    # Creation timestamp
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="Session creation timestamp"
    )

    # Relationships
    user = relationship(
        "User",
        back_populates="sessions",
        lazy="select"
    )

    def __repr__(self):
        """String representation of Session."""
        return f"<Session(id={self.id}, user_id={self.user_id}, expires_at={self.expires_at})>"

    def is_expired(self) -> bool:
        """Check if session has expired.

        Returns:
            True if session has expired, False otherwise
        """
        return datetime.utcnow() > self.expires_at
