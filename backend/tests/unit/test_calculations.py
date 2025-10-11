"""
Unit tests for calculation utilities

Tests for Phase 5 (User Story 3):
- T081: Distance since last calculation
- T082: Unit price calculation
- T083: Consumption metric calculation (L/100km)
- T084: Cost per km calculation
- T085: Handling first fill-up (no previous entry)
- T086: Handling zero distance (division by zero)
"""

import pytest
from decimal import Decimal

# Import calculation functions - to be implemented in src/services/calculations.py
try:
    from src.services.calculations import (
        calculate_distance_since_last,
        calculate_unit_price,
        calculate_consumption_metric,
        calculate_cost_per_km,
        calculate_metrics_for_fillup,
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
