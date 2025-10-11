"""
Integration tests for statistics endpoints

Tests for Phase 6 (User Story 4):
- T106: Integration test for dashboard statistics endpoint with multiple fill-ups
- T107: Integration test for dashboard with empty period (no fill-ups) returning null summary
- T108: Integration test for period selector (last 30/90 days, year-to-date)
- T109: Integration test for cost chart time series endpoint
- T110: Integration test for consumption chart time series endpoint
"""

import pytest
from datetime import datetime, timedelta
from fastapi.testclient import TestClient

# These imports will work once the endpoints are implemented
try:
    from src.main import app
    from src.models.user import User
    from src.models.vehicle import Vehicle
    from src.models.fillup import FillUp
    from src.db.session import SessionLocal
except ImportError:
    # Expected in TDD - tests written first
    pass


@pytest.fixture
def client():
    """Create a test client"""
    return TestClient(app)


@pytest.fixture
def test_user(client):
    """Create a test user and return auth session"""
    # Use a unique email for each test run to avoid conflicts
    import uuid
    unique_id = str(uuid.uuid4())[:8]

    signup_data = {
        "email": f"stats_test_{unique_id}@example.com",
        "password": "Test1234",
        "display_name": "Stats Test User"
    }
    response = client.post("/api/v1/auth/signup", json=signup_data)
    assert response.status_code == 201

    # Session cookie should be set automatically
    return client


@pytest.fixture
def test_vehicle(test_user):
    """Create a test vehicle"""
    vehicle_data = {
        "name": "Test Car",
        "make": "Toyota",
        "model": "Camry",
        "year": 2020,
        "fuel_type": "gasoline"
    }
    response = test_user.post("/api/v1/vehicles", json=vehicle_data)
    assert response.status_code == 201
    return response.json()


class TestDashboardStatisticsEndpoint:
    """T106: Integration test for dashboard statistics endpoint with multiple fill-ups"""

    def test_dashboard_statistics_with_multiple_fillups(self, test_user, test_vehicle):
        """Test dashboard statistics with multiple fill-ups over 30 days"""
        vehicle_id = test_vehicle['id']
        today = datetime.now()

        # Create fill-ups spanning 30 days
        fillups = [
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=25)).date().isoformat(),
                "odometer_reading": 10000,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 75.0,
                "notes": "First fill-up"
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=20)).date().isoformat(),
                "odometer_reading": 10600,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 48.0,
                "total_amount_usd": 72.0,
                "notes": "Second fill-up"
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=10)).date().isoformat(),
                "odometer_reading": 11200,
                "station_name": "Chevron",
                "fuel_brand": "Chevron",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 77.0,
                "notes": "Third fill-up"
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=3)).date().isoformat(),
                "odometer_reading": 11750,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 45.0,
                "total_amount_usd": 70.0,
                "notes": "Fourth fill-up"
            }
        ]

        # Create all fill-ups
        for fillup_data in fillups:
            response = test_user.post("/api/v1/fillups", json=fillup_data)
            assert response.status_code == 201

        # Request dashboard statistics for last 30 days
        response = test_user.get("/api/v1/statistics/dashboard?period=last_30_days")
        assert response.status_code == 200

        data = response.json()

        # Verify structure
        assert "summary" in data
        assert "period" in data

        summary = data['summary']

        # Verify summary fields exist
        assert "avg_consumption_metric" in summary
        assert "avg_cost_per_liter" in summary
        assert "total_spend" in summary
        assert "total_distance" in summary
        assert "avg_distance_per_day" in summary
        assert "fillup_count" in summary

        # Verify calculations
        # Total distance: (10600-10000) + (11200-10600) + (11750-11200) = 600 + 600 + 550 = 1750 km
        assert summary['total_distance'] == 1750

        # Total spend: 72.0 + 77.0 + 70.0 = 219.0 (first fill-up has no metrics)
        assert abs(summary['total_spend'] - 294.0) < 0.01  # All fill-ups

        # Fillup count: 4
        assert summary['fillup_count'] == 4

        # Average consumption should be calculated from fill-ups with metrics (2nd, 3rd, 4th)
        # 2nd: 48.0 / 600 * 100 = 8.0 L/100km
        # 3rd: 50.0 / 600 * 100 = 8.33 L/100km
        # 4th: 45.0 / 550 * 100 = 8.18 L/100km
        # Average: (8.0 + 8.33 + 8.18) / 3 = 8.17 L/100km
        assert abs(summary['avg_consumption_metric'] - 8.17) < 0.1

        # Average cost per liter: (72/48 + 77/50 + 70/45) / 3 = (1.5 + 1.54 + 1.56) / 3 ≈ 1.53
        assert abs(summary['avg_cost_per_liter'] - 1.53) < 0.05

    def test_dashboard_statistics_with_vehicle_filter(self, test_user, test_vehicle):
        """Test dashboard statistics filtered by specific vehicle"""
        vehicle_id = test_vehicle['id']

        # Create another vehicle
        vehicle2_data = {
            "name": "Test Truck",
            "make": "Ford",
            "model": "F-150",
            "year": 2019,
            "fuel_type": "diesel"
        }
        response = test_user.post("/api/v1/vehicles", json=vehicle2_data)
        assert response.status_code == 201
        vehicle2 = response.json()

        today = datetime.now()

        # Create fill-ups for both vehicles
        fillup_car = {
            "vehicle_id": vehicle_id,
            "date": (today - timedelta(days=10)).date().isoformat(),
            "odometer_reading": 10000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 50.0,
            "total_amount_usd": 75.0
        }

        fillup_truck = {
            "vehicle_id": vehicle2['id'],
            "date": (today - timedelta(days=10)).date().isoformat(),
            "odometer_reading": 50000,
            "station_name": "Chevron",
            "fuel_brand": "Chevron",
            "fuel_grade": "Diesel",
            "quantity_liters": 80.0,
            "total_amount_usd": 120.0
        }

        test_user.post("/api/v1/fillups", json=fillup_car)
        test_user.post("/api/v1/fillups", json=fillup_truck)

        # Request statistics for specific vehicle (car only)
        response = test_user.get(f"/api/v1/statistics/dashboard?period=last_30_days&vehicle_id={vehicle_id}")
        assert response.status_code == 200

        data = response.json()
        summary = data['summary']

        # Should only include car fill-up
        assert summary['fillup_count'] == 1
        assert summary['total_spend'] == 75.0


class TestDashboardWithEmptyPeriod:
    """T107: Integration test for dashboard with empty period (no fill-ups) returning null summary"""

    def test_dashboard_with_no_fillups(self, test_user, test_vehicle):
        """Test dashboard returns null summary when no fill-ups exist"""
        # Don't create any fill-ups

        response = test_user.get("/api/v1/statistics/dashboard?period=last_30_days")
        assert response.status_code == 200

        data = response.json()

        # Summary should be null or have all null values
        if data['summary'] is None:
            assert data['summary'] is None
        else:
            summary = data['summary']
            assert summary['avg_consumption_metric'] is None
            assert summary['avg_cost_per_liter'] is None
            assert summary['total_spend'] == 0.0
            assert summary['total_distance'] == 0
            assert summary['fillup_count'] == 0

    def test_dashboard_with_fillups_outside_period(self, test_user, test_vehicle):
        """Test dashboard with fill-ups outside the selected period"""
        vehicle_id = test_vehicle['id']
        today = datetime.now()

        # Create fill-up outside 30-day window
        fillup_data = {
            "vehicle_id": vehicle_id,
            "date": (today - timedelta(days=60)).date().isoformat(),
            "odometer_reading": 10000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 50.0,
            "total_amount_usd": 75.0
        }

        response = test_user.post("/api/v1/fillups", json=fillup_data)
        assert response.status_code == 201

        # Request statistics for last 30 days
        response = test_user.get("/api/v1/statistics/dashboard?period=last_30_days")
        assert response.status_code == 200

        data = response.json()

        # Should return empty/null summary (fillup is outside period)
        if data['summary'] is not None:
            summary = data['summary']
            assert summary['fillup_count'] == 0


class TestPeriodSelector:
    """T108: Integration test for period selector (last 30/90 days, year-to-date)"""

    def test_period_last_30_days(self, test_user, test_vehicle):
        """Test statistics with last_30_days period"""
        vehicle_id = test_vehicle['id']
        today = datetime.now()

        # Create fill-ups at different times
        fillup_recent = {
            "vehicle_id": vehicle_id,
            "date": (today - timedelta(days=15)).date().isoformat(),
            "odometer_reading": 10000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 50.0,
            "total_amount_usd": 75.0
        }

        fillup_old = {
            "vehicle_id": vehicle_id,
            "date": (today - timedelta(days=60)).date().isoformat(),
            "odometer_reading": 9000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 50.0,
            "total_amount_usd": 75.0
        }

        test_user.post("/api/v1/fillups", json=fillup_recent)
        test_user.post("/api/v1/fillups", json=fillup_old)

        response = test_user.get("/api/v1/statistics/dashboard?period=last_30_days")
        assert response.status_code == 200

        data = response.json()
        summary = data['summary']

        # Should only include recent fill-up
        assert summary['fillup_count'] == 1

    def test_period_last_90_days(self, test_user, test_vehicle):
        """Test statistics with last_90_days period"""
        vehicle_id = test_vehicle['id']
        today = datetime.now()

        fillup_60_days = {
            "vehicle_id": vehicle_id,
            "date": (today - timedelta(days=60)).date().isoformat(),
            "odometer_reading": 10000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 50.0,
            "total_amount_usd": 75.0
        }

        fillup_100_days = {
            "vehicle_id": vehicle_id,
            "date": (today - timedelta(days=100)).date().isoformat(),
            "odometer_reading": 9000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 50.0,
            "total_amount_usd": 75.0
        }

        test_user.post("/api/v1/fillups", json=fillup_60_days)
        test_user.post("/api/v1/fillups", json=fillup_100_days)

        response = test_user.get("/api/v1/statistics/dashboard?period=last_90_days")
        assert response.status_code == 200

        data = response.json()
        summary = data['summary']

        # Should include only 60-day fillup, not 100-day
        assert summary['fillup_count'] == 1

    def test_period_year_to_date(self, test_user, test_vehicle):
        """Test statistics with year_to_date period"""
        vehicle_id = test_vehicle['id']
        today = datetime.now()
        year_start = datetime(today.year, 1, 1)

        fillup_this_year = {
            "vehicle_id": vehicle_id,
            "date": (year_start + timedelta(days=30)).date().isoformat(),
            "odometer_reading": 10000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 50.0,
            "total_amount_usd": 75.0
        }

        fillup_last_year = {
            "vehicle_id": vehicle_id,
            "date": (year_start - timedelta(days=10)).date().isoformat(),
            "odometer_reading": 9000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 50.0,
            "total_amount_usd": 75.0
        }

        test_user.post("/api/v1/fillups", json=fillup_this_year)
        test_user.post("/api/v1/fillups", json=fillup_last_year)

        response = test_user.get("/api/v1/statistics/dashboard?period=year_to_date")
        assert response.status_code == 200

        data = response.json()
        summary = data['summary']

        # Should only include this year's fill-up
        assert summary['fillup_count'] == 1

    def test_period_custom_date_range(self, test_user, test_vehicle):
        """Test statistics with custom date range"""
        vehicle_id = test_vehicle['id']

        fillup_1 = {
            "vehicle_id": vehicle_id,
            "date": "2025-09-15T10:00:00",
            "odometer_reading": 10000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 50.0,
            "total_amount_usd": 75.0
        }

        fillup_2 = {
            "vehicle_id": vehicle_id,
            "date": "2025-10-05T10:00:00",
            "odometer_reading": 10600,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 48.0,
            "total_amount_usd": 72.0
        }

        fillup_3 = {
            "vehicle_id": vehicle_id,
            "date": "2025-08-01T10:00:00",  # Outside range
            "odometer_reading": 9000,
            "station_name": "Shell",
            "fuel_brand": "Shell",
            "fuel_grade": "Regular",
            "quantity_liters": 50.0,
            "total_amount_usd": 75.0
        }

        test_user.post("/api/v1/fillups", json=fillup_1)
        test_user.post("/api/v1/fillups", json=fillup_2)
        test_user.post("/api/v1/fillups", json=fillup_3)

        # Request custom range: Sept 1 - Oct 10, 2025
        response = test_user.get(
            "/api/v1/statistics/dashboard?period=custom&start_date=2025-09-01&end_date=2025-10-10"
        )
        assert response.status_code == 200

        data = response.json()
        summary = data['summary']

        # Should include only fillup_1 and fillup_2
        assert summary['fillup_count'] == 2


class TestCostChartEndpoint:
    """T109: Integration test for cost chart time series endpoint"""

    def test_cost_chart_returns_time_series_data(self, test_user, test_vehicle):
        """Test cost chart endpoint returns time series data"""
        vehicle_id = test_vehicle['id']
        today = datetime.now()

        # Create fill-ups over time
        fillups = [
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=25)).date().isoformat(),
                "odometer_reading": 10000,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 75.0
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=15)).date().isoformat(),
                "odometer_reading": 10600,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 48.0,
                "total_amount_usd": 76.8  # Higher price per liter
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=5)).date().isoformat(),
                "odometer_reading": 11200,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 80.0  # Even higher
            }
        ]

        for fillup_data in fillups:
            test_user.post("/api/v1/fillups", json=fillup_data)

        response = test_user.get("/api/v1/statistics/charts/cost?period=last_30_days")
        assert response.status_code == 200

        data = response.json()

        # Verify structure
        assert "data_points" in data
        assert len(data['data_points']) == 3

        # Each data point should have date and value
        for point in data['data_points']:
            assert "date" in point
            assert "cost_per_liter" in point

        # Verify values (unit price for each fill-up)
        # First: 75.0 / 50.0 = 1.5
        # Second: 76.8 / 48.0 = 1.6
        # Third: 80.0 / 50.0 = 1.6
        assert abs(data['data_points'][0]['cost_per_liter'] - 1.5) < 0.01
        assert abs(data['data_points'][1]['cost_per_liter'] - 1.6) < 0.01
        assert abs(data['data_points'][2]['cost_per_liter'] - 1.6) < 0.01


class TestConsumptionChartEndpoint:
    """T110: Integration test for consumption chart time series endpoint"""

    def test_consumption_chart_returns_time_series_data(self, test_user, test_vehicle):
        """Test consumption chart endpoint returns time series data"""
        vehicle_id = test_vehicle['id']
        today = datetime.now()

        # Create fill-ups over time
        fillups = [
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=25)).date().isoformat(),
                "odometer_reading": 10000,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 75.0
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=15)).date().isoformat(),
                "odometer_reading": 10600,  # 600 km driven
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 48.0,  # 8.0 L/100km
                "total_amount_usd": 72.0
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=5)).date().isoformat(),
                "odometer_reading": 11150,  # 550 km driven
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 45.0,  # 8.18 L/100km
                "total_amount_usd": 70.0
            }
        ]

        for fillup_data in fillups:
            test_user.post("/api/v1/fillups", json=fillup_data)

        response = test_user.get("/api/v1/statistics/charts/consumption?period=last_30_days")
        assert response.status_code == 200

        data = response.json()

        # Verify structure
        assert "data_points" in data
        # First fillup has no consumption metric, so only 2 data points
        assert len(data['data_points']) == 2

        # Each data point should have date and consumption metric
        for point in data['data_points']:
            assert "date" in point
            assert "consumption_metric" in point

        # Verify values
        # Second fillup: 48.0 / 600 * 100 = 8.0 L/100km
        assert abs(data['data_points'][0]['consumption_metric'] - 8.0) < 0.1

        # Third fillup: 45.0 / 550 * 100 = 8.18 L/100km
        assert abs(data['data_points'][1]['consumption_metric'] - 8.18) < 0.1

    def test_consumption_chart_filters_out_none_values(self, test_user, test_vehicle):
        """Test that consumption chart excludes first fill-up and zero-distance entries"""
        vehicle_id = test_vehicle['id']
        today = datetime.now()

        # Create fillups including ones without consumption metrics
        fillups = [
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=20)).date().isoformat(),
                "odometer_reading": 10000,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 75.0
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=15)).date().isoformat(),
                "odometer_reading": 10600,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 48.0,
                "total_amount_usd": 72.0
            }
        ]

        for fillup_data in fillups:
            test_user.post("/api/v1/fillups", json=fillup_data)

        response = test_user.get("/api/v1/statistics/charts/consumption?period=last_30_days")
        assert response.status_code == 200

        data = response.json()

        # Should only include second fillup (first has no metrics)
        assert len(data['data_points']) == 1


# ============================================================================
# Phase 7 (User Story 5) - Brand Comparison Tests
# ============================================================================


class TestBrandComparisonEndpoint:
    """T128: Integration test for brand comparison endpoint with multiple brands"""

    def test_brand_comparison_with_multiple_brands(self, test_user, test_vehicle):
        """Test brand comparison endpoint with multiple brands and grades"""
        vehicle_id = test_vehicle['id']
        today = datetime.now()

        # Create fill-ups with different brands and grades
        fillups = [
            # Shell Regular - 3 fillups
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=25)).date().isoformat(),
                "odometer_reading": 10000,
                "station_name": "Shell Downtown",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 75.0
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=20)).date().isoformat(),
                "odometer_reading": 10600,  # 600 km
                "station_name": "Shell Highway",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 48.0,  # 8.0 L/100km
                "total_amount_usd": 72.0  # 1.50 per liter
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=15)).date().isoformat(),
                "odometer_reading": 11200,  # 600 km
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,  # 8.33 L/100km
                "total_amount_usd": 76.0  # 1.52 per liter
            },
            # Shell Premium - 2 fillups
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=10)).date().isoformat(),
                "odometer_reading": 11800,  # 600 km
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Premium",
                "quantity_liters": 47.0,  # 7.83 L/100km
                "total_amount_usd": 79.9  # 1.70 per liter
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=5)).date().isoformat(),
                "odometer_reading": 12400,  # 600 km
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Premium",
                "quantity_liters": 46.0,  # 7.67 L/100km
                "total_amount_usd": 78.2  # 1.70 per liter
            },
            # BP Regular - 2 fillups
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=3)).date().isoformat(),
                "odometer_reading": 12950,  # 550 km
                "station_name": "BP Station",
                "fuel_brand": "BP",
                "fuel_grade": "Regular",
                "quantity_liters": 48.0,  # 8.73 L/100km
                "total_amount_usd": 72.0  # 1.50 per liter
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=1)).date().isoformat(),
                "odometer_reading": 13500,  # 550 km
                "station_name": "BP Highway",
                "fuel_brand": "BP",
                "fuel_grade": "Regular",
                "quantity_liters": 49.0,  # 8.91 L/100km
                "total_amount_usd": 73.5  # 1.50 per liter
            }
        ]

        # Create all fill-ups
        for fillup_data in fillups:
            response = test_user.post("/api/v1/fillups", json=fillup_data)
            assert response.status_code == 201

        # Request brand comparison
        response = test_user.get("/api/v1/statistics/brands?period=last_30_days")
        assert response.status_code == 200

        data = response.json()

        # Verify structure
        assert "brands" in data
        assert len(data['brands']) == 3  # Shell Regular, Shell Premium, BP Regular

        # Find each brand/grade combination
        shell_regular = next((item for item in data['brands'] if item['fuel_brand'] == 'Shell' and item['fuel_grade'] == 'Regular'), None)
        shell_premium = next((item for item in data['brands'] if item['fuel_brand'] == 'Shell' and item['fuel_grade'] == 'Premium'), None)
        bp_regular = next((item for item in data['brands'] if item['fuel_brand'] == 'BP' and item['fuel_grade'] == 'Regular'), None)

        # Verify Shell Regular
        assert shell_regular is not None
        assert shell_regular['fillup_count'] == 3
        # Average cost per liter: (1.50 + 1.52) / 2 = 1.51 (first has no metrics)
        assert abs(shell_regular['avg_cost_per_liter'] - 1.51) < 0.05
        # Average consumption: (8.0 + 8.33) / 2 = 8.165 L/100km
        assert abs(shell_regular['avg_consumption_metric'] - 8.165) < 0.1

        # Verify Shell Premium
        assert shell_premium is not None
        assert shell_premium['fillup_count'] == 2
        # Average cost per liter: 1.70
        assert abs(shell_premium['avg_cost_per_liter'] - 1.70) < 0.05
        # Average consumption: (7.83 + 7.67) / 2 = 7.75 L/100km
        assert abs(shell_premium['avg_consumption_metric'] - 7.75) < 0.1

        # Verify BP Regular
        assert bp_regular is not None
        assert bp_regular['fillup_count'] == 2
        # Average cost per liter: 1.50
        assert abs(bp_regular['avg_cost_per_liter'] - 1.50) < 0.05
        # Average consumption: (8.73 + 8.91) / 2 = 8.82 L/100km
        assert abs(bp_regular['avg_consumption_metric'] - 8.82) < 0.1

    def test_brand_comparison_with_single_brand(self, test_user, test_vehicle):
        """Test brand comparison with only one brand"""
        vehicle_id = test_vehicle['id']
        today = datetime.now()

        fillups = [
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=10)).date().isoformat(),
                "odometer_reading": 10000,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 75.0
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=5)).date().isoformat(),
                "odometer_reading": 10600,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 48.0,
                "total_amount_usd": 72.0
            }
        ]

        for fillup_data in fillups:
            test_user.post("/api/v1/fillups", json=fillup_data)

        response = test_user.get("/api/v1/statistics/brands?period=last_30_days")
        assert response.status_code == 200

        data = response.json()

        # Should have only 1 brand/grade combination
        assert len(data['brands']) == 1
        assert data['brands'][0]['fuel_brand'] == 'Shell'
        assert data['brands'][0]['fuel_grade'] == 'Regular'
        assert data['brands'][0]['fillup_count'] == 2

    def test_brand_comparison_with_no_fillups(self, test_user, test_vehicle):
        """Test brand comparison with no fill-ups"""
        response = test_user.get("/api/v1/statistics/brands?period=last_30_days")
        assert response.status_code == 200

        data = response.json()

        # Should return empty brands list
        assert "brands" in data
        assert len(data['brands']) == 0

    def test_brand_comparison_sorts_by_fillup_count_descending(self, test_user, test_vehicle):
        """Test that brands are sorted by fill-up count (most used first)"""
        vehicle_id = test_vehicle['id']
        today = datetime.now()

        fillups = [
            # Shell - 1 fillup
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=20)).date().isoformat(),
                "odometer_reading": 10000,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 75.0
            },
            # BP - 3 fillups
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=15)).date().isoformat(),
                "odometer_reading": 10600,
                "station_name": "BP",
                "fuel_brand": "BP",
                "fuel_grade": "Regular",
                "quantity_liters": 48.0,
                "total_amount_usd": 72.0
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=10)).date().isoformat(),
                "odometer_reading": 11200,
                "station_name": "BP",
                "fuel_brand": "BP",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 75.0
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=5)).date().isoformat(),
                "odometer_reading": 11800,
                "station_name": "BP",
                "fuel_brand": "BP",
                "fuel_grade": "Regular",
                "quantity_liters": 47.0,
                "total_amount_usd": 70.5
            },
            # Chevron - 2 fillups
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=3)).date().isoformat(),
                "odometer_reading": 12400,
                "station_name": "Chevron",
                "fuel_brand": "Chevron",
                "fuel_grade": "Regular",
                "quantity_liters": 46.0,
                "total_amount_usd": 69.0
            },
            {
                "vehicle_id": vehicle_id,
                "date": (today - timedelta(days=1)).date().isoformat(),
                "odometer_reading": 12950,
                "station_name": "Chevron",
                "fuel_brand": "Chevron",
                "fuel_grade": "Regular",
                "quantity_liters": 48.0,
                "total_amount_usd": 72.0
            }
        ]

        for fillup_data in fillups:
            test_user.post("/api/v1/fillups", json=fillup_data)

        response = test_user.get("/api/v1/statistics/brands?period=last_30_days")
        assert response.status_code == 200

        data = response.json()

        # Should be sorted by fillup_count descending: BP (3), Chevron (2), Shell (1)
        assert len(data['brands']) == 3
        assert data['brands'][0]['fuel_brand'] == 'BP'
        assert data['brands'][0]['fillup_count'] == 3
        assert data['brands'][1]['fuel_brand'] == 'Chevron'
        assert data['brands'][1]['fillup_count'] == 2
        assert data['brands'][2]['fuel_brand'] == 'Shell'
        assert data['brands'][2]['fillup_count'] == 1


class TestBrandComparisonVehicleFiltering:
    """T129: Integration test for brand comparison filtering by vehicle"""

    def test_brand_comparison_filtered_by_vehicle(self, test_user, test_vehicle):
        """Test brand comparison filtered by specific vehicle"""
        vehicle1_id = test_vehicle['id']

        # Create second vehicle
        vehicle2_data = {
            "name": "Test Truck",
            "make": "Ford",
            "model": "F-150",
            "year": 2019,
            "fuel_type": "diesel"
        }
        response = test_user.post("/api/v1/vehicles", json=vehicle2_data)
        assert response.status_code == 201
        vehicle2 = response.json()
        vehicle2_id = vehicle2['id']

        today = datetime.now()

        # Create fill-ups for both vehicles with different brands
        fillups_vehicle1 = [
            {
                "vehicle_id": vehicle1_id,
                "date": (today - timedelta(days=15)).date().isoformat(),
                "odometer_reading": 10000,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 75.0
            },
            {
                "vehicle_id": vehicle1_id,
                "date": (today - timedelta(days=10)).date().isoformat(),
                "odometer_reading": 10600,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 48.0,
                "total_amount_usd": 72.0
            }
        ]

        fillups_vehicle2 = [
            {
                "vehicle_id": vehicle2_id,
                "date": (today - timedelta(days=12)).date().isoformat(),
                "odometer_reading": 50000,
                "station_name": "BP",
                "fuel_brand": "BP",
                "fuel_grade": "Diesel",
                "quantity_liters": 80.0,
                "total_amount_usd": 120.0
            },
            {
                "vehicle_id": vehicle2_id,
                "date": (today - timedelta(days=8)).date().isoformat(),
                "odometer_reading": 50600,
                "station_name": "BP",
                "fuel_brand": "BP",
                "fuel_grade": "Diesel",
                "quantity_liters": 78.0,
                "total_amount_usd": 117.0
            }
        ]

        for fillup_data in fillups_vehicle1 + fillups_vehicle2:
            test_user.post("/api/v1/fillups", json=fillup_data)

        # Request brand comparison for vehicle 1 only
        response = test_user.get(f"/api/v1/statistics/brands?period=last_30_days&vehicle_id={vehicle1_id}")
        assert response.status_code == 200

        data = response.json()

        # Should only include Shell (from vehicle 1)
        assert len(data['brands']) == 1
        assert data['brands'][0]['fuel_brand'] == 'Shell'
        assert data['brands'][0]['fuel_grade'] == 'Regular'
        assert data['brands'][0]['fillup_count'] == 2

    def test_brand_comparison_all_vehicles(self, test_user, test_vehicle):
        """Test brand comparison with all vehicles (no filter)"""
        vehicle1_id = test_vehicle['id']

        # Create second vehicle
        vehicle2_data = {
            "name": "Test Truck",
            "make": "Ford",
            "model": "F-150",
            "year": 2019,
            "fuel_type": "diesel"
        }
        response = test_user.post("/api/v1/vehicles", json=vehicle2_data)
        assert response.status_code == 201
        vehicle2 = response.json()
        vehicle2_id = vehicle2['id']

        today = datetime.now()

        # Create fill-ups for both vehicles
        fillups = [
            {
                "vehicle_id": vehicle1_id,
                "date": (today - timedelta(days=10)).date().isoformat(),
                "odometer_reading": 10000,
                "station_name": "Shell",
                "fuel_brand": "Shell",
                "fuel_grade": "Regular",
                "quantity_liters": 50.0,
                "total_amount_usd": 75.0
            },
            {
                "vehicle_id": vehicle2_id,
                "date": (today - timedelta(days=8)).date().isoformat(),
                "odometer_reading": 50000,
                "station_name": "BP",
                "fuel_brand": "BP",
                "fuel_grade": "Diesel",
                "quantity_liters": 80.0,
                "total_amount_usd": 120.0
            }
        ]

        for fillup_data in fillups:
            test_user.post("/api/v1/fillups", json=fillup_data)

        # Request brand comparison for all vehicles (no vehicle_id filter)
        response = test_user.get("/api/v1/statistics/brands?period=last_30_days")
        assert response.status_code == 200

        data = response.json()

        # Should include both brands
        assert len(data['brands']) == 2
        brand_names = [item['fuel_brand'] for item in data['brands']]
        assert 'Shell' in brand_names
        assert 'BP' in brand_names
