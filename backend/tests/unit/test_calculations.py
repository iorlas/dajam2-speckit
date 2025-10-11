"""
Unit tests for calculation utilities

Tests for Phase 5 (User Story 3):
- T081: Distance since last calculation
- T082: Unit price calculation
- T083: Consumption metric calculation (L/100km)
- T084: Cost per km calculation
- T085: Handling first fill-up (no previous entry)
- T086: Handling zero distance (division by zero)

Tests for Phase 6 (User Story 4):
- T100: Rolling average consumption calculation (30/90 day window)
- T101: Rolling average cost per liter calculation
- T102: Total spend aggregation
- T103: Total distance aggregation
- T104: Average distance per day calculation
- T105: Filtering by date range (last 30/90 days, year-to-date, custom)
"""

import pytest
from decimal import Decimal
from datetime import datetime, timedelta

# Import calculation functions - to be implemented in src/services/calculations.py
try:
    from src.services.calculations import (
        calculate_distance_since_last,
        calculate_unit_price,
        calculate_consumption_metric,
        calculate_cost_per_km,
        calculate_metrics_for_fillup,
        calculate_rolling_average_consumption,
        calculate_rolling_average_cost_per_liter,
        calculate_total_spend,
        calculate_total_distance,
        calculate_average_distance_per_day,
        filter_fillups_by_date_range,
    )
except ImportError:
    # Functions not implemented yet - tests will fail with ModuleNotFoundError
    # This is expected in TDD - write tests first, then implement
    pass


class TestDistanceSinceLastCalculation:
    """T081: Unit test for distance_since_last calculation (current - previous odometer)"""

    def test_distance_calculation_with_positive_difference(self):
        """Test normal case with positive distance"""
        current_odometer = 15000
        previous_odometer = 14500

        # Expected: 500 km
        distance = calculate_distance_since_last(current_odometer, previous_odometer)
        assert distance == 500
        assert isinstance(distance, (int, float, Decimal))

    def test_distance_calculation_with_large_difference(self):
        """Test with large distance traveled"""
        current_odometer = 250000
        previous_odometer = 150000

        # Expected: 100000 km
        distance = calculate_distance_since_last(current_odometer, previous_odometer)
        assert distance == 100000

    def test_distance_calculation_with_small_difference(self):
        """Test with very small distance"""
        current_odometer = 10001
        previous_odometer = 10000

        # Expected: 1 km
        distance = calculate_distance_since_last(current_odometer, previous_odometer)
        assert distance == 1

    def test_distance_calculation_rejects_negative_distance(self):
        """Test that negative distance (current < previous) is rejected"""
        current_odometer = 14500
        previous_odometer = 15000

        # Should raise ValueError or return None
        with pytest.raises((ValueError, AssertionError)):
            calculate_distance_since_last(current_odometer, previous_odometer)


class TestUnitPriceCalculation:
    """T082: Unit test for unit_price calculation (amount / liters)"""

    def test_unit_price_calculation_basic(self):
        """Test normal unit price calculation"""
        total_amount = 75.50
        quantity_liters = 50.0

        # Expected: 1.51 USD per liter
        unit_price = calculate_unit_price(total_amount, quantity_liters)
        assert abs(unit_price - 1.51) < 0.01
        assert isinstance(unit_price, (float, Decimal))

    def test_unit_price_calculation_high_precision(self):
        """Test unit price with high precision"""
        total_amount = 83.47
        quantity_liters = 45.32

        # Expected: 1.841516... USD per liter
        unit_price = calculate_unit_price(total_amount, quantity_liters)
        assert abs(unit_price - 1.8415) < 0.001

    def test_unit_price_calculation_rejects_zero_liters(self):
        """Test that division by zero is rejected"""
        total_amount = 75.50
        quantity_liters = 0.0

        # Should raise ValueError or return None
        with pytest.raises((ValueError, ZeroDivisionError)):
            calculate_unit_price(total_amount, quantity_liters)

    def test_unit_price_calculation_rejects_negative_liters(self):
        """Test that negative liters are rejected"""
        total_amount = 75.50
        quantity_liters = -50.0

        with pytest.raises((ValueError, AssertionError)):
            calculate_unit_price(total_amount, quantity_liters)

    def test_unit_price_calculation_rejects_negative_amount(self):
        """Test that negative amount is rejected"""
        total_amount = -75.50
        quantity_liters = 50.0

        with pytest.raises((ValueError, AssertionError)):
            calculate_unit_price(total_amount, quantity_liters)


class TestConsumptionMetricCalculation:
    """T083: Unit test for consumption_metric calculation (liters / distance * 100) for L/100km"""

    def test_consumption_metric_calculation_basic(self):
        """Test normal consumption calculation"""
        quantity_liters = 50.0
        distance_km = 600.0

        # Expected: 50 / 600 * 100 = 8.33 L/100km
        consumption = calculate_consumption_metric(quantity_liters, distance_km)
        assert abs(consumption - 8.33) < 0.01
        assert isinstance(consumption, (float, Decimal))

    def test_consumption_metric_calculation_efficient_car(self):
        """Test with efficient car (low consumption)"""
        quantity_liters = 30.0
        distance_km = 600.0

        # Expected: 30 / 600 * 100 = 5.0 L/100km
        consumption = calculate_consumption_metric(quantity_liters, distance_km)
        assert abs(consumption - 5.0) < 0.01

    def test_consumption_metric_calculation_inefficient_car(self):
        """Test with inefficient car (high consumption)"""
        quantity_liters = 80.0
        distance_km = 500.0

        # Expected: 80 / 500 * 100 = 16.0 L/100km
        consumption = calculate_consumption_metric(quantity_liters, distance_km)
        assert abs(consumption - 16.0) < 0.01

    def test_consumption_metric_calculation_rejects_zero_distance(self):
        """Test that division by zero distance is rejected"""
        quantity_liters = 50.0
        distance_km = 0.0

        # Should raise ValueError or return None
        with pytest.raises((ValueError, ZeroDivisionError)):
            calculate_consumption_metric(quantity_liters, distance_km)

    def test_consumption_metric_calculation_rejects_negative_distance(self):
        """Test that negative distance is rejected"""
        quantity_liters = 50.0
        distance_km = -600.0

        with pytest.raises((ValueError, AssertionError)):
            calculate_consumption_metric(quantity_liters, distance_km)

    def test_consumption_metric_calculation_rejects_negative_liters(self):
        """Test that negative liters are rejected"""
        quantity_liters = -50.0
        distance_km = 600.0

        with pytest.raises((ValueError, AssertionError)):
            calculate_consumption_metric(quantity_liters, distance_km)


class TestCostPerKmCalculation:
    """T084: Unit test for cost_per_km calculation (amount / distance)"""

    def test_cost_per_km_calculation_basic(self):
        """Test normal cost per km calculation"""
        total_amount = 75.50
        distance_km = 600.0

        # Expected: 75.50 / 600 = 0.1258... USD per km
        cost_per_km = calculate_cost_per_km(total_amount, distance_km)
        assert abs(cost_per_km - 0.1258) < 0.001
        assert isinstance(cost_per_km, (float, Decimal))

    def test_cost_per_km_calculation_expensive(self):
        """Test with expensive fill-up"""
        total_amount = 120.00
        distance_km = 400.0

        # Expected: 120 / 400 = 0.30 USD per km
        cost_per_km = calculate_cost_per_km(total_amount, distance_km)
        assert abs(cost_per_km - 0.30) < 0.01

    def test_cost_per_km_calculation_cheap(self):
        """Test with cheap fill-up"""
        total_amount = 45.00
        distance_km = 600.0

        # Expected: 45 / 600 = 0.075 USD per km
        cost_per_km = calculate_cost_per_km(total_amount, distance_km)
        assert abs(cost_per_km - 0.075) < 0.001

    def test_cost_per_km_calculation_rejects_zero_distance(self):
        """Test that division by zero distance is rejected"""
        total_amount = 75.50
        distance_km = 0.0

        # Should raise ValueError or return None
        with pytest.raises((ValueError, ZeroDivisionError)):
            calculate_cost_per_km(total_amount, distance_km)

    def test_cost_per_km_calculation_rejects_negative_distance(self):
        """Test that negative distance is rejected"""
        total_amount = 75.50
        distance_km = -600.0

        with pytest.raises((ValueError, AssertionError)):
            calculate_cost_per_km(total_amount, distance_km)

    def test_cost_per_km_calculation_rejects_negative_amount(self):
        """Test that negative amount is rejected"""
        total_amount = -75.50
        distance_km = 600.0

        with pytest.raises((ValueError, AssertionError)):
            calculate_cost_per_km(total_amount, distance_km)


class TestFirstFillUpHandling:
    """T085: Unit test for handling first fill-up (no previous entry, metrics = null)"""

    def test_first_fillup_returns_none_for_distance(self):
        """Test that first fill-up has no distance calculation"""
        # First fill-up: no previous odometer
        fillup_data = {
            'odometer_reading': 15000,
            'quantity_liters': 50.0,
            'total_amount_usd': 75.50,
        }
        previous_fillup = None

        metrics = calculate_metrics_for_fillup(fillup_data, previous_fillup)

        assert metrics['distance_since_last'] is None
        assert metrics['consumption_metric'] is None
        assert metrics['cost_per_km'] is None
        # Unit price should still be calculated
        assert metrics['unit_price'] is not None
        assert abs(metrics['unit_price'] - 1.51) < 0.01

    def test_first_fillup_only_calculates_unit_price(self):
        """Test that only unit price is available for first fill-up"""
        fillup_data = {
            'odometer_reading': 10000,
            'quantity_liters': 45.0,
            'total_amount_usd': 67.50,
        }
        previous_fillup = None

        metrics = calculate_metrics_for_fillup(fillup_data, previous_fillup)

        # Only unit price should be present
        assert metrics['unit_price'] is not None
        # Distance-dependent metrics should be None
        assert metrics['distance_since_last'] is None
        assert metrics['consumption_metric'] is None
        assert metrics['cost_per_km'] is None


class TestZeroDistanceHandling:
    """T086: Unit test for handling zero distance (division by zero, metrics = null)"""

    def test_zero_distance_returns_none_for_consumption(self):
        """Test that zero distance results in None for consumption metrics"""
        fillup_data = {
            'odometer_reading': 15000,
            'quantity_liters': 50.0,
            'total_amount_usd': 75.50,
        }
        previous_fillup = {
            'odometer_reading': 15000,  # Same odometer = zero distance
        }

        metrics = calculate_metrics_for_fillup(fillup_data, previous_fillup)

        assert metrics['distance_since_last'] == 0
        # Consumption and cost per km should be None (division by zero)
        assert metrics['consumption_metric'] is None
        assert metrics['cost_per_km'] is None
        # Unit price should still be calculated
        assert metrics['unit_price'] is not None

    def test_zero_distance_with_small_difference(self):
        """Test odometer readings that are identical"""
        fillup_data = {
            'odometer_reading': 50000,
            'quantity_liters': 30.0,
            'total_amount_usd': 45.00,
        }
        previous_fillup = {
            'odometer_reading': 50000,
        }

        metrics = calculate_metrics_for_fillup(fillup_data, previous_fillup)

        # Distance is zero
        assert metrics['distance_since_last'] == 0
        # Cannot calculate consumption or cost per km with zero distance
        assert metrics['consumption_metric'] is None
        assert metrics['cost_per_km'] is None


# ============================================================================
# Phase 6 (User Story 4) - Dashboard Statistics Tests
# ============================================================================


class TestRollingAverageConsumption:
    """T100: Unit test for rolling average consumption calculation (30/90 day window)"""

    def test_rolling_average_consumption_30_days(self):
        """Test rolling average consumption over 30 days"""
        # Create fill-ups spanning 30 days
        today = datetime.now()
        fillups = [
            {
                'date': today - timedelta(days=5),
                'consumption_metric': 8.0,  # L/100km
            },
            {
                'date': today - timedelta(days=10),
                'consumption_metric': 8.5,
            },
            {
                'date': today - timedelta(days=20),
                'consumption_metric': 7.5,
            },
            {
                'date': today - timedelta(days=25),
                'consumption_metric': 9.0,
            },
        ]

        # Expected average: (8.0 + 8.5 + 7.5 + 9.0) / 4 = 8.25
        avg = calculate_rolling_average_consumption(fillups, days=30)
        assert abs(avg - 8.25) < 0.01
        assert isinstance(avg, (float, Decimal))

    def test_rolling_average_consumption_90_days(self):
        """Test rolling average consumption over 90 days"""
        today = datetime.now()
        fillups = [
            {
                'date': today - timedelta(days=10),
                'consumption_metric': 8.0,
            },
            {
                'date': today - timedelta(days=40),
                'consumption_metric': 7.0,
            },
            {
                'date': today - timedelta(days=70),
                'consumption_metric': 9.0,
            },
            {
                'date': today - timedelta(days=85),
                'consumption_metric': 8.5,
            },
        ]

        # Expected average: (8.0 + 7.0 + 9.0 + 8.5) / 4 = 8.125
        avg = calculate_rolling_average_consumption(fillups, days=90)
        assert abs(avg - 8.125) < 0.01

    def test_rolling_average_consumption_excludes_old_entries(self):
        """Test that entries outside the window are excluded"""
        today = datetime.now()
        fillups = [
            {
                'date': today - timedelta(days=5),
                'consumption_metric': 8.0,
            },
            {
                'date': today - timedelta(days=15),
                'consumption_metric': 8.0,
            },
            {
                'date': today - timedelta(days=35),  # Outside 30-day window
                'consumption_metric': 20.0,  # High outlier
            },
        ]

        # Expected average: (8.0 + 8.0) / 2 = 8.0 (excludes 20.0)
        avg = calculate_rolling_average_consumption(fillups, days=30)
        assert abs(avg - 8.0) < 0.01

    def test_rolling_average_consumption_skips_none_values(self):
        """Test that None/null consumption values are skipped"""
        today = datetime.now()
        fillups = [
            {
                'date': today - timedelta(days=5),
                'consumption_metric': 8.0,
            },
            {
                'date': today - timedelta(days=10),
                'consumption_metric': None,  # First fill-up or zero distance
            },
            {
                'date': today - timedelta(days=15),
                'consumption_metric': 9.0,
            },
        ]

        # Expected average: (8.0 + 9.0) / 2 = 8.5 (skips None)
        avg = calculate_rolling_average_consumption(fillups, days=30)
        assert abs(avg - 8.5) < 0.01

    def test_rolling_average_consumption_with_empty_list(self):
        """Test with no fill-ups in period"""
        fillups = []

        avg = calculate_rolling_average_consumption(fillups, days=30)
        assert avg is None

    def test_rolling_average_consumption_with_all_none_values(self):
        """Test when all entries have None consumption"""
        today = datetime.now()
        fillups = [
            {
                'date': today - timedelta(days=5),
                'consumption_metric': None,
            },
            {
                'date': today - timedelta(days=10),
                'consumption_metric': None,
            },
        ]

        avg = calculate_rolling_average_consumption(fillups, days=30)
        assert avg is None


class TestRollingAverageCostPerLiter:
    """T101: Unit test for rolling average cost per liter calculation"""

    def test_rolling_average_cost_per_liter_30_days(self):
        """Test rolling average cost per liter over 30 days"""
        today = datetime.now()
        fillups = [
            {
                'date': today - timedelta(days=5),
                'unit_price': 1.50,  # USD per liter
            },
            {
                'date': today - timedelta(days=10),
                'unit_price': 1.55,
            },
            {
                'date': today - timedelta(days=20),
                'unit_price': 1.45,
            },
            {
                'date': today - timedelta(days=25),
                'unit_price': 1.60,
            },
        ]

        # Expected average: (1.50 + 1.55 + 1.45 + 1.60) / 4 = 1.525
        avg = calculate_rolling_average_cost_per_liter(fillups, days=30)
        assert abs(avg - 1.525) < 0.01
        assert isinstance(avg, (float, Decimal))

    def test_rolling_average_cost_per_liter_excludes_old_entries(self):
        """Test that entries outside the window are excluded"""
        today = datetime.now()
        fillups = [
            {
                'date': today - timedelta(days=5),
                'unit_price': 1.50,
            },
            {
                'date': today - timedelta(days=15),
                'unit_price': 1.50,
            },
            {
                'date': today - timedelta(days=35),  # Outside 30-day window
                'unit_price': 5.00,  # High outlier
            },
        ]

        # Expected average: (1.50 + 1.50) / 2 = 1.50 (excludes 5.00)
        avg = calculate_rolling_average_cost_per_liter(fillups, days=30)
        assert abs(avg - 1.50) < 0.01

    def test_rolling_average_cost_per_liter_with_empty_list(self):
        """Test with no fill-ups in period"""
        fillups = []

        avg = calculate_rolling_average_cost_per_liter(fillups, days=30)
        assert avg is None


class TestTotalSpendAggregation:
    """T102: Unit test for total spend aggregation"""

    def test_total_spend_with_multiple_fillups(self):
        """Test total spend calculation"""
        fillups = [
            {'total_amount_usd': 75.50},
            {'total_amount_usd': 68.20},
            {'total_amount_usd': 82.00},
            {'total_amount_usd': 71.30},
        ]

        # Expected total: 75.50 + 68.20 + 82.00 + 71.30 = 297.00
        total = calculate_total_spend(fillups)
        assert abs(total - 297.00) < 0.01
        assert isinstance(total, (float, Decimal))

    def test_total_spend_with_single_fillup(self):
        """Test total spend with one fill-up"""
        fillups = [
            {'total_amount_usd': 75.50},
        ]

        total = calculate_total_spend(fillups)
        assert abs(total - 75.50) < 0.01

    def test_total_spend_with_empty_list(self):
        """Test total spend with no fill-ups"""
        fillups = []

        total = calculate_total_spend(fillups)
        assert total == 0.0

    def test_total_spend_with_zero_amounts(self):
        """Test total spend includes zero amounts"""
        fillups = [
            {'total_amount_usd': 75.50},
            {'total_amount_usd': 0.0},
            {'total_amount_usd': 68.20},
        ]

        # Expected total: 75.50 + 0.0 + 68.20 = 143.70
        total = calculate_total_spend(fillups)
        assert abs(total - 143.70) < 0.01


class TestTotalDistanceAggregation:
    """T103: Unit test for total distance aggregation"""

    def test_total_distance_with_multiple_fillups(self):
        """Test total distance calculation"""
        fillups = [
            {'distance_since_last': 500},
            {'distance_since_last': 450},
            {'distance_since_last': 600},
            {'distance_since_last': 380},
        ]

        # Expected total: 500 + 450 + 600 + 380 = 1930 km
        total = calculate_total_distance(fillups)
        assert total == 1930
        assert isinstance(total, (int, float, Decimal))

    def test_total_distance_skips_none_values(self):
        """Test that None distance values are skipped (first fill-up)"""
        fillups = [
            {'distance_since_last': None},  # First fill-up
            {'distance_since_last': 500},
            {'distance_since_last': 450},
        ]

        # Expected total: 500 + 450 = 950 km (skips None)
        total = calculate_total_distance(fillups)
        assert total == 950

    def test_total_distance_with_empty_list(self):
        """Test total distance with no fill-ups"""
        fillups = []

        total = calculate_total_distance(fillups)
        assert total == 0

    def test_total_distance_with_all_none_values(self):
        """Test when all entries have None distance"""
        fillups = [
            {'distance_since_last': None},
            {'distance_since_last': None},
        ]

        total = calculate_total_distance(fillups)
        assert total == 0

    def test_total_distance_includes_zero_distances(self):
        """Test that zero distances are included"""
        fillups = [
            {'distance_since_last': 500},
            {'distance_since_last': 0},  # Same odometer reading
            {'distance_since_last': 450},
        ]

        # Expected total: 500 + 0 + 450 = 950 km
        total = calculate_total_distance(fillups)
        assert total == 950


class TestAverageDistancePerDay:
    """T104: Unit test for average distance per day calculation"""

    def test_average_distance_per_day_with_30_days(self):
        """Test average distance per day over 30 days"""
        fillups = [
            {'distance_since_last': 500},
            {'distance_since_last': 450},
            {'distance_since_last': 600},
        ]
        days = 30

        # Expected: (500 + 450 + 600) / 30 = 1550 / 30 = 51.67 km/day
        avg = calculate_average_distance_per_day(fillups, days)
        assert abs(avg - 51.67) < 0.01
        assert isinstance(avg, (float, Decimal))

    def test_average_distance_per_day_with_90_days(self):
        """Test average distance per day over 90 days"""
        fillups = [
            {'distance_since_last': 500},
            {'distance_since_last': 450},
        ]
        days = 90

        # Expected: (500 + 450) / 90 = 950 / 90 = 10.56 km/day
        avg = calculate_average_distance_per_day(fillups, days)
        assert abs(avg - 10.56) < 0.01

    def test_average_distance_per_day_skips_none_values(self):
        """Test that None distance values are skipped"""
        fillups = [
            {'distance_since_last': None},
            {'distance_since_last': 500},
            {'distance_since_last': 450},
        ]
        days = 30

        # Expected: (500 + 450) / 30 = 950 / 30 = 31.67 km/day
        avg = calculate_average_distance_per_day(fillups, days)
        assert abs(avg - 31.67) < 0.01

    def test_average_distance_per_day_with_empty_list(self):
        """Test with no fill-ups"""
        fillups = []
        days = 30

        avg = calculate_average_distance_per_day(fillups, days)
        assert avg == 0.0

    def test_average_distance_per_day_with_zero_days(self):
        """Test that zero days returns None or raises error"""
        fillups = [
            {'distance_since_last': 500},
        ]
        days = 0

        with pytest.raises((ValueError, ZeroDivisionError)):
            calculate_average_distance_per_day(fillups, days)


class TestFilterByDateRange:
    """T105: Unit test for filtering by date range (last 30/90 days, year-to-date, custom)"""

    def test_filter_last_30_days(self):
        """Test filtering fill-ups from last 30 days"""
        today = datetime.now()
        fillups = [
            {'id': 1, 'date': today - timedelta(days=5)},
            {'id': 2, 'date': today - timedelta(days=20)},
            {'id': 3, 'date': today - timedelta(days=35)},  # Outside 30 days
            {'id': 4, 'date': today - timedelta(days=50)},  # Outside 30 days
        ]

        filtered = filter_fillups_by_date_range(fillups, period='last_30_days')
        assert len(filtered) == 2
        assert filtered[0]['id'] == 1
        assert filtered[1]['id'] == 2

    def test_filter_last_90_days(self):
        """Test filtering fill-ups from last 90 days"""
        today = datetime.now()
        fillups = [
            {'id': 1, 'date': today - timedelta(days=10)},
            {'id': 2, 'date': today - timedelta(days=50)},
            {'id': 3, 'date': today - timedelta(days=85)},
            {'id': 4, 'date': today - timedelta(days=95)},  # Outside 90 days
        ]

        filtered = filter_fillups_by_date_range(fillups, period='last_90_days')
        assert len(filtered) == 3
        assert filtered[0]['id'] == 1
        assert filtered[1]['id'] == 2
        assert filtered[2]['id'] == 3

    def test_filter_year_to_date(self):
        """Test filtering fill-ups from year-to-date"""
        today = datetime.now()
        year_start = datetime(today.year, 1, 1)
        fillups = [
            {'id': 1, 'date': today},
            {'id': 2, 'date': year_start + timedelta(days=30)},
            {'id': 3, 'date': year_start - timedelta(days=1)},  # Last year
            {'id': 4, 'date': year_start - timedelta(days=365)},  # Last year
        ]

        filtered = filter_fillups_by_date_range(fillups, period='year_to_date')
        assert len(filtered) == 2
        assert filtered[0]['id'] == 1
        assert filtered[1]['id'] == 2

    def test_filter_custom_date_range(self):
        """Test filtering with custom start and end dates"""
        fillups = [
            {'id': 1, 'date': datetime(2025, 10, 1)},
            {'id': 2, 'date': datetime(2025, 9, 15)},
            {'id': 3, 'date': datetime(2025, 9, 1)},
            {'id': 4, 'date': datetime(2025, 8, 20)},  # Before start
        ]

        start_date = datetime(2025, 9, 1)
        end_date = datetime(2025, 10, 10)

        filtered = filter_fillups_by_date_range(
            fillups,
            period='custom',
            start_date=start_date,
            end_date=end_date
        )
        assert len(filtered) == 3
        assert filtered[0]['id'] == 1
        assert filtered[1]['id'] == 2
        assert filtered[2]['id'] == 3

    def test_filter_with_empty_list(self):
        """Test filtering with no fill-ups"""
        fillups = []

        filtered = filter_fillups_by_date_range(fillups, period='last_30_days')
        assert len(filtered) == 0

    def test_filter_all_entries_outside_range(self):
        """Test when all entries are outside the range"""
        today = datetime.now()
        fillups = [
            {'id': 1, 'date': today - timedelta(days=100)},
            {'id': 2, 'date': today - timedelta(days=120)},
        ]

        filtered = filter_fillups_by_date_range(fillups, period='last_30_days')
        assert len(filtered) == 0


# ============================================================================
# Phase 7 (User Story 5) - Brand/Grade Comparison Tests
# ============================================================================


class TestBrandGradeAggregation:
    """T124: Unit test for brand/grade aggregation (group by brand and grade)"""

    def test_aggregate_by_brand_and_grade(self):
        """Test grouping fill-ups by brand and grade"""
        fillups = [
            {'fuel_brand': 'Shell', 'fuel_grade': 'Regular', 'unit_price': 1.50, 'consumption_metric': 8.0, 'distance_since_last': 500},
            {'fuel_brand': 'Shell', 'fuel_grade': 'Regular', 'unit_price': 1.52, 'consumption_metric': 8.2, 'distance_since_last': 480},
            {'fuel_brand': 'Shell', 'fuel_grade': 'Premium', 'unit_price': 1.70, 'consumption_metric': 7.8, 'distance_since_last': 520},
            {'fuel_brand': 'BP', 'fuel_grade': 'Regular', 'unit_price': 1.48, 'consumption_metric': 8.5, 'distance_since_last': 450},
        ]

        try:
            from src.services.calculations import aggregate_by_brand_and_grade
        except ImportError:
            pytest.skip("Function not implemented yet")

        aggregated = aggregate_by_brand_and_grade(fillups)

        # Should have 3 unique brand/grade combinations
        assert len(aggregated) == 3

        # Check that each combination is present
        brand_grade_keys = [(item['fuel_brand'], item['fuel_grade']) for item in aggregated]
        assert ('Shell', 'Regular') in brand_grade_keys
        assert ('Shell', 'Premium') in brand_grade_keys
        assert ('BP', 'Regular') in brand_grade_keys

    def test_aggregate_single_brand_multiple_grades(self):
        """Test aggregation with single brand but multiple grades"""
        fillups = [
            {'fuel_brand': 'Shell', 'fuel_grade': 'Regular', 'unit_price': 1.50},
            {'fuel_brand': 'Shell', 'fuel_grade': 'Premium', 'unit_price': 1.70},
            {'fuel_brand': 'Shell', 'fuel_grade': 'Diesel', 'unit_price': 1.60},
        ]

        try:
            from src.services.calculations import aggregate_by_brand_and_grade
        except ImportError:
            pytest.skip("Function not implemented yet")

        aggregated = aggregate_by_brand_and_grade(fillups)

        # Should have 3 unique combinations (same brand, different grades)
        assert len(aggregated) == 3

    def test_aggregate_empty_list(self):
        """Test aggregation with no fill-ups"""
        fillups = []

        try:
            from src.services.calculations import aggregate_by_brand_and_grade
        except ImportError:
            pytest.skip("Function not implemented yet")

        aggregated = aggregate_by_brand_and_grade(fillups)
        assert len(aggregated) == 0

    def test_aggregate_normalizes_brand_names(self):
        """Test that brand names are normalized (case-insensitive, whitespace trimmed)"""
        fillups = [
            {'fuel_brand': 'Shell', 'fuel_grade': 'Regular', 'unit_price': 1.50},
            {'fuel_brand': 'shell', 'fuel_grade': 'Regular', 'unit_price': 1.52},  # Different case
            {'fuel_brand': ' Shell ', 'fuel_grade': 'Regular', 'unit_price': 1.51},  # Extra whitespace
        ]

        try:
            from src.services.calculations import aggregate_by_brand_and_grade
        except ImportError:
            pytest.skip("Function not implemented yet")

        aggregated = aggregate_by_brand_and_grade(fillups)

        # Should have 1 unique combination (all normalized to same brand/grade)
        assert len(aggregated) == 1


class TestAverageCostPerLiterByBrand:
    """T125: Unit test for average cost per liter by brand"""

    def test_average_cost_per_liter_by_brand(self):
        """Test calculating average cost per liter for a brand"""
        fillups = [
            {'fuel_brand': 'Shell', 'unit_price': 1.50},
            {'fuel_brand': 'Shell', 'unit_price': 1.52},
            {'fuel_brand': 'Shell', 'unit_price': 1.48},
        ]

        try:
            from src.services.calculations import calculate_average_cost_per_liter_by_brand
        except ImportError:
            pytest.skip("Function not implemented yet")

        # Expected: (1.50 + 1.52 + 1.48) / 3 = 1.50
        avg = calculate_average_cost_per_liter_by_brand(fillups)
        assert abs(avg - 1.50) < 0.01
        assert isinstance(avg, (float, Decimal))

    def test_average_cost_per_liter_single_fillup(self):
        """Test with single fill-up"""
        fillups = [
            {'fuel_brand': 'Shell', 'unit_price': 1.50},
        ]

        try:
            from src.services.calculations import calculate_average_cost_per_liter_by_brand
        except ImportError:
            pytest.skip("Function not implemented yet")

        avg = calculate_average_cost_per_liter_by_brand(fillups)
        assert abs(avg - 1.50) < 0.01

    def test_average_cost_per_liter_empty_list(self):
        """Test with no fill-ups"""
        fillups = []

        try:
            from src.services.calculations import calculate_average_cost_per_liter_by_brand
        except ImportError:
            pytest.skip("Function not implemented yet")

        avg = calculate_average_cost_per_liter_by_brand(fillups)
        assert avg is None

    def test_average_cost_per_liter_with_varying_prices(self):
        """Test with varying prices"""
        fillups = [
            {'fuel_brand': 'Shell', 'unit_price': 1.20},
            {'fuel_brand': 'Shell', 'unit_price': 1.80},
            {'fuel_brand': 'Shell', 'unit_price': 1.50},
        ]

        try:
            from src.services.calculations import calculate_average_cost_per_liter_by_brand
        except ImportError:
            pytest.skip("Function not implemented yet")

        # Expected: (1.20 + 1.80 + 1.50) / 3 = 1.50
        avg = calculate_average_cost_per_liter_by_brand(fillups)
        assert abs(avg - 1.50) < 0.01


class TestAverageConsumptionByBrand:
    """T126: Unit test for average consumption by brand (only fill-ups with distance > 0)"""

    def test_average_consumption_by_brand(self):
        """Test calculating average consumption for a brand"""
        fillups = [
            {'fuel_brand': 'Shell', 'consumption_metric': 8.0, 'distance_since_last': 500},
            {'fuel_brand': 'Shell', 'consumption_metric': 8.5, 'distance_since_last': 480},
            {'fuel_brand': 'Shell', 'consumption_metric': 7.5, 'distance_since_last': 520},
        ]

        try:
            from src.services.calculations import calculate_average_consumption_by_brand
        except ImportError:
            pytest.skip("Function not implemented yet")

        # Expected: (8.0 + 8.5 + 7.5) / 3 = 8.0 L/100km
        avg = calculate_average_consumption_by_brand(fillups)
        assert abs(avg - 8.0) < 0.01
        assert isinstance(avg, (float, Decimal))

    def test_average_consumption_skips_zero_distance(self):
        """Test that fill-ups with zero distance are excluded"""
        fillups = [
            {'fuel_brand': 'Shell', 'consumption_metric': 8.0, 'distance_since_last': 500},
            {'fuel_brand': 'Shell', 'consumption_metric': None, 'distance_since_last': 0},  # Zero distance
            {'fuel_brand': 'Shell', 'consumption_metric': 9.0, 'distance_since_last': 480},
        ]

        try:
            from src.services.calculations import calculate_average_consumption_by_brand
        except ImportError:
            pytest.skip("Function not implemented yet")

        # Expected: (8.0 + 9.0) / 2 = 8.5 L/100km (skips zero distance entry)
        avg = calculate_average_consumption_by_brand(fillups)
        assert abs(avg - 8.5) < 0.01

    def test_average_consumption_skips_none_values(self):
        """Test that None consumption values are excluded (first fill-ups)"""
        fillups = [
            {'fuel_brand': 'Shell', 'consumption_metric': 8.0, 'distance_since_last': 500},
            {'fuel_brand': 'Shell', 'consumption_metric': None, 'distance_since_last': None},  # First fill-up
            {'fuel_brand': 'Shell', 'consumption_metric': 9.0, 'distance_since_last': 480},
        ]

        try:
            from src.services.calculations import calculate_average_consumption_by_brand
        except ImportError:
            pytest.skip("Function not implemented yet")

        # Expected: (8.0 + 9.0) / 2 = 8.5 L/100km (skips None)
        avg = calculate_average_consumption_by_brand(fillups)
        assert abs(avg - 8.5) < 0.01

    def test_average_consumption_empty_list(self):
        """Test with no fill-ups"""
        fillups = []

        try:
            from src.services.calculations import calculate_average_consumption_by_brand
        except ImportError:
            pytest.skip("Function not implemented yet")

        avg = calculate_average_consumption_by_brand(fillups)
        assert avg is None

    def test_average_consumption_all_zero_distance(self):
        """Test when all fill-ups have zero distance"""
        fillups = [
            {'fuel_brand': 'Shell', 'consumption_metric': None, 'distance_since_last': 0},
            {'fuel_brand': 'Shell', 'consumption_metric': None, 'distance_since_last': 0},
        ]

        try:
            from src.services.calculations import calculate_average_consumption_by_brand
        except ImportError:
            pytest.skip("Function not implemented yet")

        avg = calculate_average_consumption_by_brand(fillups)
        assert avg is None


class TestFillUpCountByBrandGrade:
    """T127: Unit test for fill-up count by brand/grade"""

    def test_count_fillups_by_brand_grade(self):
        """Test counting fill-ups for each brand/grade combination"""
        fillups = [
            {'fuel_brand': 'Shell', 'fuel_grade': 'Regular'},
            {'fuel_brand': 'Shell', 'fuel_grade': 'Regular'},
            {'fuel_brand': 'Shell', 'fuel_grade': 'Regular'},
            {'fuel_brand': 'Shell', 'fuel_grade': 'Premium'},
            {'fuel_brand': 'BP', 'fuel_grade': 'Regular'},
            {'fuel_brand': 'BP', 'fuel_grade': 'Regular'},
        ]

        try:
            from src.services.calculations import count_fillups_by_brand_grade
        except ImportError:
            pytest.skip("Function not implemented yet")

        counts = count_fillups_by_brand_grade(fillups)

        # Should have 3 brand/grade combinations
        assert len(counts) == 3

        # Check counts for each combination
        shell_regular = next((item for item in counts if item['fuel_brand'] == 'Shell' and item['fuel_grade'] == 'Regular'), None)
        assert shell_regular is not None
        assert shell_regular['count'] == 3

        shell_premium = next((item for item in counts if item['fuel_brand'] == 'Shell' and item['fuel_grade'] == 'Premium'), None)
        assert shell_premium is not None
        assert shell_premium['count'] == 1

        bp_regular = next((item for item in counts if item['fuel_brand'] == 'BP' and item['fuel_grade'] == 'Regular'), None)
        assert bp_regular is not None
        assert bp_regular['count'] == 2

    def test_count_fillups_empty_list(self):
        """Test counting with no fill-ups"""
        fillups = []

        try:
            from src.services.calculations import count_fillups_by_brand_grade
        except ImportError:
            pytest.skip("Function not implemented yet")

        counts = count_fillups_by_brand_grade(fillups)
        assert len(counts) == 0

    def test_count_fillups_single_brand_grade(self):
        """Test counting with single brand/grade"""
        fillups = [
            {'fuel_brand': 'Shell', 'fuel_grade': 'Regular'},
            {'fuel_brand': 'Shell', 'fuel_grade': 'Regular'},
        ]

        try:
            from src.services.calculations import count_fillups_by_brand_grade
        except ImportError:
            pytest.skip("Function not implemented yet")

        counts = count_fillups_by_brand_grade(fillups)
        assert len(counts) == 1
        assert counts[0]['count'] == 2
