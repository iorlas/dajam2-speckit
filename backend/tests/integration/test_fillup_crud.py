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
