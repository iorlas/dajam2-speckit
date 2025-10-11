"""
Unit tests for unit conversion utilities.

Tests conversion between metric and imperial units:
- Distance: km <-> miles
- Volume: liters <-> gallons
- Efficiency: L/100km <-> MPG
- Cost per distance: cost/km <-> cost/mile
"""

import pytest
from src.utils.conversions import (
    km_to_miles,
    miles_to_km,
    liters_to_gallons,
    gallons_to_liters,
    liters_per_100km_to_mpg,
    mpg_to_liters_per_100km,
    cost_per_km_to_cost_per_mile,
    cost_per_mile_to_cost_per_km,
)


class TestDistanceConversions:
    """Test distance conversion functions."""

    def test_km_to_miles_conversion(self):
        """1 mile = 1.60934 km, so 100 km = 62.1371 miles."""
        assert round(km_to_miles(100), 2) == 62.14
        assert round(km_to_miles(450), 2) == 279.62
        assert round(km_to_miles(1), 4) == 0.6214

    def test_miles_to_km_conversion(self):
        """1 mile = 1.60934 km."""
        assert round(miles_to_km(100), 2) == 160.93
        assert round(miles_to_km(62.14), 2) == 100.00
        assert round(miles_to_km(1), 5) == 1.60934

    def test_distance_round_trip_conversion(self):
        """Converting km -> miles -> km should return original value."""
        km_value = 450.0
        miles_value = km_to_miles(km_value)
        km_back = miles_to_km(miles_value)
        assert round(km_back, 2) == round(km_value, 2)

    def test_km_to_miles_zero(self):
        """Zero distance should convert to zero."""
        assert km_to_miles(0) == 0.0

    def test_km_to_miles_precision(self):
        """Distance conversions should maintain 2 decimal precision."""
        result = km_to_miles(123.456)
        # Should return a float with 2 decimals when rounded
        assert round(result, 2) == 76.71


class TestVolumeConversions:
    """Test volume conversion functions."""

    def test_liters_to_gallons_conversion(self):
        """1 gallon = 3.78541 L, so 100 L = 26.4172 gallons."""
        assert round(liters_to_gallons(100), 2) == 26.42
        assert round(liters_to_gallons(40), 2) == 10.57
        assert round(liters_to_gallons(1), 5) == 0.26417

    def test_gallons_to_liters_conversion(self):
        """1 gallon = 3.78541 L."""
        assert round(gallons_to_liters(10), 2) == 37.85
        assert round(gallons_to_liters(26.42), 2) == 100.01
        assert round(gallons_to_liters(1), 5) == 3.78541

    def test_volume_round_trip_conversion(self):
        """Converting liters -> gallons -> liters should return original value."""
        liters_value = 38.5
        gallons_value = liters_to_gallons(liters_value)
        liters_back = gallons_to_liters(gallons_value)
        assert round(liters_back, 2) == round(liters_value, 2)

    def test_liters_to_gallons_zero(self):
        """Zero volume should convert to zero."""
        assert liters_to_gallons(0) == 0.0

    def test_liters_to_gallons_precision(self):
        """Volume conversions should maintain 2 decimal precision."""
        result = liters_to_gallons(50.123)
        assert round(result, 2) == 13.24


class TestEfficiencyConversions:
    """Test fuel efficiency conversion functions."""

    def test_liters_per_100km_to_mpg_conversion(self):
        """
        8.5 L/100km should convert to approximately 27.6 MPG.
        Formula: MPG = 235.214 / (L/100km)
        """
        assert round(liters_per_100km_to_mpg(8.5), 1) == 27.7
        assert round(liters_per_100km_to_mpg(10.0), 1) == 23.5
        assert round(liters_per_100km_to_mpg(5.0), 1) == 47.0

    def test_mpg_to_liters_per_100km_conversion(self):
        """
        27.7 MPG should convert to approximately 8.5 L/100km.
        Formula: L/100km = 235.214 / MPG
        """
        assert round(mpg_to_liters_per_100km(27.7), 1) == 8.5
        assert round(mpg_to_liters_per_100km(23.5), 1) == 10.0
        assert round(mpg_to_liters_per_100km(47.0), 1) == 5.0

    def test_efficiency_round_trip_conversion(self):
        """Converting L/100km -> MPG -> L/100km should return original value."""
        l100km_value = 8.6
        mpg_value = liters_per_100km_to_mpg(l100km_value)
        l100km_back = mpg_to_liters_per_100km(mpg_value)
        assert round(l100km_back, 1) == round(l100km_value, 1)

    def test_efficiency_conversion_precision(self):
        """Efficiency conversions should maintain 1 decimal precision."""
        result = liters_per_100km_to_mpg(8.567)
        assert round(result, 1) == 27.5

    def test_efficiency_zero_handling(self):
        """Zero efficiency values should raise ValueError or return inf."""
        with pytest.raises((ValueError, ZeroDivisionError)):
            liters_per_100km_to_mpg(0)

        with pytest.raises((ValueError, ZeroDivisionError)):
            mpg_to_liters_per_100km(0)


class TestCostConversions:
    """Test cost per distance conversion functions."""

    def test_cost_per_km_to_cost_per_mile(self):
        """
        $0.12/km should convert to $0.19/mile.
        Formula: cost_per_mile = cost_per_km * 1.60934
        """
        assert round(cost_per_km_to_cost_per_mile(0.12), 2) == 0.19
        assert round(cost_per_km_to_cost_per_mile(0.10), 2) == 0.16
        assert round(cost_per_km_to_cost_per_mile(0.15), 2) == 0.24

    def test_cost_per_mile_to_cost_per_km(self):
        """
        $0.19/mile should convert to $0.12/km.
        Formula: cost_per_km = cost_per_mile / 1.60934
        """
        assert round(cost_per_mile_to_cost_per_km(0.19), 2) == 0.12
        assert round(cost_per_mile_to_cost_per_km(0.16), 2) == 0.10
        assert round(cost_per_mile_to_cost_per_km(0.24), 2) == 0.15

    def test_cost_round_trip_conversion(self):
        """Converting cost/km -> cost/mile -> cost/km should return original value."""
        cost_km = 0.122
        cost_mile = cost_per_km_to_cost_per_mile(cost_km)
        cost_km_back = cost_per_mile_to_cost_per_km(cost_mile)
        assert round(cost_km_back, 2) == round(cost_km, 2)

    def test_cost_zero_handling(self):
        """Zero cost should convert to zero."""
        assert cost_per_km_to_cost_per_mile(0) == 0.0
        assert cost_per_mile_to_cost_per_km(0) == 0.0

    def test_cost_conversion_precision(self):
        """Cost conversions should maintain 2 decimal precision."""
        result = cost_per_km_to_cost_per_mile(0.1234)
        assert round(result, 2) == 0.20


class TestConversionConstants:
    """Test that conversion constants are accurate."""

    def test_km_per_mile_constant(self):
        """1 mile should equal 1.60934 km."""
        # Convert 1 mile to km
        assert round(miles_to_km(1), 5) == 1.60934

    def test_liters_per_gallon_constant(self):
        """1 US gallon should equal 3.78541 liters."""
        # Convert 1 gallon to liters
        assert round(gallons_to_liters(1), 5) == 3.78541

    def test_mpg_l100km_magic_number(self):
        """
        The magic number for MPG <-> L/100km conversion is 235.214.
        This is derived from: 100 / (1.60934 / 3.78541) = 235.214
        """
        # Test that 1 L/100km converts to 235.214 MPG
        assert round(liters_per_100km_to_mpg(1), 3) == 235.214
        # Test that 1 MPG converts to 235.214 L/100km
        assert round(mpg_to_liters_per_100km(1), 3) == 235.214


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_very_large_values(self):
        """Conversions should handle very large values."""
        large_km = 1000000.0
        miles = km_to_miles(large_km)
        assert miles > 0
        assert round(km_to_miles(large_km) / 621371, 1) == 1.0

    def test_very_small_values(self):
        """Conversions should handle very small values."""
        small_km = 0.001
        miles = km_to_miles(small_km)
        assert miles > 0
        assert miles < 1

    def test_negative_values(self):
        """Negative values should convert correctly (though invalid for our domain)."""
        # While negative distances don't make sense in our domain,
        # the math should still work
        assert km_to_miles(-100) < 0
        assert liters_to_gallons(-10) < 0
