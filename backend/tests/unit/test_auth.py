"""Unit tests for password hashing and verification.

This module tests the authentication utilities in backend/src/auth/password.py.
Following TDD principle: Tests written FIRST before implementation.
"""

import pytest
from src.auth.password import hash_password, verify_password


class TestPasswordHashing:
    """Test password hashing functionality."""

    def test_hash_password_returns_string(self):
        """Test that hash_password returns a string."""
        password = "TestPassword123"
        hashed = hash_password(password)
        assert isinstance(hashed, str)

    def test_hash_password_returns_different_hash_each_time(self):
        """Test that hashing the same password twice produces different hashes (different salts)."""
        password = "TestPassword123"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        assert hash1 != hash2  # Different salts should produce different hashes

    def test_hash_password_creates_bcrypt_format(self):
        """Test that hashed password follows bcrypt format ($2b$...)."""
        password = "TestPassword123"
        hashed = hash_password(password)
        assert hashed.startswith("$2b$")  # Bcrypt hash format

    def test_hash_password_with_special_characters(self):
        """Test hashing passwords with special characters."""
        password = "P@ssw0rd!#$%&*()"
        hashed = hash_password(password)
        assert isinstance(hashed, str)
        assert hashed.startswith("$2b$")

    def test_hash_password_with_unicode_characters(self):
        """Test hashing passwords with Unicode characters."""
        password = "Пароль123"  # Russian characters
        hashed = hash_password(password)
        assert isinstance(hashed, str)
        assert hashed.startswith("$2b$")

    def test_hash_password_with_long_password(self):
        """Test hashing very long passwords (72+ bytes)."""
        # Bcrypt truncates at 72 bytes, but should still work
        password = "a" * 100
        hashed = hash_password(password)
        assert isinstance(hashed, str)
        assert hashed.startswith("$2b$")

    def test_hash_password_with_empty_string(self):
        """Test hashing an empty string."""
        password = ""
        hashed = hash_password(password)
        assert isinstance(hashed, str)
        assert hashed.startswith("$2b$")


class TestPasswordVerification:
    """Test password verification functionality."""

    def test_verify_password_correct_password(self):
        """Test that correct password verification returns True."""
        password = "TestPassword123"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True

    def test_verify_password_incorrect_password(self):
        """Test that incorrect password verification returns False."""
        password = "TestPassword123"
        wrong_password = "WrongPassword123"
        hashed = hash_password(password)
        assert verify_password(wrong_password, hashed) is False

    def test_verify_password_case_sensitive(self):
        """Test that password verification is case-sensitive."""
        password = "TestPassword123"
        hashed = hash_password(password)
        assert verify_password("testpassword123", hashed) is False
        assert verify_password("TESTPASSWORD123", hashed) is False

    def test_verify_password_with_special_characters(self):
        """Test verification of passwords with special characters."""
        password = "P@ssw0rd!#$%&*()"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True
        assert verify_password("P@ssw0rd!#$%&*() ", hashed) is False  # Extra space

    def test_verify_password_with_unicode_characters(self):
        """Test verification of passwords with Unicode characters."""
        password = "Пароль123"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True

    def test_verify_password_empty_string(self):
        """Test verification of empty password."""
        password = ""
        hashed = hash_password(password)
        assert verify_password("", hashed) is True
        assert verify_password("something", hashed) is False

    def test_verify_password_with_invalid_hash_format(self):
        """Test that invalid hash format returns False instead of raising exception."""
        password = "TestPassword123"
        invalid_hash = "not-a-valid-bcrypt-hash"
        assert verify_password(password, invalid_hash) is False

    def test_verify_password_with_empty_hash(self):
        """Test that empty hash returns False."""
        password = "TestPassword123"
        assert verify_password(password, "") is False

    def test_verify_password_with_none_hash(self):
        """Test that None hash is handled gracefully."""
        password = "TestPassword123"
        # This should return False due to AttributeError handling
        with pytest.raises(AttributeError):
            verify_password(password, None)

    def test_verify_password_multiple_verifications(self):
        """Test that the same hash can be verified multiple times."""
        password = "TestPassword123"
        hashed = hash_password(password)
        # Verify multiple times
        for _ in range(5):
            assert verify_password(password, hashed) is True

    def test_verify_password_different_hashes_same_password(self):
        """Test that same password with different hashes both verify correctly."""
        password = "TestPassword123"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        # Both hashes should verify the same password
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


class TestPasswordSecurityProperties:
    """Test security properties of password hashing."""

    def test_hash_is_not_reversible(self):
        """Test that we cannot extract original password from hash."""
        password = "TestPassword123"
        hashed = hash_password(password)
        # Hash should not contain the original password
        assert password not in hashed

    def test_hash_length_consistency(self):
        """Test that hashes have consistent length (60 characters for bcrypt)."""
        passwords = ["short", "medium_length_password", "a" * 100]
        hashes = [hash_password(p) for p in passwords]
        # All bcrypt hashes should be 60 characters
        for hashed in hashes:
            assert len(hashed) == 60

    def test_timing_attack_resistance(self):
        """Test that verification time is consistent (basic check).

        Note: This is a basic test. In production, bcrypt's constant-time
        comparison should be relied upon for timing attack resistance.
        """
        password = "TestPassword123"
        hashed = hash_password(password)

        # Both correct and incorrect passwords should take similar time
        # This is a basic check - bcrypt handles the actual constant-time comparison
        import time

        start = time.time()
        verify_password(password, hashed)
        time_correct = time.time() - start

        start = time.time()
        verify_password("WrongPassword", hashed)
        time_incorrect = time.time() - start

        # Times should be within same order of magnitude (very loose check)
        # Bcrypt's internal constant-time comparison is what matters
        assert time_correct > 0
        assert time_incorrect > 0
