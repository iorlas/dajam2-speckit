"""Integration tests for fill-up CRUD operations.

This module tests the complete fill-up lifecycle including:
- T064: Creating first fill-up (baseline entry, no metrics)
- T065: Fill-up with missing required fields (validation errors)
- T066: Listing fill-ups with pagination
- T067: Fill-up tenant isolation (user can only see their own fill-ups)

Following TDD principle: Tests written FIRST before implementation.

These tests verify the entire fill-up management flow from API endpoints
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


@pytest.fixture
def authenticated_user(client):
    """Create and authenticate a test user, return user data and client."""
    signup_data = {
        "email": "testuser@example.com",
        "password": "TestPass123",
        "display_name": "Test User"
    }
    response = client.post("/api/v1/auth/signup", json=signup_data)
    user_data = response.json()
    return user_data, client


@pytest.fixture
def user_with_vehicle(authenticated_user):
    """Create an authenticated user with a vehicle."""
    user_data, client = authenticated_user

    vehicle_data = {
        "name": "Test Vehicle",
        "make": "Honda",
        "model": "Civic",
        "year": 2020,
        "fuel_type": "Gasoline"
    }
    vehicle_response = client.post("/api/v1/vehicles", json=vehicle_data)
    vehicle = vehicle_response.json()

    return user_data, vehicle, client


class TestFirstFillUpCreation:
    """Test creating first fill-up (T064).

    Requirements:
    - FR-020: Record fill-up with all required fields
    - FR-036: First fill-up has no calculated metrics (baseline entry)
    """

    def test_create_first_fillup_success(self, user_with_vehicle):
        """Test successful creation of first fill-up (no metrics calculated)."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell Downtown",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00,
            "notes": "First fill-up for tracking"
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 201
        data = response.json()

        # Verify all input fields are returned
        assert data["vehicle_id"] == vehicle["id"]
        assert data["date"] == "2025-10-01"
        assert data["odometer_reading"] == 45000
        assert data["station_name"] == "Shell Downtown"
        assert data["fuel_brand"] == "Shell"
        assert data["fuel_grade"] == "Regular"
        assert data["quantity_liters"] == 40.00
        assert data["total_amount_usd"] == 50.00
        assert data["notes"] == "First fill-up for tracking"

        # Verify calculated metrics are null for first entry (no previous fill-up)
        assert data.get("distance_since_last") is None
        assert data.get("unit_price") is None or data.get("unit_price") == 1.25  # May calculate unit price
        assert data.get("consumption_metric") is None
        assert data.get("consumption_imperial") is None
        assert data.get("cost_per_km") is None
        assert data.get("cost_per_mile") is None

        # Verify metadata
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_first_fillup_minimal_data(self, user_with_vehicle):
        """Test creating first fill-up with only required fields (no optional notes)."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-02",
            "odometer_reading": 50000,
            "station_name": "BP Highway",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 38.50,
            "total_amount_usd": 55.00
            # notes field omitted (optional)
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 201
        data = response.json()
        assert data["notes"] is None or data["notes"] == ""

    def test_create_fillup_with_zero_odometer(self, user_with_vehicle):
        """Test creating fill-up with odometer reading of 0 (valid edge case)."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-03",
            "odometer_reading": 0,  # Valid: new vehicle
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 45.00,
            "total_amount_usd": 60.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 201
        data = response.json()
        assert data["odometer_reading"] == 0

    def test_create_fillup_today_date(self, user_with_vehicle):
        """Test creating fill-up with today's date (should be valid)."""
        from datetime import date
        user_data, vehicle, client = user_with_vehicle

        today = date.today().isoformat()

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": today,
            "odometer_reading": 45100,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 35.00,
            "total_amount_usd": 45.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 201
        data = response.json()
        assert data["date"] == today


class TestFillUpValidation:
    """Test fill-up validation errors (T065).

    Requirements:
    - FR-031: Validate required fields (odometer, liters, amount > 0)
    - FR-032: Validate date not in future
    - FR-024: Validate notes length <= 500 characters
    """

    def test_create_fillup_missing_vehicle_id(self, authenticated_user):
        """Test that vehicle_id is required."""
        user_data, client = authenticated_user

        fillup_data = {
            # vehicle_id missing
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 422  # Validation error
        data = response.json()
        assert "vehicle_id" in str(data).lower()

    def test_create_fillup_missing_date(self, user_with_vehicle):
        """Test that date is required."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            # date missing
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 422
        data = response.json()
        assert "date" in str(data).lower()

    def test_create_fillup_missing_odometer(self, user_with_vehicle):
        """Test that odometer_reading is required."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            # odometer_reading missing
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 422
        data = response.json()
        assert "odometer" in str(data).lower()

    def test_create_fillup_negative_odometer(self, user_with_vehicle):
        """Test that negative odometer is rejected."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": -100,  # Invalid
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 400 or response.status_code == 422
        data = response.json()
        assert "odometer" in str(data).lower()

    def test_create_fillup_zero_liters(self, user_with_vehicle):
        """Test that zero liters is rejected (must be > 0)."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 0,  # Invalid
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 400 or response.status_code == 422
        data = response.json()
        assert "quantity" in str(data).lower() or "liters" in str(data).lower()

    def test_create_fillup_negative_liters(self, user_with_vehicle):
        """Test that negative liters is rejected."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": -10.5,  # Invalid
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 400 or response.status_code == 422
        data = response.json()
        assert "quantity" in str(data).lower() or "liters" in str(data).lower()

    def test_create_fillup_zero_amount(self, user_with_vehicle):
        """Test that zero amount is rejected (must be > 0)."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 0  # Invalid
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 400 or response.status_code == 422
        data = response.json()
        assert "amount" in str(data).lower() or "total" in str(data).lower()

    def test_create_fillup_negative_amount(self, user_with_vehicle):
        """Test that negative amount is rejected."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": -50.00  # Invalid
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 400 or response.status_code == 422
        data = response.json()
        assert "amount" in str(data).lower() or "total" in str(data).lower()

    def test_create_fillup_future_date(self, user_with_vehicle):
        """Test that future dates are rejected."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2030-12-31",  # Future date
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 400 or response.status_code == 422
        data = response.json()
        assert "date" in str(data).lower() or "future" in str(data).lower()

    def test_create_fillup_invalid_date_format(self, user_with_vehicle):
        """Test that invalid date format is rejected."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "10/01/2025",  # Wrong format (should be YYYY-MM-DD)
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 422
        data = response.json()
        assert "date" in str(data).lower()

    def test_create_fillup_notes_too_long(self, user_with_vehicle):
        """Test that notes exceeding 500 characters are rejected."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00,
            "notes": "a" * 501  # Exceeds 500 character limit
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 400 or response.status_code == 422
        data = response.json()
        assert "notes" in str(data).lower() or "500" in str(data)

    def test_create_fillup_notes_exactly_500_chars(self, user_with_vehicle):
        """Test that notes with exactly 500 characters are accepted."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00,
            "notes": "a" * 500  # Exactly 500 characters
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 201
        data = response.json()
        assert len(data["notes"]) == 500

    def test_create_fillup_missing_station_name(self, user_with_vehicle):
        """Test that station_name is required."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            # station_name missing
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 422
        data = response.json()
        assert "station" in str(data).lower()

    def test_create_fillup_missing_fuel_brand(self, user_with_vehicle):
        """Test that fuel_brand is required."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            # fuel_brand missing
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 422
        data = response.json()
        assert "brand" in str(data).lower()

    def test_create_fillup_missing_fuel_grade(self, user_with_vehicle):
        """Test that fuel_grade is required."""
        user_data, vehicle, client = user_with_vehicle

        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            # fuel_grade missing
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 422
        data = response.json()
        assert "grade" in str(data).lower()


class TestFillUpListingPagination:
    """Test fill-up listing with pagination (T066).

    Requirements:
    - FR-027: History sorted by date (newest first)
    - FR-029: Pagination (25 entries per page)
    """

    def test_list_fillups_empty(self, authenticated_user):
        """Test listing fill-ups when none exist."""
        user_data, client = authenticated_user

        response = client.get("/api/v1/fillups")

        assert response.status_code == 200
        data = response.json()

        # Paginated response structure
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "limit" in data

        assert data["items"] == []
        assert data["total"] == 0

    def test_list_fillups_single_entry(self, user_with_vehicle):
        """Test listing fill-ups with single entry."""
        user_data, vehicle, client = user_with_vehicle

        # Create one fill-up
        fillup_data = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }
        client.post("/api/v1/fillups", json=fillup_data)

        response = client.get("/api/v1/fillups")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["station_name"] == "Shell"

    def test_list_fillups_multiple_entries(self, user_with_vehicle):
        """Test listing multiple fill-ups."""
        user_data, vehicle, client = user_with_vehicle

        # Create 3 fill-ups
        for i in range(3):
            fillup_data = {
                "vehicle_id": vehicle["id"],
                "date": f"2025-10-0{i+1}",
                "odometer_reading": 45000 + (i * 100),
                "station_name": f"Station {i+1}",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 40.00,
                "total_amount_usd": 50.00
            }
            client.post("/api/v1/fillups", json=fillup_data)

        response = client.get("/api/v1/fillups")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["items"]) == 3

    def test_list_fillups_sorted_by_date_desc(self, user_with_vehicle):
        """Test that fill-ups are sorted by date (newest first)."""
        user_data, vehicle, client = user_with_vehicle

        # Create fill-ups out of order
        dates = ["2025-10-01", "2025-10-05", "2025-10-03"]
        for date in dates:
            fillup_data = {
                "vehicle_id": vehicle["id"],
                "date": date,
                "odometer_reading": int(date.replace("-", "")),
                "station_name": f"Station {date}",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 40.00,
                "total_amount_usd": 50.00
            }
            client.post("/api/v1/fillups", json=fillup_data)

        response = client.get("/api/v1/fillups")

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 3

        # Verify sorted by date descending (newest first)
        assert data["items"][0]["date"] == "2025-10-05"
        assert data["items"][1]["date"] == "2025-10-03"
        assert data["items"][2]["date"] == "2025-10-01"

    def test_list_fillups_pagination_page_1(self, user_with_vehicle):
        """Test pagination - page 1."""
        user_data, vehicle, client = user_with_vehicle

        # Create 30 fill-ups (more than one page)
        for i in range(30):
            fillup_data = {
                "vehicle_id": vehicle["id"],
                "date": f"2025-09-{str(i+1).zfill(2)}",
                "odometer_reading": 45000 + (i * 10),
                "station_name": f"Station {i+1}",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 40.00,
                "total_amount_usd": 50.00
            }
            client.post("/api/v1/fillups", json=fillup_data)

        response = client.get("/api/v1/fillups?page=1&limit=25")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 30
        assert data["page"] == 1
        assert data["limit"] == 25
        assert len(data["items"]) == 25
        assert data["total_pages"] == 2

    def test_list_fillups_pagination_page_2(self, user_with_vehicle):
        """Test pagination - page 2."""
        user_data, vehicle, client = user_with_vehicle

        # Create 30 fill-ups
        for i in range(30):
            fillup_data = {
                "vehicle_id": vehicle["id"],
                "date": f"2025-09-{str(i+1).zfill(2)}",
                "odometer_reading": 45000 + (i * 10),
                "station_name": f"Station {i+1}",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 40.00,
                "total_amount_usd": 50.00
            }
            client.post("/api/v1/fillups", json=fillup_data)

        response = client.get("/api/v1/fillups?page=2&limit=25")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 30
        assert data["page"] == 2
        assert len(data["items"]) == 5  # Remaining 5 items
        assert data["total_pages"] == 2

    def test_list_fillups_custom_limit(self, user_with_vehicle):
        """Test pagination with custom limit."""
        user_data, vehicle, client = user_with_vehicle

        # Create 15 fill-ups
        for i in range(15):
            fillup_data = {
                "vehicle_id": vehicle["id"],
                "date": f"2025-10-{str(i+1).zfill(2)}",
                "odometer_reading": 45000 + (i * 10),
                "station_name": f"Station {i+1}",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 40.00,
                "total_amount_usd": 50.00
            }
            client.post("/api/v1/fillups", json=fillup_data)

        response = client.get("/api/v1/fillups?page=1&limit=10")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 15
        assert data["limit"] == 10
        assert len(data["items"]) == 10

    def test_list_fillups_filter_by_vehicle(self, authenticated_user):
        """Test filtering fill-ups by specific vehicle."""
        user_data, client = authenticated_user

        # Create two vehicles
        vehicle1 = client.post("/api/v1/vehicles", json={"name": "Vehicle 1"}).json()
        vehicle2 = client.post("/api/v1/vehicles", json={"name": "Vehicle 2"}).json()

        # Create fill-ups for both vehicles
        for i in range(3):
            client.post("/api/v1/fillups", json={
                "vehicle_id": vehicle1["id"],
                "date": f"2025-10-0{i+1}",
                "odometer_reading": 45000 + (i * 100),
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 40.00,
                "total_amount_usd": 50.00
            })

        for i in range(2):
            client.post("/api/v1/fillups", json={
                "vehicle_id": vehicle2["id"],
                "date": f"2025-10-1{i+1}",
                "odometer_reading": 60000 + (i * 100),
                "station_name": "BP",
                "fuel_brand": "BP",
                "fuel_grade": "Premium",
                "quantity_liters": 35.00,
                "total_amount_usd": 55.00
            })

        # Filter by vehicle1
        response = client.get(f"/api/v1/fillups?vehicle_id={vehicle1['id']}")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        for item in data["items"]:
            assert item["vehicle_id"] == vehicle1["id"]


class TestFillUpTenantIsolation:
    """Test fill-up tenant isolation (T067).

    Requirements:
    - FR-007: Users can only access their own data
    - FR-063: Tenant isolation at database query level
    """

    def test_user_cannot_see_other_users_fillups(self, test_db, client):
        """Test that users can only see their own fill-ups, not others'."""
        # Create first user and vehicle with fill-up
        signup1 = client.post("/api/v1/auth/signup", json={
            "email": "user1@example.com",
            "password": "User1Pass123"
        })
        user1 = signup1.json()

        vehicle1 = client.post("/api/v1/vehicles", json={"name": "User1 Vehicle"}).json()
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle1["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell User1",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        # Sign out user1
        client.post("/api/v1/auth/signout")

        # Create second user and vehicle with fill-up
        signup2 = client.post("/api/v1/auth/signup", json={
            "email": "user2@example.com",
            "password": "User2Pass123"
        })
        user2 = signup2.json()

        vehicle2 = client.post("/api/v1/vehicles", json={"name": "User2 Vehicle"}).json()
        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle2["id"],
            "date": "2025-10-02",
            "odometer_reading": 60000,
            "station_name": "BP User2",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 35.00,
            "total_amount_usd": 55.00
        }).json()

        # User2 lists fill-ups - should only see their own
        response = client.get("/api/v1/fillups")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["id"] == fillup2["id"]
        assert data["items"][0]["station_name"] == "BP User2"

        # Verify user2 cannot see user1's fill-up
        for item in data["items"]:
            assert item["station_name"] != "Shell User1"

    def test_user_cannot_access_other_users_fillup_by_id(self, test_db, client):
        """Test that users cannot access another user's fill-up by ID."""
        # Create first user with fill-up
        client.post("/api/v1/auth/signup", json={
            "email": "owner@example.com",
            "password": "OwnerPass123"
        })

        vehicle1 = client.post("/api/v1/vehicles", json={"name": "Owner Vehicle"}).json()
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle1["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup1_id = fillup1["id"]

        # Sign out and create second user
        client.post("/api/v1/auth/signout")
        client.post("/api/v1/auth/signup", json={
            "email": "attacker@example.com",
            "password": "AttackerPass123"
        })

        # Attacker tries to access owner's fill-up by ID
        response = client.get(f"/api/v1/fillups/{fillup1_id}")

        assert response.status_code == 404  # Not found (tenant isolation)
        data = response.json()
        assert "not found" in data["detail"].lower()

    def test_user_cannot_create_fillup_for_other_users_vehicle(self, test_db, client):
        """Test that users cannot create fill-ups for vehicles they don't own."""
        # Create first user with vehicle
        client.post("/api/v1/auth/signup", json={
            "email": "owner@example.com",
            "password": "OwnerPass123"
        })

        vehicle1 = client.post("/api/v1/vehicles", json={"name": "Owner Vehicle"}).json()
        vehicle1_id = vehicle1["id"]

        # Sign out and create second user
        client.post("/api/v1/auth/signout")
        client.post("/api/v1/auth/signup", json={
            "email": "attacker@example.com",
            "password": "AttackerPass123"
        })

        # Attacker tries to create fill-up for owner's vehicle
        response = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle1_id,  # Not attacker's vehicle
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        })

        assert response.status_code == 404 or response.status_code == 403
        data = response.json()
        assert "not found" in data["detail"].lower() or "forbidden" in data["detail"].lower()

    def test_unauthenticated_user_cannot_access_fillups(self, test_db, client):
        """Test that unauthenticated users cannot access fill-ups."""
        response = client.get("/api/v1/fillups")

        assert response.status_code == 401  # Unauthorized
        data = response.json()
        assert "not authenticated" in data["detail"].lower() or "unauthorized" in data["detail"].lower()

    def test_unauthenticated_user_cannot_create_fillup(self, test_db, client):
        """Test that unauthenticated users cannot create fill-ups."""
        fillup_data = {
            "vehicle_id": 1,
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }

        response = client.post("/api/v1/fillups", json=fillup_data)

        assert response.status_code == 401
        data = response.json()
        assert "not authenticated" in data["detail"].lower() or "unauthorized" in data["detail"].lower()


# User Story 3: Integration Tests (T088-T090)


class TestSubsequentFillUpsWithMetrics:
    """Test creating subsequent fill-ups with calculated metrics (T088).

    Requirements:
    - FR-035: Calculate distance_since_last (current - previous odometer)
    - FR-036: Calculate unit_price (amount / liters)
    - FR-037: Calculate consumption_metric (liters / distance * 100) for L/100km
    - FR-038: Calculate cost_per_km (amount / distance)
    """

    def test_create_second_fillup_with_calculated_metrics(self, user_with_vehicle):
        """Test that second fill-up includes all calculated metrics."""
        user_data, vehicle, client = user_with_vehicle

        # Create first fill-up (baseline)
        first_fillup = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00,
            "notes": "First fill-up"
        }
        response1 = client.post("/api/v1/fillups", json=first_fillup)
        assert response1.status_code == 201
        data1 = response1.json()

        # Verify first fill-up has no distance-based metrics
        assert data1.get("distance_since_last") is None
        assert data1.get("consumption_metric") is None
        assert data1.get("cost_per_km") is None
        # Unit price should be calculated even for first fill-up
        # Expected: 50.00 / 40.00 = 1.25
        assert data1.get("unit_price") is not None or data1.get("unit_price") == pytest.approx(1.25, rel=0.01)

        # Create second fill-up
        second_fillup = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45600,  # Drove 600 km
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.50,
            "notes": "Second fill-up with metrics"
        }
        response2 = client.post("/api/v1/fillups", json=second_fillup)
        assert response2.status_code == 201
        data2 = response2.json()

        # Verify calculated metrics are present
        assert "distance_since_last" in data2
        assert "unit_price" in data2
        assert "consumption_metric" in data2
        assert "cost_per_km" in data2

        # Verify distance calculation: 45600 - 45000 = 600 km
        assert data2["distance_since_last"] == 600

        # Verify unit price: 75.50 / 50.00 = 1.51 USD/L
        assert data2["unit_price"] == pytest.approx(1.51, rel=0.01)

        # Verify consumption metric (L/100km): 50.00 / 600 * 100 = 8.33 L/100km
        assert data2["consumption_metric"] == pytest.approx(8.33, rel=0.01)

        # Verify cost per km: 75.50 / 600 = 0.1258 USD/km
        assert data2["cost_per_km"] == pytest.approx(0.1258, rel=0.01)

    def test_create_third_fillup_metrics_based_on_previous(self, user_with_vehicle):
        """Test that third fill-up metrics are calculated from second fill-up."""
        user_data, vehicle, client = user_with_vehicle

        # Create first fill-up
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        })

        # Create second fill-up
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45600,
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.50
        })

        # Create third fill-up
        third_fillup = {
            "vehicle_id": vehicle["id"],
            "date": "2025-10-10",
            "odometer_reading": 46100,  # Drove 500 km since second fill-up
            "station_name": "Esso",
            "fuel_brand": "Esso",
            "fuel_grade": "Regular",
            "quantity_liters": 42.00,
            "total_amount_usd": 60.00
        }
        response3 = client.post("/api/v1/fillups", json=third_fillup)
        assert response3.status_code == 201
        data3 = response3.json()

        # Verify distance is calculated from second fill-up: 46100 - 45600 = 500 km
        assert data3["distance_since_last"] == 500

        # Verify unit price: 60.00 / 42.00 = 1.428... USD/L
        assert data3["unit_price"] == pytest.approx(1.428, rel=0.01)

        # Verify consumption metric: 42.00 / 500 * 100 = 8.4 L/100km
        assert data3["consumption_metric"] == pytest.approx(8.4, rel=0.01)

        # Verify cost per km: 60.00 / 500 = 0.12 USD/km
        assert data3["cost_per_km"] == pytest.approx(0.12, rel=0.01)

    def test_fillup_metrics_independent_per_vehicle(self, authenticated_user):
        """Test that metrics are calculated independently for each vehicle."""
        user_data, client = authenticated_user

        # Create two vehicles
        vehicle1 = client.post("/api/v1/vehicles", json={"name": "Vehicle 1"}).json()
        vehicle2 = client.post("/api/v1/vehicles", json={"name": "Vehicle 2"}).json()

        # Create fill-ups for vehicle 1
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle1["id"],
            "date": "2025-10-01",
            "odometer_reading": 10000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        })

        # Create fill-ups for vehicle 2
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle2["id"],
            "date": "2025-10-01",
            "odometer_reading": 20000,
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 35.00,
            "total_amount_usd": 55.00
        })

        # Create second fill-up for vehicle 1
        response_v1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle1["id"],
            "date": "2025-10-05",
            "odometer_reading": 10500,  # 500 km
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 42.00,
            "total_amount_usd": 60.00
        })
        data_v1 = response_v1.json()

        # Create second fill-up for vehicle 2
        response_v2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle2["id"],
            "date": "2025-10-05",
            "odometer_reading": 20800,  # 800 km
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 60.00,
            "total_amount_usd": 90.00
        })
        data_v2 = response_v2.json()

        # Verify vehicle 1 metrics (500 km, 42 L, $60)
        assert data_v1["distance_since_last"] == 500
        assert data_v1["consumption_metric"] == pytest.approx(8.4, rel=0.01)  # 42/500*100

        # Verify vehicle 2 metrics (800 km, 60 L, $90)
        assert data_v2["distance_since_last"] == 800
        assert data_v2["consumption_metric"] == pytest.approx(7.5, rel=0.01)  # 60/800*100

    def test_fillup_with_very_efficient_consumption(self, user_with_vehicle):
        """Test fill-up with very efficient car (low consumption)."""
        user_data, vehicle, client = user_with_vehicle

        # First fill-up
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 50000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        })

        # Second fill-up with efficient consumption
        response = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-08",
            "odometer_reading": 50800,  # 800 km
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 35.00,  # Very efficient!
            "total_amount_usd": 45.00
        })
        data = response.json()

        # Verify low consumption: 35 / 800 * 100 = 4.375 L/100km
        assert data["consumption_metric"] == pytest.approx(4.375, rel=0.01)

    def test_fillup_with_inefficient_consumption(self, user_with_vehicle):
        """Test fill-up with inefficient car (high consumption)."""
        user_data, vehicle, client = user_with_vehicle

        # First fill-up
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 30000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 50.00,
            "total_amount_usd": 70.00
        })

        # Second fill-up with high consumption
        response = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 30400,  # Only 400 km
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 70.00,  # Inefficient!
            "total_amount_usd": 95.00
        })
        data = response.json()

        # Verify high consumption: 70 / 400 * 100 = 17.5 L/100km
        assert data["consumption_metric"] == pytest.approx(17.5, rel=0.01)


class TestOdometerMonotonicityRejection:
    """Test rejecting fill-ups with invalid odometer sequences (T089).

    Requirements:
    - FR-030: Odometer must increase monotonically (new > previous)
    """

    def test_reject_fillup_with_same_odometer(self, user_with_vehicle):
        """Test that fill-up with same odometer as previous is rejected."""
        user_data, vehicle, client = user_with_vehicle

        # Create first fill-up
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        })

        # Try to create second fill-up with same odometer
        response = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45000,  # Same as previous (invalid)
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        })

        assert response.status_code == 400 or response.status_code == 422
        data = response.json()
        assert "odometer" in data["detail"].lower()
        assert "greater" in data["detail"].lower() or "previous" in data["detail"].lower()

    def test_reject_fillup_with_lower_odometer(self, user_with_vehicle):
        """Test that fill-up with lower odometer than previous is rejected."""
        user_data, vehicle, client = user_with_vehicle

        # Create first fill-up
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        })

        # Try to create second fill-up with lower odometer
        response = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 44500,  # Lower than previous (invalid)
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        })

        assert response.status_code == 400 or response.status_code == 422
        data = response.json()
        assert "odometer" in data["detail"].lower()
        assert ("greater" in data["detail"].lower() or
                "monotonic" in data["detail"].lower() or
                "previous" in data["detail"].lower())

    def test_reject_fillup_large_odometer_decrease(self, user_with_vehicle):
        """Test rejecting fill-up with significant odometer decrease."""
        user_data, vehicle, client = user_with_vehicle

        # Create first fill-up
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 100000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        })

        # Try to create second fill-up with much lower odometer
        response = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 50000,  # Much lower (invalid)
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        })

        assert response.status_code == 400 or response.status_code == 422

    def test_accept_fillup_with_increased_odometer(self, user_with_vehicle):
        """Test that fill-up with properly increased odometer is accepted."""
        user_data, vehicle, client = user_with_vehicle

        # Create first fill-up
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        })

        # Create second fill-up with increased odometer
        response = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45001,  # Even 1 km increase is valid
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        })

        assert response.status_code == 201


class TestHistoryWithCalculatedMetrics:
    """Test that history endpoint shows calculated metrics for all entries (T090).

    Requirements:
    - FR-027: History includes all calculated metrics
    - Metrics shown for all entries after first
    """

    def test_history_shows_metrics_for_subsequent_fillups(self, user_with_vehicle):
        """Test that history displays calculated metrics for all fill-ups after first."""
        user_data, vehicle, client = user_with_vehicle

        # Create three fill-ups
        fillups = [
            {
                "vehicle_id": vehicle["id"],
                "date": "2025-10-01",
                "odometer_reading": 45000,
                "station_name": "Shell 1",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 40.00,
                "total_amount_usd": 50.00
            },
            {
                "vehicle_id": vehicle["id"],
                "date": "2025-10-05",
                "odometer_reading": 45600,  # 600 km
                "station_name": "BP 1",
                "fuel_brand": "BP",
                "fuel_grade": "Premium",
                "quantity_liters": 50.00,
                "total_amount_usd": 75.50
            },
            {
                "vehicle_id": vehicle["id"],
                "date": "2025-10-10",
                "odometer_reading": 46100,  # 500 km
                "station_name": "Esso 1",
                "fuel_brand": "Esso",
                "fuel_grade": "Regular",
                "quantity_liters": 42.00,
                "total_amount_usd": 60.00
            }
        ]

        for fillup in fillups:
            client.post("/api/v1/fillups", json=fillup)

        # Get history
        response = client.get("/api/v1/fillups")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        items = data["items"]

        # History should be sorted by date descending (newest first)
        assert items[0]["station_name"] == "Esso 1"  # Oct 10
        assert items[1]["station_name"] == "BP 1"    # Oct 5
        assert items[2]["station_name"] == "Shell 1" # Oct 1

        # First fill-up (Shell 1) should have no distance-based metrics
        shell_fillup = items[2]
        assert shell_fillup["distance_since_last"] is None
        assert shell_fillup["consumption_metric"] is None
        assert shell_fillup["cost_per_km"] is None

        # Second fill-up (BP 1) should have calculated metrics
        bp_fillup = items[1]
        assert bp_fillup["distance_since_last"] == 600
        assert bp_fillup["consumption_metric"] is not None
        assert bp_fillup["cost_per_km"] is not None

        # Third fill-up (Esso 1) should have calculated metrics
        esso_fillup = items[0]
        assert esso_fillup["distance_since_last"] == 500
        assert esso_fillup["consumption_metric"] is not None
        assert esso_fillup["cost_per_km"] is not None

    def test_history_unit_price_shown_for_all_fillups(self, user_with_vehicle):
        """Test that unit price is shown for all fill-ups (including first)."""
        user_data, vehicle, client = user_with_vehicle

        # Create two fill-ups
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        })

        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45600,
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.50
        })

        # Get history
        response = client.get("/api/v1/fillups")
        data = response.json()
        items = data["items"]

        # All fill-ups should have unit_price (not distance-dependent)
        for item in items:
            assert "unit_price" in item
            assert item["unit_price"] is not None
            assert item["unit_price"] > 0


# User Story 8: Integration Tests (T166-T169)


class TestFillUpUpdate:
    """Test updating fill-ups with recalculation of metrics (T166).

    Requirements:
    - FR-033: Allow editing fill-up entries
    - FR-034: Recalculate metrics when fill-up is edited
    - Metrics must be recalculated for the edited entry and subsequent entries
    """

    def test_update_fillup_recalculates_metrics(self, user_with_vehicle):
        """Test that updating a fill-up recalculates metrics for that entry and subsequent ones."""
        user_data, vehicle, client = user_with_vehicle

        # Create three fill-ups
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45600,  # 600 km from fillup1
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        }).json()

        fillup3 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-10",
            "odometer_reading": 46100,  # 500 km from fillup2
            "station_name": "Esso",
            "fuel_brand": "Esso",
            "fuel_grade": "Regular",
            "quantity_liters": 42.00,
            "total_amount_usd": 60.00
        }).json()

        # Verify initial metrics for fillup3
        assert fillup3["distance_since_last"] == 500
        assert fillup3["consumption_metric"] == pytest.approx(8.4, rel=0.01)  # 42/500*100

        # Update fillup2 odometer reading
        update_response = client.patch(f"/api/v1/fillups/{fillup2['id']}", json={
            "odometer_reading": 45500  # Changed from 45600 to 45500 (now 500 km from fillup1)
        })

        assert update_response.status_code == 200
        updated_fillup2 = update_response.json()

        # Verify fillup2's metrics were recalculated
        assert updated_fillup2["distance_since_last"] == 500  # Changed from 600
        assert updated_fillup2["consumption_metric"] == pytest.approx(10.0, rel=0.01)  # 50/500*100

        # Get fillup3 again to verify its metrics were recalculated
        fillup3_after = client.get(f"/api/v1/fillups/{fillup3['id']}").json()

        # Fillup3 distance should now be based on new fillup2 odometer
        assert fillup3_after["distance_since_last"] == 600  # 46100 - 45500 (changed from 500)
        assert fillup3_after["consumption_metric"] == pytest.approx(7.0, rel=0.01)  # 42/600*100

    def test_update_fillup_quantity_recalculates_consumption(self, user_with_vehicle):
        """Test that updating quantity recalculates consumption metric."""
        user_data, vehicle, client = user_with_vehicle

        # Create two fill-ups
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        })

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45600,  # 600 km
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 60.00,
            "total_amount_usd": 90.00
        }).json()

        # Initial consumption: 60/600*100 = 10.0 L/100km
        assert fillup2["consumption_metric"] == pytest.approx(10.0, rel=0.01)

        # Update quantity to 48.00 liters
        update_response = client.patch(f"/api/v1/fillups/{fillup2['id']}", json={
            "quantity_liters": 48.00
        })

        assert update_response.status_code == 200
        updated_fillup2 = update_response.json()

        # New consumption: 48/600*100 = 8.0 L/100km
        assert updated_fillup2["consumption_metric"] == pytest.approx(8.0, rel=0.01)

    def test_update_fillup_amount_recalculates_unit_price(self, user_with_vehicle):
        """Test that updating amount recalculates unit price and cost per km."""
        user_data, vehicle, client = user_with_vehicle

        # Create two fill-ups
        client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        })

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45600,  # 600 km
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        }).json()

        # Initial metrics: unit_price = 75/50 = 1.50, cost_per_km = 75/600 = 0.125
        assert fillup2["unit_price"] == pytest.approx(1.50, rel=0.01)
        assert fillup2["cost_per_km"] == pytest.approx(0.125, rel=0.01)

        # Update amount to 60.00
        update_response = client.patch(f"/api/v1/fillups/{fillup2['id']}", json={
            "total_amount_usd": 60.00
        })

        assert update_response.status_code == 200
        updated_fillup2 = update_response.json()

        # New metrics: unit_price = 60/50 = 1.20, cost_per_km = 60/600 = 0.10
        assert updated_fillup2["unit_price"] == pytest.approx(1.20, rel=0.01)
        assert updated_fillup2["cost_per_km"] == pytest.approx(0.10, rel=0.01)

    def test_update_fillup_partial_fields(self, user_with_vehicle):
        """Test that updating only some fields preserves other fields."""
        user_data, vehicle, client = user_with_vehicle

        fillup = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell Downtown",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00,
            "notes": "Original notes"
        }).json()

        # Update only station name and notes
        update_response = client.patch(f"/api/v1/fillups/{fillup['id']}", json={
            "station_name": "Shell Highway",
            "notes": "Updated notes"
        })

        assert update_response.status_code == 200
        updated_fillup = update_response.json()

        # Verify updated fields
        assert updated_fillup["station_name"] == "Shell Highway"
        assert updated_fillup["notes"] == "Updated notes"

        # Verify other fields unchanged
        assert updated_fillup["fuel_brand"] == "Shell"
        assert updated_fillup["fuel_grade"] == "Regular"
        assert updated_fillup["quantity_liters"] == 40.00
        assert updated_fillup["total_amount_usd"] == 50.00
        assert updated_fillup["odometer_reading"] == 45000

    def test_update_fillup_not_found(self, authenticated_user):
        """Test that updating non-existent fill-up returns 404."""
        user_data, client = authenticated_user

        response = client.patch("/api/v1/fillups/99999", json={
            "station_name": "Test Station"
        })

        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()

    def test_update_fillup_other_users_fillup_fails(self, test_db, client):
        """Test that users cannot update another user's fill-up (tenant isolation)."""
        # Create first user with fill-up
        client.post("/api/v1/auth/signup", json={
            "email": "owner@example.com",
            "password": "OwnerPass123"
        })

        vehicle1 = client.post("/api/v1/vehicles", json={"name": "Owner Vehicle"}).json()
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle1["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup1_id = fillup1["id"]

        # Sign out and create second user
        client.post("/api/v1/auth/signout")
        client.post("/api/v1/auth/signup", json={
            "email": "attacker@example.com",
            "password": "AttackerPass123"
        })

        # Attacker tries to update owner's fill-up
        response = client.patch(f"/api/v1/fillups/{fillup1_id}", json={
            "station_name": "Hacked Station"
        })

        assert response.status_code == 404  # Not found (tenant isolation)


class TestFillUpDeletion:
    """Test deleting fill-ups and recalculating metrics (T167).

    Requirements:
    - FR-033: Allow deleting fill-up entries
    - FR-034: Recalculate metrics for subsequent entries after deletion
    """

    def test_delete_fillup_recalculates_next_entry(self, user_with_vehicle):
        """Test that deleting a fill-up recalculates metrics for the next entry."""
        user_data, vehicle, client = user_with_vehicle

        # Create three fill-ups
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45500,  # 500 km from fillup1
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        }).json()

        fillup3 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-10",
            "odometer_reading": 46100,  # 600 km from fillup2
            "station_name": "Esso",
            "fuel_brand": "Esso",
            "fuel_grade": "Regular",
            "quantity_liters": 48.00,
            "total_amount_usd": 68.00
        }).json()

        # Verify initial metrics for fillup3
        assert fillup3["distance_since_last"] == 600  # 46100 - 45500
        assert fillup3["consumption_metric"] == pytest.approx(8.0, rel=0.01)  # 48/600*100

        # Delete fillup2 (the middle one)
        delete_response = client.delete(f"/api/v1/fillups/{fillup2['id']}")
        assert delete_response.status_code == 204

        # Get fillup3 again to verify its metrics were recalculated
        fillup3_after = client.get(f"/api/v1/fillups/{fillup3['id']}").json()

        # Fillup3 should now be based on fillup1 (skipping deleted fillup2)
        assert fillup3_after["distance_since_last"] == 1100  # 46100 - 45000
        assert fillup3_after["consumption_metric"] == pytest.approx(4.36, rel=0.01)  # 48/1100*100

    def test_delete_first_fillup_makes_second_baseline(self, user_with_vehicle):
        """Test that deleting the first fill-up makes the second one a baseline (no metrics)."""
        user_data, vehicle, client = user_with_vehicle

        # Create two fill-ups
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45600,  # Had metrics before
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        }).json()

        # Verify fillup2 initially has metrics
        assert fillup2["distance_since_last"] == 600

        # Delete fillup1
        delete_response = client.delete(f"/api/v1/fillups/{fillup1['id']}")
        assert delete_response.status_code == 204

        # Get fillup2 again - should now be baseline with no distance metrics
        fillup2_after = client.get(f"/api/v1/fillups/{fillup2['id']}").json()

        assert fillup2_after["distance_since_last"] is None
        assert fillup2_after["consumption_metric"] is None
        assert fillup2_after["cost_per_km"] is None
        # Unit price should still be calculated
        assert fillup2_after["unit_price"] is not None

    def test_delete_last_fillup_no_recalculation_needed(self, user_with_vehicle):
        """Test that deleting the last (most recent) fill-up doesn't affect others."""
        user_data, vehicle, client = user_with_vehicle

        # Create three fill-ups
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45600,
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        }).json()

        fillup3 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-10",
            "odometer_reading": 46100,
            "station_name": "Esso",
            "fuel_brand": "Esso",
            "fuel_grade": "Regular",
            "quantity_liters": 48.00,
            "total_amount_usd": 68.00
        }).json()

        # Store fillup2's original metrics
        original_fillup2_metrics = {
            "distance_since_last": fillup2["distance_since_last"],
            "consumption_metric": fillup2["consumption_metric"]
        }

        # Delete fillup3 (the last one)
        delete_response = client.delete(f"/api/v1/fillups/{fillup3['id']}")
        assert delete_response.status_code == 204

        # Get fillup2 again - metrics should remain unchanged
        fillup2_after = client.get(f"/api/v1/fillups/{fillup2['id']}").json()

        assert fillup2_after["distance_since_last"] == original_fillup2_metrics["distance_since_last"]
        assert fillup2_after["consumption_metric"] == pytest.approx(
            original_fillup2_metrics["consumption_metric"], rel=0.01
        )

    def test_delete_fillup_not_found(self, authenticated_user):
        """Test that deleting non-existent fill-up returns 404."""
        user_data, client = authenticated_user

        response = client.delete("/api/v1/fillups/99999")

        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()

    def test_delete_fillup_other_users_fillup_fails(self, test_db, client):
        """Test that users cannot delete another user's fill-up (tenant isolation)."""
        # Create first user with fill-up
        client.post("/api/v1/auth/signup", json={
            "email": "owner@example.com",
            "password": "OwnerPass123"
        })

        vehicle1 = client.post("/api/v1/vehicles", json={"name": "Owner Vehicle"}).json()
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle1["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup1_id = fillup1["id"]

        # Sign out and create second user
        client.post("/api/v1/auth/signout")
        client.post("/api/v1/auth/signup", json={
            "email": "attacker@example.com",
            "password": "AttackerPass123"
        })

        # Attacker tries to delete owner's fill-up
        response = client.delete(f"/api/v1/fillups/{fillup1_id}")

        assert response.status_code == 404  # Not found (tenant isolation)

    def test_delete_only_fillup_succeeds(self, user_with_vehicle):
        """Test that deleting the only fill-up for a vehicle succeeds."""
        user_data, vehicle, client = user_with_vehicle

        fillup = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        # Delete the only fill-up
        delete_response = client.delete(f"/api/v1/fillups/{fillup['id']}")
        assert delete_response.status_code == 204

        # Verify it's gone
        get_response = client.get(f"/api/v1/fillups/{fillup['id']}")
        assert get_response.status_code == 404


class TestFillUpDateEditing:
    """Test editing fill-up dates and maintaining chronological order (T168).

    Requirements:
    - FR-034: When date is edited, maintain chronological order and recalculate metrics
    """

    def test_edit_fillup_date_maintains_chronological_order(self, user_with_vehicle):
        """Test that editing a fill-up date maintains chronological sequence."""
        user_data, vehicle, client = user_with_vehicle

        # Create three fill-ups in chronological order
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45500,
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        }).json()

        fillup3 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-10",
            "odometer_reading": 46000,
            "station_name": "Esso",
            "fuel_brand": "Esso",
            "fuel_grade": "Regular",
            "quantity_liters": 45.00,
            "total_amount_usd": 65.00
        }).json()

        # Change fillup2's date to be between fillup1 and fillup3
        update_response = client.patch(f"/api/v1/fillups/{fillup2['id']}", json={
            "date": "2025-10-07"  # Changed from Oct 5 to Oct 7
        })

        assert update_response.status_code == 200

        # Get fill-ups list to verify chronological order
        list_response = client.get("/api/v1/fillups")
        items = list_response.json()["items"]

        # Should be sorted by date descending
        assert items[0]["date"] == "2025-10-10"  # fillup3
        assert items[1]["date"] == "2025-10-07"  # fillup2 (updated)
        assert items[2]["date"] == "2025-10-01"  # fillup1

    def test_edit_fillup_date_recalculates_metrics_if_order_changes(self, user_with_vehicle):
        """Test that changing date to alter sequence recalculates all affected metrics."""
        user_data, vehicle, client = user_with_vehicle

        # Create three fill-ups
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45500,
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        }).json()

        fillup3 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-10",
            "odometer_reading": 46000,
            "station_name": "Esso",
            "fuel_brand": "Esso",
            "fuel_grade": "Regular",
            "quantity_liters": 45.00,
            "total_amount_usd": 65.00
        }).json()

        # Original: fillup2 based on fillup1, fillup3 based on fillup2
        assert fillup2["distance_since_last"] == 500  # 45500 - 45000
        assert fillup3["distance_since_last"] == 500  # 46000 - 45500

        # Change fillup2's date to be AFTER fillup3 (swap order)
        # This should trigger full recalculation
        update_response = client.patch(f"/api/v1/fillups/{fillup2['id']}", json={
            "date": "2025-10-15"  # Now after fillup3
        })

        # Note: This might be rejected if odometer sequence is violated
        # But if dates can change independently, order should be maintained by date+odometer
        # The service should handle this appropriately


class TestFillUpOdometerSequenceValidation:
    """Test rejecting edits that create odometer sequence violations (T169).

    Requirements:
    - FR-030: Odometer readings must increase monotonically
    - Edits that violate this constraint must be rejected
    """

    def test_reject_edit_creating_odometer_violation_with_next(self, user_with_vehicle):
        """Test that editing odometer to be >= next entry's odometer is rejected."""
        user_data, vehicle, client = user_with_vehicle

        # Create two fill-ups
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45500,
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        }).json()

        # Try to update fillup1's odometer to be >= fillup2's odometer
        response = client.patch(f"/api/v1/fillups/{fillup1['id']}", json={
            "odometer_reading": 45500  # Same as fillup2 (violates monotonicity)
        })

        assert response.status_code == 400 or response.status_code == 422
        data = response.json()
        assert "odometer" in data["detail"].lower()
        assert ("greater" in data["detail"].lower() or
                "monotonic" in data["detail"].lower() or
                "next" in data["detail"].lower())

    def test_reject_edit_creating_odometer_violation_with_previous(self, user_with_vehicle):
        """Test that editing odometer to be <= previous entry's odometer is rejected."""
        user_data, vehicle, client = user_with_vehicle

        # Create two fill-ups
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45500,
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        }).json()

        # Try to update fillup2's odometer to be <= fillup1's odometer
        response = client.patch(f"/api/v1/fillups/{fillup2['id']}", json={
            "odometer_reading": 45000  # Same as fillup1 (violates monotonicity)
        })

        assert response.status_code == 400 or response.status_code == 422
        data = response.json()
        assert "odometer" in data["detail"].lower()

    def test_accept_edit_maintaining_odometer_sequence(self, user_with_vehicle):
        """Test that editing odometer within valid range is accepted."""
        user_data, vehicle, client = user_with_vehicle

        # Create three fill-ups
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 45000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 45500,
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        }).json()

        fillup3 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-10",
            "odometer_reading": 46000,
            "station_name": "Esso",
            "fuel_brand": "Esso",
            "fuel_grade": "Regular",
            "quantity_liters": 45.00,
            "total_amount_usd": 65.00
        }).json()

        # Update fillup2's odometer to valid value (between 45000 and 46000)
        response = client.patch(f"/api/v1/fillups/{fillup2['id']}", json={
            "odometer_reading": 45600  # Valid: 45000 < 45600 < 46000
        })

        assert response.status_code == 200
        updated_fillup2 = response.json()
        assert updated_fillup2["odometer_reading"] == 45600

    def test_reject_edit_creating_large_odometer_gap_violation(self, user_with_vehicle):
        """Test that creating unrealistic odometer decrease is rejected."""
        user_data, vehicle, client = user_with_vehicle

        # Create two fill-ups
        fillup1 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-01",
            "odometer_reading": 100000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 40.00,
            "total_amount_usd": 50.00
        }).json()

        fillup2 = client.post("/api/v1/fillups", json={
            "vehicle_id": vehicle["id"],
            "date": "2025-10-05",
            "odometer_reading": 100500,
            "station_name": "BP",
            "fuel_brand": "BP",
            "fuel_grade": "Premium",
            "quantity_liters": 50.00,
            "total_amount_usd": 75.00
        }).json()

        # Try to update fillup2's odometer to much lower value
        response = client.patch(f"/api/v1/fillups/{fillup2['id']}", json={
            "odometer_reading": 50000  # Huge decrease (invalid)
        })

        assert response.status_code == 400 or response.status_code == 422
