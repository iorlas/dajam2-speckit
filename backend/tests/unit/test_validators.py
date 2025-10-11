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


# User Story 2 Validation Functions (to be implemented)
# These are placeholder implementations for testing purposes


def validate_odometer_reading(odometer: int | None) -> tuple[bool, str | None]:
    """Validate odometer reading is non-negative integer.

    To be implemented in src/utils/validators.py or src/schemas/fillup.py

    Requirements (FR-031):
    - Must be non-negative (>= 0)
    - Must be an integer

    Args:
        odometer: Odometer reading in kilometers

    Returns:
        Tuple of (is_valid, error_message)
    """
    if odometer is None:
        return False, "Odometer reading is required"

    if not isinstance(odometer, int):
        return False, "Odometer reading must be an integer"

    if odometer < 0:
        return False, "Odometer reading must be non-negative"

    return True, None


def validate_positive_volume(volume: float | None) -> tuple[bool, str | None]:
    """Validate fuel volume is positive (> 0).

    To be implemented in src/utils/validators.py or src/schemas/fillup.py

    Requirements (FR-031):
    - Must be strictly positive (> 0)

    Args:
        volume: Fuel volume in liters

    Returns:
        Tuple of (is_valid, error_message)
    """
    if volume is None:
        return False, "Fuel volume is required"

    if not isinstance(volume, (int, float)):
        return False, "Fuel volume must be a number"

    if volume <= 0:
        return False, "Fuel volume must be greater than 0"

    return True, None


def validate_positive_amount(amount: float | None) -> tuple[bool, str | None]:
    """Validate payment amount is positive (> 0).

    To be implemented in src/utils/validators.py or src/schemas/fillup.py

    Requirements (FR-031):
    - Must be strictly positive (> 0)

    Args:
        amount: Payment amount in USD

    Returns:
        Tuple of (is_valid, error_message)
    """
    if amount is None:
        return False, "Payment amount is required"

    if not isinstance(amount, (int, float)):
        return False, "Payment amount must be a number"

    if amount <= 0:
        return False, "Payment amount must be greater than 0"

    return True, None


def validate_date_not_future(date_str: str | None) -> tuple[bool, str | None]:
    """Validate date is not in the future.

    To be implemented in src/utils/validators.py or src/schemas/fillup.py

    Requirements (FR-032):
    - Date cannot be beyond current date

    Args:
        date_str: Date string in ISO format (YYYY-MM-DD)

    Returns:
        Tuple of (is_valid, error_message)
    """
    from datetime import datetime, date

    if not date_str:
        return False, "Date is required"

    try:
        fillup_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return False, "Invalid date format (use YYYY-MM-DD)"

    if fillup_date > date.today():
        return False, "Date cannot be in the future"

    return True, None


def validate_notes_length(notes: str | None, max_length: int = 500) -> tuple[bool, str | None]:
    """Validate notes length does not exceed maximum.

    To be implemented in src/utils/validators.py or src/schemas/fillup.py

    Requirements (FR-024):
    - Maximum 500 characters

    Args:
        notes: Optional notes text
        max_length: Maximum allowed length (default 500)

    Returns:
        Tuple of (is_valid, error_message)
    """
    if notes is None or notes == "":
        return True, None  # Notes are optional

    if not isinstance(notes, str):
        return False, "Notes must be a string"

    if len(notes) > max_length:
        return False, f"Notes cannot exceed {max_length} characters"

    return True, None


# User Story 2: Unit Tests (T059-T063)


class TestOdometerValidation:
    """Test odometer reading validation (T059).

    Requirements:
    - FR-031: Odometer must be non-negative integer
    - Must be >= 0
    """

    def test_valid_odometer_zero(self):
        """Test odometer reading of 0 is valid."""
        is_valid, error = validate_odometer_reading(0)
        assert is_valid is True
        assert error is None

    def test_valid_odometer_positive(self):
        """Test positive odometer readings are valid."""
        is_valid, error = validate_odometer_reading(45000)
        assert is_valid is True
        assert error is None

    def test_valid_odometer_large_number(self):
        """Test large odometer values are valid."""
        is_valid, error = validate_odometer_reading(999999)
        assert is_valid is True
        assert error is None

    def test_invalid_odometer_negative(self):
        """Test negative odometer readings are invalid."""
        is_valid, error = validate_odometer_reading(-100)
        assert is_valid is False
        assert "non-negative" in error.lower()

    def test_invalid_odometer_none(self):
        """Test None odometer is invalid."""
        is_valid, error = validate_odometer_reading(None)
        assert is_valid is False
        assert "required" in error.lower()

    def test_invalid_odometer_float(self):
        """Test float odometer values are invalid (must be integer)."""
        is_valid, error = validate_odometer_reading(45000.5)
        assert is_valid is False
        assert "integer" in error.lower()

    def test_invalid_odometer_string(self):
        """Test string odometer values are invalid."""
        is_valid, error = validate_odometer_reading("45000")
        assert is_valid is False
        assert "integer" in error.lower()


class TestPositiveVolumeValidation:
    """Test positive volume validation (T060).

    Requirements:
    - FR-031: Volume must be strictly positive (> 0)
    """

    def test_valid_volume_decimal(self):
        """Test valid decimal volume."""
        is_valid, error = validate_positive_volume(38.50)
        assert is_valid is True
        assert error is None

    def test_valid_volume_integer(self):
        """Test valid integer volume."""
        is_valid, error = validate_positive_volume(40)
        assert is_valid is True
        assert error is None

    def test_valid_volume_small(self):
        """Test small positive volume."""
        is_valid, error = validate_positive_volume(0.01)
        assert is_valid is True
        assert error is None

    def test_valid_volume_large(self):
        """Test large volume."""
        is_valid, error = validate_positive_volume(200.0)
        assert is_valid is True
        assert error is None

    def test_invalid_volume_zero(self):
        """Test zero volume is invalid."""
        is_valid, error = validate_positive_volume(0)
        assert is_valid is False
        assert "greater than 0" in error.lower()

    def test_invalid_volume_negative(self):
        """Test negative volume is invalid."""
        is_valid, error = validate_positive_volume(-10.5)
        assert is_valid is False
        assert "greater than 0" in error.lower()

    def test_invalid_volume_none(self):
        """Test None volume is invalid."""
        is_valid, error = validate_positive_volume(None)
        assert is_valid is False
        assert "required" in error.lower()

    def test_invalid_volume_string(self):
        """Test string volume is invalid."""
        is_valid, error = validate_positive_volume("38.50")
        assert is_valid is False
        assert "number" in error.lower()


class TestPositiveAmountValidation:
    """Test positive amount validation (T061).

    Requirements:
    - FR-031: Amount must be strictly positive (> 0)
    """

    def test_valid_amount_decimal(self):
        """Test valid decimal amount."""
        is_valid, error = validate_positive_amount(55.00)
        assert is_valid is True
        assert error is None

    def test_valid_amount_integer(self):
        """Test valid integer amount."""
        is_valid, error = validate_positive_amount(50)
        assert is_valid is True
        assert error is None

    def test_valid_amount_small(self):
        """Test small positive amount."""
        is_valid, error = validate_positive_amount(0.01)
        assert is_valid is True
        assert error is None

    def test_valid_amount_large(self):
        """Test large amount."""
        is_valid, error = validate_positive_amount(500.99)
        assert is_valid is True
        assert error is None

    def test_invalid_amount_zero(self):
        """Test zero amount is invalid."""
        is_valid, error = validate_positive_amount(0)
        assert is_valid is False
        assert "greater than 0" in error.lower()

    def test_invalid_amount_negative(self):
        """Test negative amount is invalid."""
        is_valid, error = validate_positive_amount(-25.00)
        assert is_valid is False
        assert "greater than 0" in error.lower()

    def test_invalid_amount_none(self):
        """Test None amount is invalid."""
        is_valid, error = validate_positive_amount(None)
        assert is_valid is False
        assert "required" in error.lower()

    def test_invalid_amount_string(self):
        """Test string amount is invalid."""
        is_valid, error = validate_positive_amount("55.00")
        assert is_valid is False
        assert "number" in error.lower()


class TestDateValidation:
    """Test date not in future validation (T062).

    Requirements:
    - FR-032: Date cannot be in the future
    """

    def test_valid_date_today(self):
        """Test today's date is valid."""
        from datetime import date
        today = date.today().strftime("%Y-%m-%d")
        is_valid, error = validate_date_not_future(today)
        assert is_valid is True
        assert error is None

    def test_valid_date_past(self):
        """Test past dates are valid."""
        is_valid, error = validate_date_not_future("2025-01-15")
        assert is_valid is True
        assert error is None

    def test_valid_date_far_past(self):
        """Test dates far in the past are valid."""
        is_valid, error = validate_date_not_future("2020-01-01")
        assert is_valid is True
        assert error is None

    def test_invalid_date_future(self):
        """Test future dates are invalid."""
        is_valid, error = validate_date_not_future("2030-12-31")
        assert is_valid is False
        assert "future" in error.lower()

    def test_invalid_date_tomorrow(self):
        """Test tomorrow's date is invalid."""
        from datetime import date, timedelta
        tomorrow = (date.today() + timedelta(days=1)).strftime("%Y-%m-%d")
        is_valid, error = validate_date_not_future(tomorrow)
        assert is_valid is False
        assert "future" in error.lower()

    def test_invalid_date_format(self):
        """Test invalid date format."""
        is_valid, error = validate_date_not_future("01/15/2025")
        assert is_valid is False
        assert "format" in error.lower()

    def test_invalid_date_string(self):
        """Test invalid date string."""
        is_valid, error = validate_date_not_future("not-a-date")
        assert is_valid is False
        assert "format" in error.lower()

    def test_invalid_date_none(self):
        """Test None date is invalid."""
        is_valid, error = validate_date_not_future(None)
        assert is_valid is False
        assert "required" in error.lower()

    def test_invalid_date_empty_string(self):
        """Test empty string date is invalid."""
        is_valid, error = validate_date_not_future("")
        assert is_valid is False
        assert "required" in error.lower()


class TestNotesLengthValidation:
    """Test notes length validation (T063).

    Requirements:
    - FR-024: Maximum 500 characters
    """

    def test_valid_notes_short(self):
        """Test short notes are valid."""
        is_valid, error = validate_notes_length("First fill-up")
        assert is_valid is True
        assert error is None

    def test_valid_notes_empty(self):
        """Test empty notes are valid (optional field)."""
        is_valid, error = validate_notes_length("")
        assert is_valid is True
        assert error is None

    def test_valid_notes_none(self):
        """Test None notes are valid (optional field)."""
        is_valid, error = validate_notes_length(None)
        assert is_valid is True
        assert error is None

    def test_valid_notes_max_length(self):
        """Test notes at exactly 500 characters are valid."""
        notes = "a" * 500
        is_valid, error = validate_notes_length(notes)
        assert is_valid is True
        assert error is None

    def test_valid_notes_with_special_chars(self):
        """Test notes with special characters are valid."""
        is_valid, error = validate_notes_length("Premium fuel for highway trip! Cost: $55.00")
        assert is_valid is True
        assert error is None

    def test_valid_notes_multiline(self):
        """Test multiline notes are valid."""
        notes = "Line 1\nLine 2\nLine 3"
        is_valid, error = validate_notes_length(notes)
        assert is_valid is True
        assert error is None

    def test_invalid_notes_too_long(self):
        """Test notes exceeding 500 characters are invalid."""
        notes = "a" * 501
        is_valid, error = validate_notes_length(notes)
        assert is_valid is False
        assert "500" in error
        assert "exceed" in error.lower()

    def test_invalid_notes_much_too_long(self):
        """Test very long notes are invalid."""
        notes = "a" * 1000
        is_valid, error = validate_notes_length(notes)
        assert is_valid is False
        assert "500" in error

    def test_invalid_notes_wrong_type(self):
        """Test non-string notes are invalid."""
        is_valid, error = validate_notes_length(12345)
        assert is_valid is False
        assert "string" in error.lower()

    def test_notes_length_custom_max(self):
        """Test custom maximum length."""
        is_valid, error = validate_notes_length("test", max_length=3)
        assert is_valid is False
        assert "3" in error

        is_valid, error = validate_notes_length("abc", max_length=3)
        assert is_valid is True
        assert error is None


# User Story 3: Unit Tests for Odometer Monotonicity (T087)


def validate_odometer_monotonicity(current_odometer: int, previous_odometer: int | None) -> tuple[bool, str | None]:
    """Validate that odometer reading increases monotonically.

    To be implemented in src/services/fillup.py or src/utils/validators.py

    Requirements (FR-030):
    - New odometer reading must be strictly greater than previous reading
    - Monotonic: current_odometer > previous_odometer

    Args:
        current_odometer: Current odometer reading
        previous_odometer: Previous odometer reading (None if first fill-up)

    Returns:
        Tuple of (is_valid, error_message)
    """
    if previous_odometer is None:
        # First fill-up, no previous reading to compare
        return True, None

    if not isinstance(current_odometer, int) or not isinstance(previous_odometer, int):
        return False, "Odometer readings must be integers"

    if current_odometer <= previous_odometer:
        return False, f"Current odometer ({current_odometer} km) must be greater than previous odometer ({previous_odometer} km)"

    return True, None


class TestOdometerMonotonicityValidation:
    """Test odometer monotonicity validation (T087 - User Story 3).

    Requirements:
    - FR-030: Odometer must increase monotonically (new > previous)
    - Detects odometer rollback attempts
    - Detects identical odometer readings
    """

    def test_valid_monotonic_increase(self):
        """Test normal case where odometer increases."""
        current = 15000
        previous = 14500

        is_valid, error = validate_odometer_monotonicity(current, previous)
        assert is_valid is True
        assert error is None

    def test_valid_small_increase(self):
        """Test small odometer increase (1 km)."""
        current = 10001
        previous = 10000

        is_valid, error = validate_odometer_monotonicity(current, previous)
        assert is_valid is True
        assert error is None

    def test_valid_large_increase(self):
        """Test large odometer increase."""
        current = 100000
        previous = 50000

        is_valid, error = validate_odometer_monotonicity(current, previous)
        assert is_valid is True
        assert error is None

    def test_valid_first_fillup_no_previous(self):
        """Test first fill-up (no previous reading)."""
        current = 15000
        previous = None

        is_valid, error = validate_odometer_monotonicity(current, previous)
        assert is_valid is True
        assert error is None

    def test_invalid_same_odometer(self):
        """Test identical odometer readings are invalid."""
        current = 15000
        previous = 15000

        is_valid, error = validate_odometer_monotonicity(current, previous)
        assert is_valid is False
        assert "greater than" in error.lower()
        assert "15000" in error

    def test_invalid_odometer_decrease(self):
        """Test decreasing odometer is invalid."""
        current = 14500
        previous = 15000

        is_valid, error = validate_odometer_monotonicity(current, previous)
        assert is_valid is False
        assert "greater than" in error.lower()
        assert "14500" in error
        assert "15000" in error

    def test_invalid_odometer_large_decrease(self):
        """Test large odometer decrease is invalid."""
        current = 5000
        previous = 50000

        is_valid, error = validate_odometer_monotonicity(current, previous)
        assert is_valid is False
        assert "greater than" in error.lower()

    def test_invalid_odometer_negative_to_positive(self):
        """Test transition from negative to positive (both invalid, but tests monotonicity)."""
        # This shouldn't happen due to non-negative validation, but test monotonicity logic
        current = 10000
        previous = -100

        # Would be valid from monotonicity perspective (10000 > -100)
        is_valid, error = validate_odometer_monotonicity(current, previous)
        assert is_valid is True
        # Note: negative odometer should be caught by separate validation

    def test_boundary_case_zero_to_one(self):
        """Test boundary case from 0 to 1 km."""
        current = 1
        previous = 0

        is_valid, error = validate_odometer_monotonicity(current, previous)
        assert is_valid is True
        assert error is None

    def test_boundary_case_large_numbers(self):
        """Test with large odometer values."""
        current = 999999
        previous = 999998

        is_valid, error = validate_odometer_monotonicity(current, previous)
        assert is_valid is True
        assert error is None

    def test_error_message_includes_values(self):
        """Test that error message includes both odometer values for clarity."""
        current = 10000
        previous = 15000

        is_valid, error = validate_odometer_monotonicity(current, previous)
        assert is_valid is False
        assert "10000" in error
        assert "15000" in error
        assert "greater" in error.lower()
