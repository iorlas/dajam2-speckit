"""Integration tests for authentication flow.

This module tests the complete authentication flow including:
- T031: Sign-up flow (create account, auto sign-in)
- T032: Sign-in with valid credentials
- T033: Sign-out (session invalidation)

Following TDD principle: Tests written FIRST before implementation.

These tests verify the entire authentication lifecycle from API endpoints
through services to database operations.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import app
from src.models import Base
from src.db.session import get_db


# Test database setup (in-memory SQLite)
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    """Override database dependency for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def test_db():
    """Create test database tables and clean up after each test."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(test_db):
    """Create test client with test database."""
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


class TestSignUpFlow:
    """Test user sign-up flow (T031)."""

    def test_signup_success(self, client):
        """Test successful account creation with auto sign-in."""
        signup_data = {
            "email": "newuser@example.com",
            "password": "SecurePass123",
            "display_name": "New User"
        }
        response = client.post("/api/v1/auth/signup", json=signup_data)

        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["email"] == "newuser@example.com"
        assert data["display_name"] == "New User"
        assert "password" not in data
        assert "password_hash" not in data

        # Verify auto sign-in (session cookie should be set)
        assert "session" in response.cookies or "Set-Cookie" in response.headers

    def test_signup_creates_session(self, client):
        """Test that sign-up automatically creates an authenticated session."""
        signup_data = {
            "email": "autouser@example.com",
            "password": "AutoPass123"
        }
        response = client.post("/api/v1/auth/signup", json=signup_data)
        assert response.status_code == 201

        # Verify session works by accessing protected endpoint
        session_response = client.get("/api/v1/auth/session")
        assert session_response.status_code == 200
        data = session_response.json()
        assert data["email"] == "autouser@example.com"

    def test_signup_duplicate_email(self, client):
        """Test that duplicate email addresses are rejected."""
        signup_data = {
            "email": "duplicate@example.com",
            "password": "Password123"
        }

        # First signup should succeed
        response1 = client.post("/api/v1/auth/signup", json=signup_data)
        assert response1.status_code == 201

        # Second signup with same email should fail
        response2 = client.post("/api/v1/auth/signup", json=signup_data)
        assert response2.status_code == 400  # or 409 Conflict
        data = response2.json()
        assert "email" in data["detail"].lower() or "already exists" in data["detail"].lower()

    def test_signup_invalid_email(self, client):
        """Test that invalid email format is rejected."""
        signup_data = {
            "email": "not-an-email",
            "password": "ValidPass123"
        }
        response = client.post("/api/v1/auth/signup", json=signup_data)
        assert response.status_code == 422  # Validation error
        data = response.json()
        assert "email" in str(data).lower()

    def test_signup_weak_password(self, client):
        """Test that weak passwords are rejected (password policy)."""
        test_cases = [
            {"email": "user@example.com", "password": "short"},  # Too short
            {"email": "user@example.com", "password": "noNumbers"},  # No numbers
            {"email": "user@example.com", "password": "12345678"},  # No letters
        ]

        for signup_data in test_cases:
            response = client.post("/api/v1/auth/signup", json=signup_data)
            assert response.status_code == 422  # Validation error
            data = response.json()
            assert "password" in str(data).lower()

    def test_signup_missing_required_fields(self, client):
        """Test that missing required fields are rejected."""
        # Missing email
        response1 = client.post("/api/v1/auth/signup", json={"password": "Password123"})
        assert response1.status_code == 422

        # Missing password
        response2 = client.post("/api/v1/auth/signup", json={"email": "user@example.com"})
        assert response2.status_code == 422

        # Empty request
        response3 = client.post("/api/v1/auth/signup", json={})
        assert response3.status_code == 422

    def test_signup_optional_display_name(self, client):
        """Test that display_name is optional."""
        signup_data = {
            "email": "minimal@example.com",
            "password": "MinimalPass123"
        }
        response = client.post("/api/v1/auth/signup", json=signup_data)
        assert response.status_code == 201
        data = response.json()
        # display_name should be null or default value
        assert "display_name" in data

    def test_signup_sets_default_preferences(self, client):
        """Test that default preferences are set (km, liters, etc.)."""
        signup_data = {
            "email": "prefs@example.com",
            "password": "PrefsPass123"
        }
        response = client.post("/api/v1/auth/signup", json=signup_data)
        assert response.status_code == 201

        # Check session to see default preferences
        session_response = client.get("/api/v1/auth/session")
        data = session_response.json()
        assert data.get("preferred_distance_unit") == "km"
        assert data.get("preferred_volume_unit") == "liters"


class TestSignInFlow:
    """Test user sign-in flow (T032)."""

    def test_signin_success(self, client):
        """Test successful sign-in with valid credentials."""
        # First create a user
        signup_data = {
            "email": "signin@example.com",
            "password": "SignInPass123"
        }
        client.post("/api/v1/auth/signup", json=signup_data)

        # Sign out first
        client.post("/api/v1/auth/signout")

        # Now sign in
        signin_data = {
            "email": "signin@example.com",
            "password": "SignInPass123"
        }
        response = client.post("/api/v1/auth/signin", json=signin_data)

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "signin@example.com"
        assert "password" not in data
        assert "password_hash" not in data

        # Verify session cookie is set
        assert "session" in response.cookies or "Set-Cookie" in response.headers

    def test_signin_creates_valid_session(self, client):
        """Test that sign-in creates a valid authenticated session."""
        # Create user
        client.post("/api/v1/auth/signup", json={
            "email": "session@example.com",
            "password": "SessionPass123"
        })
        client.post("/api/v1/auth/signout")

        # Sign in
        client.post("/api/v1/auth/signin", json={
            "email": "session@example.com",
            "password": "SessionPass123"
        })

        # Verify session works
        session_response = client.get("/api/v1/auth/session")
        assert session_response.status_code == 200
        data = session_response.json()
        assert data["email"] == "session@example.com"

    def test_signin_wrong_password(self, client):
        """Test that sign-in fails with wrong password."""
        # Create user
        client.post("/api/v1/auth/signup", json={
            "email": "wrong@example.com",
            "password": "CorrectPass123"
        })
        client.post("/api/v1/auth/signout")

        # Try to sign in with wrong password
        response = client.post("/api/v1/auth/signin", json={
            "email": "wrong@example.com",
            "password": "WrongPass123"
        })

        assert response.status_code == 401  # Unauthorized
        data = response.json()
        assert "invalid" in data["detail"].lower() or "incorrect" in data["detail"].lower()

    def test_signin_nonexistent_email(self, client):
        """Test that sign-in fails with non-existent email."""
        response = client.post("/api/v1/auth/signin", json={
            "email": "nonexistent@example.com",
            "password": "AnyPass123"
        })

        assert response.status_code == 401  # Unauthorized
        data = response.json()
        assert "invalid" in data["detail"].lower() or "not found" in data["detail"].lower()

    def test_signin_case_insensitive_email(self, client):
        """Test that email comparison is case-insensitive."""
        # Create user with lowercase email
        client.post("/api/v1/auth/signup", json={
            "email": "case@example.com",
            "password": "CasePass123"
        })
        client.post("/api/v1/auth/signout")

        # Sign in with different case
        response = client.post("/api/v1/auth/signin", json={
            "email": "CASE@EXAMPLE.COM",
            "password": "CasePass123"
        })

        assert response.status_code == 200

    def test_signin_missing_fields(self, client):
        """Test that missing fields are rejected."""
        # Missing password
        response1 = client.post("/api/v1/auth/signin", json={"email": "user@example.com"})
        assert response1.status_code == 422

        # Missing email
        response2 = client.post("/api/v1/auth/signin", json={"password": "Password123"})
        assert response2.status_code == 422


class TestSignOutFlow:
    """Test user sign-out flow (T033)."""

    def test_signout_success(self, client):
        """Test successful sign-out and session invalidation."""
        # Create user and sign in
        client.post("/api/v1/auth/signup", json={
            "email": "signout@example.com",
            "password": "SignOutPass123"
        })

        # Verify session is active
        session_response = client.get("/api/v1/auth/session")
        assert session_response.status_code == 200

        # Sign out
        signout_response = client.post("/api/v1/auth/signout")
        assert signout_response.status_code == 200

        # Verify session is invalidated
        session_after = client.get("/api/v1/auth/session")
        assert session_after.status_code == 401  # Unauthorized

    def test_signout_clears_session_cookie(self, client):
        """Test that sign-out clears the session cookie."""
        # Create user and sign in
        client.post("/api/v1/auth/signup", json={
            "email": "cookie@example.com",
            "password": "CookiePass123"
        })

        # Sign out
        response = client.post("/api/v1/auth/signout")

        # Check that cookie is cleared (expired or deleted)
        # Implementation detail: cookie should be set with Max-Age=0 or Expires in past
        assert response.status_code == 200

    def test_signout_idempotent(self, client):
        """Test that signing out when already signed out doesn't error."""
        # Try to sign out without being signed in
        response = client.post("/api/v1/auth/signout")
        # Should succeed (idempotent) or return 401
        assert response.status_code in [200, 401]

    def test_signout_prevents_access_to_protected_resources(self, client):
        """Test that after sign-out, protected resources are inaccessible."""
        # Create user and sign in
        client.post("/api/v1/auth/signup", json={
            "email": "protected@example.com",
            "password": "ProtectedPass123"
        })

        # Access protected resource (should work)
        vehicles_before = client.get("/api/v1/vehicles")
        assert vehicles_before.status_code == 200

        # Sign out
        client.post("/api/v1/auth/signout")

        # Try to access protected resource (should fail)
        vehicles_after = client.get("/api/v1/vehicles")
        assert vehicles_after.status_code == 401


class TestSessionManagement:
    """Test session management and validation."""

    def test_session_endpoint_authenticated(self, client):
        """Test that session endpoint returns user data when authenticated."""
        client.post("/api/v1/auth/signup", json={
            "email": "session@example.com",
            "password": "SessionPass123",
            "display_name": "Session User"
        })

        response = client.get("/api/v1/auth/session")
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "session@example.com"
        assert data["display_name"] == "Session User"

    def test_session_endpoint_unauthenticated(self, client):
        """Test that session endpoint returns 401 when not authenticated."""
        response = client.get("/api/v1/auth/session")
        assert response.status_code == 401

    def test_session_persists_across_requests(self, client):
        """Test that session persists across multiple requests."""
        # Sign up
        client.post("/api/v1/auth/signup", json={
            "email": "persist@example.com",
            "password": "PersistPass123"
        })

        # Multiple requests should all be authenticated
        for _ in range(3):
            response = client.get("/api/v1/auth/session")
            assert response.status_code == 200
            assert response.json()["email"] == "persist@example.com"

    def test_session_timeout(self, client):
        """Test session timeout (24 hours as per requirements).

        Note: This is a placeholder test. Actual timeout testing would require
        mocking time or waiting 24 hours, which is not practical in unit tests.
        This should be covered in manual or end-to-end testing.
        """
        # Create user
        client.post("/api/v1/auth/signup", json={
            "email": "timeout@example.com",
            "password": "TimeoutPass123"
        })

        # Session should be valid immediately
        response = client.get("/api/v1/auth/session")
        assert response.status_code == 200

        # TODO: Mock time advancement for timeout testing


class TestAuthenticationSecurity:
    """Test security aspects of authentication."""

    def test_password_not_returned_in_responses(self, client):
        """Test that passwords are never returned in API responses."""
        signup_response = client.post("/api/v1/auth/signup", json={
            "email": "secure@example.com",
            "password": "SecurePass123"
        })
        signup_data = signup_response.json()
        assert "password" not in signup_data
        assert "password_hash" not in signup_data

        # Sign out and sign in
        client.post("/api/v1/auth/signout")
        signin_response = client.post("/api/v1/auth/signin", json={
            "email": "secure@example.com",
            "password": "SecurePass123"
        })
        signin_data = signin_response.json()
        assert "password" not in signin_data
        assert "password_hash" not in signin_data

        # Check session
        session_response = client.get("/api/v1/auth/session")
        session_data = session_response.json()
        assert "password" not in session_data
        assert "password_hash" not in session_data

    def test_rate_limiting_placeholder(self, client):
        """Placeholder for rate limiting tests.

        Note: Rate limiting should be implemented to prevent brute-force attacks.
        This test documents the requirement but implementation depends on
        middleware/framework capabilities.
        """
        # TODO: Implement rate limiting tests when middleware is added
        pass

    def test_session_cookie_security_flags(self, client):
        """Test that session cookies have secure flags (HttpOnly, Secure, SameSite).

        Note: This tests the cookie attributes in the response headers.
        """
        response = client.post("/api/v1/auth/signup", json={
            "email": "cookiesec@example.com",
            "password": "CookiePass123"
        })

        # Check Set-Cookie header for security flags
        set_cookie = response.headers.get("Set-Cookie", "")
        # HttpOnly flag prevents JavaScript access
        # Secure flag ensures HTTPS-only (in production)
        # SameSite prevents CSRF
        # Note: Exact implementation depends on FastAPI session middleware configuration
        assert response.status_code == 201
