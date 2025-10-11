"""Integration tests for user data export and account deletion.

This module tests User Story 9 functionality:
- T180: Data export CSV format (headers, all fill-ups and vehicles)
- T181: Account deletion (cascade delete user, vehicles, fill-ups)
- T182: Deleted account authentication failure
- T183: Data export completion within 10 seconds for 5,000 entries (SC-012)

Following TDD principle: Tests written FIRST before implementation.

These tests verify the complete data export and account deletion flow from
API endpoints through services to database operations.
"""

import pytest
import time
import csv
from io import StringIO
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date, timedelta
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
    """Create and authenticate a test user."""
    signup_data = {
        "email": "testuser@example.com",
        "password": "TestPass123",
        "display_name": "Test User"
    }
    response = client.post("/api/v1/auth/signup", json=signup_data)
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def user_with_data(client, authenticated_user):
    """Create user with vehicles and fill-ups for testing export/deletion."""
    # Create first vehicle
    vehicle1 = client.post("/api/v1/vehicles", json={
        "name": "Honda Civic",
        "make": "Honda",
        "model": "Civic",
        "year": 2020,
        "fuelType": "Gasoline"
    }).json()

    # Create second vehicle
    vehicle2 = client.post("/api/v1/vehicles", json={
        "name": "Toyota Camry",
        "make": "Toyota",
        "model": "Camry",
        "year": 2019,
        "fuelType": "Gasoline"
    }).json()

    # Create fill-ups for vehicle 1
    fillup1_data = {
        "vehicleId": vehicle1["id"],
        "date": "2025-01-01",
        "odometerReading": 10000,
        "stationName": "Shell Downtown",
        "fuelBrand": "Shell",
        "fuelGrade": "Regular",
        "quantityLiters": 40.00,
        "totalAmountUsd": 50.00,
        "notes": "First fill-up"
    }
    fillup1 = client.post("/api/v1/fillups", json=fillup1_data).json()

    fillup2_data = {
        "vehicleId": vehicle1["id"],
        "date": "2025-01-10",
        "odometerReading": 10500,
        "stationName": "Chevron Uptown",
        "fuelBrand": "Chevron",
        "fuelGrade": "Premium",
        "quantityLiters": 42.50,
        "totalAmountUsd": 60.00,
        "notes": "Second fill-up"
    }
    fillup2 = client.post("/api/v1/fillups", json=fillup2_data).json()

    # Create fill-up for vehicle 2
    fillup3_data = {
        "vehicleId": vehicle2["id"],
        "date": "2025-01-05",
        "odometerReading": 20000,
        "stationName": "BP Station",
        "fuelBrand": "BP",
        "fuelGrade": "Regular",
        "quantityLiters": 45.00,
        "totalAmountUsd": 55.00,
        "notes": "Third fill-up"
    }
    fillup3 = client.post("/api/v1/fillups", json=fillup3_data).json()

    return {
        "user": authenticated_user,
        "vehicles": [vehicle1, vehicle2],
        "fillups": [fillup1, fillup2, fillup3]
    }


class TestDataExport:
    """Test data export functionality (T180, T183)."""

    def test_export_csv_format_and_headers(self, client, user_with_data):
        """Test T180: Data export CSV format with correct headers and all data."""
        response = client.get("/api/v1/users/me/export")

        assert response.status_code == 200
        assert response.headers["content-type"] == "text/csv; charset=utf-8"

        # Parse CSV content
        csv_content = response.text
        csv_reader = csv.DictReader(StringIO(csv_content))

        # Verify headers
        expected_headers = {
            "vehicle_name", "vehicle_make", "vehicle_model", "vehicle_year", "fuel_type",
            "date", "odometer_reading", "station_name", "fuel_brand", "fuel_grade",
            "quantity_liters", "total_amount_usd", "notes",
            "distance_since_last", "unit_price", "consumption_metric", "cost_per_km"
        }
        actual_headers = set(csv_reader.fieldnames)
        assert expected_headers == actual_headers, f"Headers mismatch. Expected: {expected_headers}, Got: {actual_headers}"

        # Verify all fill-ups are included
        rows = list(csv_reader)
        assert len(rows) == 3, f"Expected 3 fill-ups in CSV, got {len(rows)}"

        # Verify data integrity for first row (sorted by date)
        first_row = rows[0]
        assert first_row["vehicle_name"] == "Honda Civic"
        assert first_row["vehicle_make"] == "Honda"
        assert first_row["date"] == "2025-01-01"
        assert first_row["odometer_reading"] == "10000"
        assert first_row["station_name"] == "Shell Downtown"
        assert first_row["fuel_brand"] == "Shell"
        assert first_row["quantity_liters"] == "40.0"
        assert first_row["notes"] == "First fill-up"

        # Verify calculated metrics are included (should be empty for first fill-up)
        assert first_row["distance_since_last"] == "" or first_row["distance_since_last"] == "None"

        # Verify second fill-up has calculated metrics
        second_row = [r for r in rows if r["date"] == "2025-01-10"][0]
        assert second_row["distance_since_last"] == "500"
        assert float(second_row["unit_price"]) > 0
        assert float(second_row["consumption_metric"]) > 0

    def test_export_empty_data(self, client, authenticated_user):
        """Test data export with no vehicles or fill-ups."""
        response = client.get("/api/v1/users/me/export")

        assert response.status_code == 200
        assert response.headers["content-type"] == "text/csv; charset=utf-8"

        # Parse CSV - should have headers but no data rows
        csv_content = response.text
        csv_reader = csv.DictReader(StringIO(csv_content))
        rows = list(csv_reader)
        assert len(rows) == 0, "Empty export should have no data rows"

    def test_export_only_vehicles_no_fillups(self, client, authenticated_user):
        """Test data export with vehicles but no fill-ups."""
        # Create vehicle without fill-ups
        client.post("/api/v1/vehicles", json={
            "name": "Empty Vehicle",
            "make": "Toyota",
            "model": "Corolla"
        })

        response = client.get("/api/v1/users/me/export")

        assert response.status_code == 200
        # Should have headers but no data rows (only fill-ups are exported)
        csv_content = response.text
        csv_reader = csv.DictReader(StringIO(csv_content))
        rows = list(csv_reader)
        assert len(rows) == 0, "Export should have no rows when there are no fill-ups"

    def test_export_unauthenticated(self, client):
        """Test that export requires authentication."""
        # Create a new client without authentication
        app.dependency_overrides[get_db] = override_get_db
        with TestClient(app) as unauthenticated_client:
            response = unauthenticated_client.get("/api/v1/users/me/export")
            assert response.status_code == 401

    def test_export_performance_5000_entries(self, client, authenticated_user):
        """Test T183: Data export completes within 10 seconds for 5,000 entries (SC-012).

        Note: This test creates 5,000 fill-up entries to validate performance requirements.
        It may take several seconds to set up the test data.
        """
        # Create a vehicle for test data
        vehicle = client.post("/api/v1/vehicles", json={
            "name": "Performance Test Vehicle",
            "make": "Honda",
            "model": "Accord"
        }).json()

        # Create 5,000 fill-up entries
        base_date = date(2020, 1, 1)
        base_odometer = 1000

        print("\nCreating 5,000 fill-up entries for performance test...")
        for i in range(5000):
            fillup_date = base_date + timedelta(days=i)
            odometer = base_odometer + (i * 100)  # Increment by 100 km each time

            fillup_data = {
                "vehicleId": vehicle["id"],
                "date": fillup_date.isoformat(),
                "odometerReading": odometer,
                "stationName": f"Station {i % 10}",
                "fuelBrand": f"Brand {i % 5}",
                "fuelGrade": "Regular" if i % 2 == 0 else "Premium",
                "quantityLiters": 40.00 + (i % 20),
                "totalAmountUsd": 50.00 + (i % 30),
                "notes": f"Fill-up {i}"
            }
            response = client.post("/api/v1/fillups", json=fillup_data)
            assert response.status_code == 201, f"Failed to create fill-up {i}"

            # Progress indicator every 1000 entries
            if (i + 1) % 1000 == 0:
                print(f"  Created {i + 1} fill-ups...")

        print("Setup complete. Testing export performance...")

        # Measure export time
        start_time = time.time()
        response = client.get("/api/v1/users/me/export")
        end_time = time.time()

        assert response.status_code == 200
        export_duration = end_time - start_time

        print(f"Export completed in {export_duration:.2f} seconds")

        # Verify performance requirement (SC-012: < 10 seconds)
        assert export_duration < 10.0, f"Export took {export_duration:.2f} seconds, expected < 10 seconds"

        # Verify all entries are exported
        csv_content = response.text
        csv_reader = csv.DictReader(StringIO(csv_content))
        rows = list(csv_reader)
        assert len(rows) == 5000, f"Expected 5000 fill-ups in export, got {len(rows)}"


class TestAccountDeletion:
    """Test account deletion functionality (T181, T182)."""

    def test_delete_account_cascade_deletes_all_data(self, client, user_with_data):
        """Test T181: Account deletion cascades to vehicles and fill-ups."""
        user = user_with_data["user"]

        # Verify data exists before deletion
        vehicles_before = client.get("/api/v1/vehicles").json()
        assert len(vehicles_before) == 2, "Should have 2 vehicles before deletion"

        fillups_before = client.get("/api/v1/fillups").json()
        assert fillups_before["total"] == 3, "Should have 3 fill-ups before deletion"

        # Delete account
        response = client.delete("/api/v1/users/me")
        assert response.status_code == 204

        # Verify session is invalidated (can't access protected endpoints)
        session_response = client.get("/api/v1/auth/session")
        assert session_response.status_code == 401, "Session should be invalidated after account deletion"

        # Try to access vehicles (should fail - not authenticated)
        vehicles_after = client.get("/api/v1/vehicles")
        assert vehicles_after.status_code == 401, "Should not be able to access vehicles after account deletion"

    def test_delete_account_removes_user_from_database(self, client, user_with_data):
        """Test that deleted user cannot be found in database."""
        user_email = user_with_data["user"]["email"]

        # Delete account
        response = client.delete("/api/v1/users/me")
        assert response.status_code == 204

        # Try to sign in with deleted account credentials
        signin_response = client.post("/api/v1/auth/signin", json={
            "email": user_email,
            "password": "TestPass123"
        })

        # T182: Deleted account authentication should fail
        assert signin_response.status_code == 401
        assert "invalid" in signin_response.json()["detail"].lower() or \
               "not found" in signin_response.json()["detail"].lower()

    def test_deleted_account_authentication_failure(self, client, authenticated_user):
        """Test T182: Deleted account cannot sign in."""
        user_email = authenticated_user["email"]

        # Delete account
        client.delete("/api/v1/users/me")

        # Create new client to ensure clean session
        app.dependency_overrides[get_db] = override_get_db
        with TestClient(app) as new_client:
            # Attempt to sign in with deleted account
            response = new_client.post("/api/v1/auth/signin", json={
                "email": user_email,
                "password": "TestPass123"
            })

            assert response.status_code == 401
            data = response.json()
            assert "detail" in data

    def test_delete_account_unauthenticated(self, client):
        """Test that account deletion requires authentication."""
        # Try to delete without authentication
        app.dependency_overrides[get_db] = override_get_db
        with TestClient(app) as unauthenticated_client:
            response = unauthenticated_client.delete("/api/v1/users/me")
            assert response.status_code == 401

    def test_delete_account_idempotency(self, client, authenticated_user):
        """Test that deleting an already deleted account handles gracefully."""
        # First deletion should succeed
        response1 = client.delete("/api/v1/users/me")
        assert response1.status_code == 204

        # Second deletion should fail (no session)
        response2 = client.delete("/api/v1/users/me")
        assert response2.status_code == 401

    def test_account_deletion_with_large_dataset(self, client, authenticated_user):
        """Test account deletion with many vehicles and fill-ups."""
        # Create 10 vehicles
        vehicles = []
        for i in range(10):
            vehicle = client.post("/api/v1/vehicles", json={
                "name": f"Vehicle {i}",
                "make": "Toyota",
                "model": "Camry"
            }).json()
            vehicles.append(vehicle)

        # Create 100 fill-ups across vehicles
        base_date = date(2025, 1, 1)
        for i in range(100):
            vehicle_id = vehicles[i % 10]["id"]
            fillup_date = base_date + timedelta(days=i)

            client.post("/api/v1/fillups", json={
                "vehicleId": vehicle_id,
                "date": fillup_date.isoformat(),
                "odometerReading": 10000 + (i * 100),
                "stationName": f"Station {i}",
                "fuelBrand": "Shell",
                "fuelGrade": "Regular",
                "quantityLiters": 40.00,
                "totalAmountUsd": 50.00
            })

        # Verify data exists
        fillups = client.get("/api/v1/fillups").json()
        assert fillups["total"] == 100

        # Delete account (should cascade delete all data)
        response = client.delete("/api/v1/users/me")
        assert response.status_code == 204


class TestDataExportAndDeletionSecurity:
    """Test security aspects of data export and deletion."""

    def test_export_tenant_isolation(self, client):
        """Test that users can only export their own data."""
        # Create first user
        user1_data = {
            "email": "user1@example.com",
            "password": "User1Pass123"
        }
        client.post("/api/v1/auth/signup", json=user1_data)

        # Create vehicle and fill-up for user1
        vehicle1 = client.post("/api/v1/vehicles", json={
            "name": "User1 Vehicle"
        }).json()
        client.post("/api/v1/fillups", json={
            "vehicleId": vehicle1["id"],
            "date": "2025-01-01",
            "odometerReading": 10000,
            "stationName": "Shell",
            "fuelBrand": "Shell",
            "fuelGrade": "Regular",
            "quantityLiters": 40.00,
            "totalAmountUsd": 50.00
        })

        # Sign out user1
        client.post("/api/v1/auth/signout")

        # Create and sign in user2
        user2_data = {
            "email": "user2@example.com",
            "password": "User2Pass123"
        }
        client.post("/api/v1/auth/signup", json=user2_data)

        # Create vehicle and fill-up for user2
        vehicle2 = client.post("/api/v1/vehicles", json={
            "name": "User2 Vehicle"
        }).json()
        client.post("/api/v1/fillups", json={
            "vehicleId": vehicle2["id"],
            "date": "2025-01-02",
            "odometerReading": 20000,
            "stationName": "Chevron",
            "fuelBrand": "Chevron",
            "fuelGrade": "Regular",
            "quantityLiters": 45.00,
            "totalAmountUsd": 55.00
        })

        # Export data for user2
        response = client.get("/api/v1/users/me/export")
        assert response.status_code == 200

        # Verify only user2's data is exported
        csv_content = response.text
        csv_reader = csv.DictReader(StringIO(csv_content))
        rows = list(csv_reader)

        assert len(rows) == 1, "Should only export user2's fill-up"
        assert rows[0]["vehicle_name"] == "User2 Vehicle"
        assert rows[0]["station_name"] == "Chevron"
        assert "User1" not in csv_content, "User1's data should not appear in user2's export"

    def test_deletion_tenant_isolation(self, client):
        """Test that deleting one account doesn't affect other accounts."""
        # Create user1 with data
        client.post("/api/v1/auth/signup", json={
            "email": "user1@example.com",
            "password": "User1Pass123"
        })
        vehicle1 = client.post("/api/v1/vehicles", json={"name": "User1 Vehicle"}).json()
        client.post("/api/v1/fillups", json={
            "vehicleId": vehicle1["id"],
            "date": "2025-01-01",
            "odometerReading": 10000,
            "stationName": "Shell",
            "fuelBrand": "Shell",
            "fuelGrade": "Regular",
            "quantityLiters": 40.00,
            "totalAmountUsd": 50.00
        })

        # Sign out user1
        client.post("/api/v1/auth/signout")

        # Create user2 with data
        client.post("/api/v1/auth/signup", json={
            "email": "user2@example.com",
            "password": "User2Pass123"
        })
        vehicle2 = client.post("/api/v1/vehicles", json={"name": "User2 Vehicle"}).json()
        client.post("/api/v1/fillups", json={
            "vehicleId": vehicle2["id"],
            "date": "2025-01-02",
            "odometerReading": 20000,
            "stationName": "Chevron",
            "fuelBrand": "Chevron",
            "fuelGrade": "Regular",
            "quantityLiters": 45.00,
            "totalAmountUsd": 55.00
        })

        # Delete user2's account
        delete_response = client.delete("/api/v1/users/me")
        assert delete_response.status_code == 204

        # Sign in as user1 and verify their data still exists
        app.dependency_overrides[get_db] = override_get_db
        with TestClient(app) as new_client:
            signin_response = new_client.post("/api/v1/auth/signin", json={
                "email": "user1@example.com",
                "password": "User1Pass123"
            })
            assert signin_response.status_code == 200

            # Check user1's vehicles still exist
            vehicles = new_client.get("/api/v1/vehicles").json()
            assert len(vehicles) == 1
            assert vehicles[0]["name"] == "User1 Vehicle"

            # Check user1's fill-ups still exist
            fillups = new_client.get("/api/v1/fillups").json()
            assert fillups["total"] == 1
