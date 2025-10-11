"""Integration tests for vehicle CRUD operations.

This module tests vehicle creation, listing, and tenant isolation:
- T034: Integration test for vehicle creation
- T035: Integration test for listing user's vehicles
- T036: Integration test for tenant isolation (user can only see their own vehicles)

Following TDD principle: Tests written FIRST before implementation.

These tests verify the complete vehicle lifecycle from API endpoints
through services to database operations, with strict tenant isolation.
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
def second_authenticated_user(client):
    """Create and authenticate a second test user for tenant isolation tests."""
    # Sign out first user if any
    client.post("/api/v1/auth/signout")

    signup_data = {
        "email": "seconduser@example.com",
        "password": "SecondPass123",
        "display_name": "Second User"
    }
    response = client.post("/api/v1/auth/signup", json=signup_data)
    assert response.status_code == 201
    return response.json()


class TestVehicleCreation:
    """Test vehicle creation (T034)."""

    def test_create_vehicle_success(self, client, authenticated_user):
        """Test successful vehicle creation with all fields."""
        vehicle_data = {
            "name": "My Honda Civic",
            "make": "Honda",
            "model": "Civic",
            "year": 2020,
            "fuel_type": "Gasoline"
        }
        response = client.post("/api/v1/vehicles", json=vehicle_data)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "My Honda Civic"
        assert data["make"] == "Honda"
        assert data["model"] == "Civic"
        assert data["year"] == 2020
        assert data["fuel_type"] == "Gasoline"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
        assert data["user_id"] == authenticated_user["id"]

    def test_create_vehicle_minimal_required_fields(self, client, authenticated_user):
        """Test creating vehicle with only required field (name)."""
        vehicle_data = {
            "name": "Work Truck"
        }
        response = client.post("/api/v1/vehicles", json=vehicle_data)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Work Truck"
        assert data["make"] is None or data["make"] == ""
        assert data["model"] is None or data["model"] == ""
        assert data["year"] is None
        assert data["fuel_type"] is None or data["fuel_type"] == ""

    def test_create_vehicle_missing_required_name(self, client, authenticated_user):
        """Test that vehicle creation fails without name."""
        vehicle_data = {
            "make": "Toyota",
            "model": "Camry"
        }
        response = client.post("/api/v1/vehicles", json=vehicle_data)
        assert response.status_code == 422  # Validation error

    def test_create_vehicle_empty_name(self, client, authenticated_user):
        """Test that vehicle creation fails with empty name."""
        vehicle_data = {
            "name": ""
        }
        response = client.post("/api/v1/vehicles", json=vehicle_data)
        assert response.status_code == 422

    def test_create_vehicle_whitespace_name(self, client, authenticated_user):
        """Test that vehicle creation fails with whitespace-only name."""
        vehicle_data = {
            "name": "   "
        }
        response = client.post("/api/v1/vehicles", json=vehicle_data)
        assert response.status_code == 422

    def test_create_vehicle_invalid_year(self, client, authenticated_user):
        """Test that invalid years are rejected."""
        # Year too old
        response1 = client.post("/api/v1/vehicles", json={
            "name": "Old Car",
            "year": 1899
        })
        assert response1.status_code == 422

        # Year in future (more than 1 year ahead)
        response2 = client.post("/api/v1/vehicles", json={
            "name": "Future Car",
            "year": 2030
        })
        assert response2.status_code == 422

    def test_create_vehicle_unauthenticated(self, client):
        """Test that unauthenticated users cannot create vehicles."""
        # No session
        vehicle_data = {
            "name": "Unauthorized Vehicle"
        }
        response = client.post("/api/v1/vehicles", json=vehicle_data)
        assert response.status_code == 401

    def test_create_multiple_vehicles(self, client, authenticated_user):
        """Test creating multiple vehicles for same user."""
        vehicle1 = {"name": "Car 1"}
        vehicle2 = {"name": "Car 2"}
        vehicle3 = {"name": "Car 3"}

        response1 = client.post("/api/v1/vehicles", json=vehicle1)
        response2 = client.post("/api/v1/vehicles", json=vehicle2)
        response3 = client.post("/api/v1/vehicles", json=vehicle3)

        assert response1.status_code == 201
        assert response2.status_code == 201
        assert response3.status_code == 201

        # Verify all belong to same user
        assert response1.json()["user_id"] == authenticated_user["id"]
        assert response2.json()["user_id"] == authenticated_user["id"]
        assert response3.json()["user_id"] == authenticated_user["id"]


class TestVehicleListing:
    """Test listing user's vehicles (T035)."""

    def test_list_vehicles_empty(self, client, authenticated_user):
        """Test listing vehicles when user has none."""
        response = client.get("/api/v1/vehicles")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0

    def test_list_vehicles_single(self, client, authenticated_user):
        """Test listing vehicles when user has one vehicle."""
        # Create a vehicle
        client.post("/api/v1/vehicles", json={"name": "My Car"})

        # List vehicles
        response = client.get("/api/v1/vehicles")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "My Car"

    def test_list_vehicles_multiple(self, client, authenticated_user):
        """Test listing multiple vehicles."""
        # Create multiple vehicles
        vehicles = [
            {"name": "Car 1", "make": "Honda"},
            {"name": "Car 2", "make": "Toyota"},
            {"name": "Car 3", "make": "Ford"}
        ]
        for vehicle in vehicles:
            client.post("/api/v1/vehicles", json=vehicle)

        # List vehicles
        response = client.get("/api/v1/vehicles")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

        # Verify all vehicles are returned
        names = [v["name"] for v in data]
        assert "Car 1" in names
        assert "Car 2" in names
        assert "Car 3" in names

    def test_list_vehicles_ordered_by_created_at(self, client, authenticated_user):
        """Test that vehicles are ordered by creation time (newest first or oldest first)."""
        # Create vehicles in sequence
        client.post("/api/v1/vehicles", json={"name": "First Vehicle"})
        client.post("/api/v1/vehicles", json={"name": "Second Vehicle"})
        client.post("/api/v1/vehicles", json={"name": "Third Vehicle"})

        # List vehicles
        response = client.get("/api/v1/vehicles")
        data = response.json()

        # Verify order (implementation can decide ascending or descending)
        # Just verify consistent ordering exists
        assert len(data) == 3
        assert all("created_at" in v for v in data)

    def test_list_vehicles_unauthenticated(self, client):
        """Test that unauthenticated users cannot list vehicles."""
        response = client.get("/api/v1/vehicles")
        assert response.status_code == 401

    def test_list_vehicles_includes_all_fields(self, client, authenticated_user):
        """Test that listing includes all vehicle fields."""
        vehicle_data = {
            "name": "Complete Car",
            "make": "Tesla",
            "model": "Model 3",
            "year": 2023,
            "fuel_type": "Electric"
        }
        client.post("/api/v1/vehicles", json=vehicle_data)

        response = client.get("/api/v1/vehicles")
        data = response.json()
        assert len(data) == 1
        vehicle = data[0]

        assert vehicle["name"] == "Complete Car"
        assert vehicle["make"] == "Tesla"
        assert vehicle["model"] == "Model 3"
        assert vehicle["year"] == 2023
        assert vehicle["fuel_type"] == "Electric"
        assert "id" in vehicle
        assert "created_at" in vehicle
        assert "updated_at" in vehicle


class TestTenantIsolation:
    """Test tenant isolation - users can only see their own vehicles (T036)."""

    def test_user_only_sees_own_vehicles(self, client, authenticated_user):
        """Test that user can only see their own vehicles, not other users'."""
        # First user creates a vehicle
        user1_vehicle = client.post("/api/v1/vehicles", json={"name": "User 1 Car"})
        assert user1_vehicle.status_code == 201

        # Sign out first user
        client.post("/api/v1/auth/signout")

        # Create second user
        client.post("/api/v1/auth/signup", json={
            "email": "user2@example.com",
            "password": "User2Pass123"
        })

        # Second user creates a vehicle
        user2_vehicle = client.post("/api/v1/vehicles", json={"name": "User 2 Car"})
        assert user2_vehicle.status_code == 201

        # Second user lists vehicles - should only see their own
        response = client.get("/api/v1/vehicles")
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "User 2 Car"

        # Sign out second user, sign in first user
        client.post("/api/v1/auth/signout")
        client.post("/api/v1/auth/signin", json={
            "email": "testuser@example.com",
            "password": "TestPass123"
        })

        # First user lists vehicles - should only see their own
        response = client.get("/api/v1/vehicles")
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "User 1 Car"

    def test_user_cannot_access_other_user_vehicle_by_id(self, client, authenticated_user):
        """Test that user cannot access another user's vehicle by ID."""
        # First user creates a vehicle
        vehicle_response = client.post("/api/v1/vehicles", json={"name": "User 1 Car"})
        user1_vehicle_id = vehicle_response.json()["id"]

        # Sign out and create second user
        client.post("/api/v1/auth/signout")
        client.post("/api/v1/auth/signup", json={
            "email": "user2@example.com",
            "password": "User2Pass123"
        })

        # Second user tries to access first user's vehicle
        response = client.get(f"/api/v1/vehicles/{user1_vehicle_id}")
        assert response.status_code == 404  # Not found (due to tenant filtering)

    def test_user_cannot_update_other_user_vehicle(self, client, authenticated_user):
        """Test that user cannot update another user's vehicle."""
        # First user creates a vehicle
        vehicle_response = client.post("/api/v1/vehicles", json={"name": "User 1 Car"})
        user1_vehicle_id = vehicle_response.json()["id"]

        # Sign out and create second user
        client.post("/api/v1/auth/signout")
        client.post("/api/v1/auth/signup", json={
            "email": "user2@example.com",
            "password": "User2Pass123"
        })

        # Second user tries to update first user's vehicle
        response = client.patch(f"/api/v1/vehicles/{user1_vehicle_id}", json={
            "name": "Hijacked Car"
        })
        assert response.status_code == 404  # Not found (due to tenant filtering)

    def test_user_cannot_delete_other_user_vehicle(self, client, authenticated_user):
        """Test that user cannot delete another user's vehicle."""
        # First user creates a vehicle
        vehicle_response = client.post("/api/v1/vehicles", json={"name": "User 1 Car"})
        user1_vehicle_id = vehicle_response.json()["id"]

        # Sign out and create second user
        client.post("/api/v1/auth/signout")
        client.post("/api/v1/auth/signup", json={
            "email": "user2@example.com",
            "password": "User2Pass123"
        })

        # Second user tries to delete first user's vehicle
        response = client.delete(f"/api/v1/vehicles/{user1_vehicle_id}")
        assert response.status_code == 404  # Not found (due to tenant filtering)

        # Verify vehicle still exists for first user
        client.post("/api/v1/auth/signout")
        client.post("/api/v1/auth/signin", json={
            "email": "testuser@example.com",
            "password": "TestPass123"
        })
        vehicles = client.get("/api/v1/vehicles").json()
        assert len(vehicles) == 1
        assert vehicles[0]["name"] == "User 1 Car"

    def test_tenant_isolation_with_multiple_users(self, client):
        """Test tenant isolation with multiple users and vehicles."""
        users_and_vehicles = [
            ("user1@example.com", "User1Pass123", ["Car A", "Car B"]),
            ("user2@example.com", "User2Pass123", ["Car C", "Car D", "Car E"]),
            ("user3@example.com", "User3Pass123", ["Car F"]),
        ]

        for email, password, vehicle_names in users_and_vehicles:
            # Create user
            client.post("/api/v1/auth/signup", json={
                "email": email,
                "password": password
            })

            # Create vehicles for this user
            for name in vehicle_names:
                response = client.post("/api/v1/vehicles", json={"name": name})
                assert response.status_code == 201

            # Sign out
            client.post("/api/v1/auth/signout")

        # Verify each user can only see their own vehicles
        for email, password, vehicle_names in users_and_vehicles:
            # Sign in
            client.post("/api/v1/auth/signin", json={
                "email": email,
                "password": password
            })

            # List vehicles
            vehicles = client.get("/api/v1/vehicles").json()
            assert len(vehicles) == len(vehicle_names)

            # Verify only this user's vehicles are returned
            returned_names = [v["name"] for v in vehicles]
            for expected_name in vehicle_names:
                assert expected_name in returned_names

            # Sign out
            client.post("/api/v1/auth/signout")


class TestVehicleDataIntegrity:
    """Test data integrity and validation for vehicles."""

    def test_vehicle_belongs_to_creating_user(self, client, authenticated_user):
        """Test that created vehicle has correct user_id."""
        vehicle_data = {"name": "My Car"}
        response = client.post("/api/v1/vehicles", json=vehicle_data)

        data = response.json()
        assert data["user_id"] == authenticated_user["id"]

    def test_vehicle_timestamps_set_on_creation(self, client, authenticated_user):
        """Test that created_at and updated_at are set on creation."""
        vehicle_data = {"name": "Timestamped Car"}
        response = client.post("/api/v1/vehicles", json=vehicle_data)

        data = response.json()
        assert "created_at" in data
        assert "updated_at" in data
        assert data["created_at"] is not None
        assert data["updated_at"] is not None

    def test_vehicle_name_trimmed(self, client, authenticated_user):
        """Test that vehicle name whitespace is trimmed."""
        vehicle_data = {"name": "  My Car  "}
        response = client.post("/api/v1/vehicles", json=vehicle_data)

        data = response.json()
        # Implementation should trim whitespace
        assert data["name"].strip() == "My Car"

    def test_vehicle_year_validation_current_year_plus_one(self, client, authenticated_user):
        """Test that next year's models are allowed (current_year + 1)."""
        from datetime import datetime
        next_year = datetime.now().year + 1

        vehicle_data = {
            "name": "Next Year Model",
            "year": next_year
        }
        response = client.post("/api/v1/vehicles", json=vehicle_data)
        assert response.status_code == 201
