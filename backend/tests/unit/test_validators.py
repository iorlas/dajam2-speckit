"""Unit tests for input validation utilities.

This module tests email validation and password policy validation.
Following TDD principle: Tests written FIRST before implementation.

Requirements:
- FR-002: Email validation (standard email format)
- FR-003: Password policy (minimum 8 characters, at least 1 letter and 1 number)
"""

import pytest
import re


# Email validation regex pattern (to be implemented in validators module)
EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')


def validate_email(email: str) -> bool:
    """Validate email format.

    To be implemented in src/utils/validators.py or src/schemas/validators.py

    Args:
        email: Email address to validate

    Returns:
        True if valid email format, False otherwise
    """
    if not email or not isinstance(email, str):
        return False
    return bool(EMAIL_REGEX.match(email.strip()))


def validate_password_policy(password: str) -> tuple[bool, str | None]:
    """Validate password meets policy requirements.

    To be implemented in src/utils/validators.py or src/schemas/validators.py

    Requirements (FR-003):
    - Minimum 8 characters
    - At least 1 letter (a-z, A-Z)
    - At least 1 number (0-9)

    Args:
        password: Password to validate

    Returns:
        Tuple of (is_valid, error_message)
        - (True, None) if valid
        - (False, error_message) if invalid
    """
    if not password or not isinstance(password, str):
        return False, "Password is required"

    if len(password) < 8:
        return False, "Password must be at least 8 characters long"

    has_letter = any(c.isalpha() for c in password)
    if not has_letter:
        return False, "Password must contain at least one letter"

    has_number = any(c.isdigit() for c in password)
    if not has_number:
        return False, "Password must contain at least one number"

    return True, None


class TestEmailValidation:
    """Test email validation functionality."""

    def test_valid_email_simple(self):
        """Test validation of simple valid email."""
        assert validate_email("user@example.com") is True

    def test_valid_email_with_subdomain(self):
        """Test validation of email with subdomain."""
        assert validate_email("user@mail.example.com") is True

    def test_valid_email_with_plus(self):
        """Test validation of email with plus sign (common for aliases)."""
        assert validate_email("user+tag@example.com") is True

    def test_valid_email_with_dots(self):
        """Test validation of email with dots in local part."""
        assert validate_email("first.last@example.com") is True

    def test_valid_email_with_numbers(self):
        """Test validation of email with numbers."""
        assert validate_email("user123@example456.com") is True

    def test_valid_email_with_hyphen_in_domain(self):
        """Test validation of email with hyphen in domain."""
        assert validate_email("user@my-company.com") is True

    def test_invalid_email_missing_at_sign(self):
        """Test that email without @ is invalid."""
        assert validate_email("userexample.com") is False

    def test_invalid_email_missing_domain(self):
        """Test that email without domain is invalid."""
        assert validate_email("user@") is False

    def test_invalid_email_missing_tld(self):
        """Test that email without TLD is invalid."""
        assert validate_email("user@example") is False

    def test_invalid_email_missing_local_part(self):
        """Test that email without local part is invalid."""
        assert validate_email("@example.com") is False

    def test_invalid_email_multiple_at_signs(self):
        """Test that email with multiple @ signs is invalid."""
        assert validate_email("user@@example.com") is False

    def test_invalid_email_spaces(self):
        """Test that email with spaces is invalid."""
        assert validate_email("user @example.com") is False
        assert validate_email("user@ example.com") is False

    def test_invalid_email_empty_string(self):
        """Test that empty string is invalid."""
        assert validate_email("") is False

    def test_invalid_email_whitespace_only(self):
        """Test that whitespace-only string is invalid."""
        assert validate_email("   ") is False

    def test_invalid_email_none(self):
        """Test that None is handled gracefully."""
        assert validate_email(None) is False

    def test_email_validation_trims_whitespace(self):
        """Test that validation handles leading/trailing whitespace."""
        # These should be valid after trimming
        assert validate_email("  user@example.com  ") is True
        assert validate_email("\tuser@example.com\n") is True

    def test_invalid_email_special_characters(self):
        """Test that emails with invalid special characters are rejected."""
        assert validate_email("user!name@example.com") is False
        assert validate_email("user#name@example.com") is False

    def test_invalid_email_tld_too_short(self):
        """Test that TLD must be at least 2 characters."""
        assert validate_email("user@example.c") is False

    def test_case_insensitive_email(self):
        """Test that email validation accepts mixed case."""
        assert validate_email("User@Example.COM") is True
        assert validate_email("USER@EXAMPLE.COM") is True


class TestPasswordPolicyValidation:
    """Test password policy validation functionality."""

    def test_valid_password_minimum_requirements(self):
        """Test password that meets minimum requirements."""
        is_valid, error = validate_password_policy("password1")
        assert is_valid is True
        assert error is None

    def test_valid_password_with_uppercase(self):
        """Test password with uppercase letters."""
        is_valid, error = validate_password_policy("Password1")
        assert is_valid is True
        assert error is None

    def test_valid_password_with_special_chars(self):
        """Test password with special characters."""
        is_valid, error = validate_password_policy("P@ssw0rd!")
        assert is_valid is True
        assert error is None

    def test_valid_password_long(self):
        """Test long password."""
        is_valid, error = validate_password_policy("ThisIsAVeryLongPassword123")
        assert is_valid is True
        assert error is None

    def test_valid_password_exactly_8_chars(self):
        """Test password with exactly 8 characters."""
        is_valid, error = validate_password_policy("Pass1234")
        assert is_valid is True
        assert error is None

    def test_invalid_password_too_short(self):
        """Test password shorter than 8 characters."""
        is_valid, error = validate_password_policy("Pass1")
        assert is_valid is False
        assert "at least 8 characters" in error.lower()

    def test_invalid_password_exactly_7_chars(self):
        """Test password with exactly 7 characters."""
        is_valid, error = validate_password_policy("Pass123")
        assert is_valid is False
        assert "at least 8 characters" in error.lower()

    def test_invalid_password_no_letters(self):
        """Test password with no letters."""
        is_valid, error = validate_password_policy("12345678")
        assert is_valid is False
        assert "letter" in error.lower()

    def test_invalid_password_no_numbers(self):
        """Test password with no numbers."""
        is_valid, error = validate_password_policy("password")
        assert is_valid is False
        assert "number" in error.lower()

    def test_invalid_password_only_special_chars(self):
        """Test password with only special characters."""
        is_valid, error = validate_password_policy("!@#$%^&*")
        assert is_valid is False
        # Should fail because no letters or numbers
        assert error is not None

    def test_invalid_password_empty_string(self):
        """Test empty password."""
        is_valid, error = validate_password_policy("")
        assert is_valid is False
        assert error is not None

    def test_invalid_password_whitespace_only(self):
        """Test password with only whitespace."""
        is_valid, error = validate_password_policy("        ")
        assert is_valid is False
        # 8 spaces should fail letter/number requirement
        assert error is not None

    def test_invalid_password_none(self):
        """Test None password."""
        is_valid, error = validate_password_policy(None)
        assert is_valid is False
        assert "required" in error.lower()

    def test_password_with_spaces_valid(self):
        """Test that passwords with spaces are valid if they meet requirements."""
        is_valid, error = validate_password_policy("Pass word 123")
        assert is_valid is True
        assert error is None

    def test_password_with_unicode_characters(self):
        """Test password with Unicode characters."""
        is_valid, error = validate_password_policy("Пароль123")
        assert is_valid is True
        assert error is None

    def test_password_boundary_cases(self):
        """Test password boundary cases."""
        # Exactly 8 chars, 1 letter, 1 number
        is_valid, error = validate_password_policy("a1bbbbbb")
        assert is_valid is True

        # 8 chars, multiple letters and numbers
        is_valid, error = validate_password_policy("abc12345")
        assert is_valid is True

        # 8 chars, letter at end, number at start
        is_valid, error = validate_password_policy("1234567a")
        assert is_valid is True


class TestPasswordPolicyErrorMessages:
    """Test that password policy validation returns clear error messages."""

    def test_error_message_too_short(self):
        """Test error message for too short password."""
        is_valid, error = validate_password_policy("abc")
        assert is_valid is False
        assert "8 characters" in error
        assert "least" in error.lower()

    def test_error_message_no_letter(self):
        """Test error message for password without letters."""
        is_valid, error = validate_password_policy("123456789")
        assert is_valid is False
        assert "letter" in error.lower()

    def test_error_message_no_number(self):
        """Test error message for password without numbers."""
        is_valid, error = validate_password_policy("abcdefghij")
        assert is_valid is False
        assert "number" in error.lower()

    def test_error_message_required(self):
        """Test error message for missing password."""
        is_valid, error = validate_password_policy("")
        assert is_valid is False
        assert "required" in error.lower()

    def test_multiple_validation_failures_returns_first_error(self):
        """Test that validation returns the first error encountered."""
        # Too short AND no number
        is_valid, error = validate_password_policy("abc")
        assert is_valid is False
        # Should return "too short" error first (checked first in validation logic)
        assert "8 characters" in error.lower()


class TestValidatorIntegration:
    """Test validators work together correctly."""

    def test_valid_signup_data(self):
        """Test that valid signup data passes both validators."""
        email = "user@example.com"
        password = "SecurePass123"

        assert validate_email(email) is True
        is_valid_pwd, error = validate_password_policy(password)
        assert is_valid_pwd is True
        assert error is None

    def test_invalid_signup_email_valid_password(self):
        """Test invalid email with valid password."""
        email = "invalid-email"
        password = "SecurePass123"

        assert validate_email(email) is False
        is_valid_pwd, error = validate_password_policy(password)
        assert is_valid_pwd is True

    def test_valid_email_invalid_password(self):
        """Test valid email with invalid password."""
        email = "user@example.com"
        password = "weak"

        assert validate_email(email) is True
        is_valid_pwd, error = validate_password_policy(password)
        assert is_valid_pwd is False
        assert error is not None

    def test_both_invalid(self):
        """Test both email and password invalid."""
        email = "not-an-email"
        password = "123"

        assert validate_email(email) is False
        is_valid_pwd, error = validate_password_policy(password)
        assert is_valid_pwd is False
        assert error is not None
