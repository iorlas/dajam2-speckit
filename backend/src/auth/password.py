"""Password hashing and verification utilities.

This module provides secure password hashing using bcrypt.
Never store plain text passwords - always hash before storing.
"""

import bcrypt


def hash_password(password: str) -> str:
    """Hash a plain text password using bcrypt.

    Args:
        password: Plain text password to hash

    Returns:
        Hashed password as a string (bcrypt hash includes salt)

    Example:
        hashed = hash_password("mySecureP@ssw0rd")
        # Returns: "$2b$12$..."
    """
    # Generate salt and hash password
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain text password against a hashed password.

    Args:
        plain_password: Plain text password from user input
        hashed_password: Hashed password from database

    Returns:
        True if password matches, False otherwise

    Example:
        is_valid = verify_password("mySecureP@ssw0rd", stored_hash)
        if is_valid:
            # Allow login
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    except (ValueError, AttributeError):
        # Invalid hash format or encoding issues
        return False
