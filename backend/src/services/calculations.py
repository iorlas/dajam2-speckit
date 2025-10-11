"""
Calculation utilities for fill-up metrics.

This module implements all calculation logic for fuel consumption tracking:
- T091: Distance, unit price, consumption metric, cost per km calculations
- FR-035 through FR-038: Metric calculation formulas
"""

from typing import Dict, Any, Optional
from decimal import Decimal


def calculate_distance_since_last(
    current_odometer: int,
    previous_odometer: int
) -> int:
    """Calculate distance traveled since last fill-up.

    Formula: distance = current_odometer - previous_odometer

    Args:
        current_odometer: Current odometer reading in km
        previous_odometer: Previous odometer reading in km

    Returns:
        Distance traveled in km

    Raises:
        ValueError: If current < previous (odometer rollback)
    """
    if current_odometer < previous_odometer:
        raise ValueError(
            f"Current odometer ({current_odometer} km) must be greater than "
            f"previous odometer ({previous_odometer} km)"
        )

    return current_odometer - previous_odometer


def calculate_unit_price(
    total_amount: float,
    quantity_liters: float
) -> float:
    """Calculate price per liter.

    Formula: unit_price = total_amount / quantity_liters

    Args:
        total_amount: Total amount paid in USD
        quantity_liters: Fuel quantity in liters

    Returns:
        Price per liter in USD/L

    Raises:
        ValueError: If amount or liters are invalid (negative or zero)
    """
    if total_amount <= 0:
        raise ValueError(f"Amount must be positive, got {total_amount}")

    if quantity_liters <= 0:
        raise ValueError(f"Quantity must be positive, got {quantity_liters}")

    return total_amount / quantity_liters


def calculate_consumption_metric(
    quantity_liters: float,
    distance_km: float
) -> float:
    """Calculate fuel consumption in L/100km.

    Formula: consumption = (quantity_liters / distance_km) * 100

    Args:
        quantity_liters: Fuel quantity in liters
        distance_km: Distance traveled in kilometers

    Returns:
        Fuel consumption in liters per 100 km

    Raises:
        ValueError: If liters or distance are invalid (negative or zero)
    """
    if quantity_liters <= 0:
        raise ValueError(f"Quantity must be positive, got {quantity_liters}")

    if distance_km <= 0:
        raise ValueError(f"Distance must be positive, got {distance_km}")

    return (quantity_liters / distance_km) * 100


def calculate_cost_per_km(
    total_amount: float,
    distance_km: float
) -> float:
    """Calculate cost per kilometer.

    Formula: cost_per_km = total_amount / distance_km

    Args:
        total_amount: Total amount paid in USD
        distance_km: Distance traveled in kilometers

    Returns:
        Cost per kilometer in USD/km

    Raises:
        ValueError: If amount or distance are invalid (negative or zero)
    """
    if total_amount <= 0:
        raise ValueError(f"Amount must be positive, got {total_amount}")

    if distance_km <= 0:
        raise ValueError(f"Distance must be positive, got {distance_km}")

    return total_amount / distance_km


def calculate_metrics_for_fillup(
    fillup_data: Dict[str, Any],
    previous_fillup: Optional[Dict[str, Any]]
) -> Dict[str, Optional[float]]:
    """Calculate all metrics for a fill-up entry.

    This is a convenience function that calculates all possible metrics
    for a fill-up based on current and previous data.

    Args:
        fillup_data: Current fill-up data containing:
            - odometer_reading: int
            - quantity_liters: float
            - total_amount_usd: float
        previous_fillup: Previous fill-up data (or None if first fill-up)
            - odometer_reading: int

    Returns:
        Dictionary with calculated metrics:
            - distance_since_last: int or None (if first fill-up)
            - unit_price: float
            - consumption_metric: float or None (if no distance)
            - cost_per_km: float or None (if no distance)
    """
    metrics = {
        "distance_since_last": None,
        "unit_price": None,
        "consumption_metric": None,
        "cost_per_km": None,
    }

    # Always calculate unit price (doesn't depend on previous fill-up)
    try:
        metrics["unit_price"] = calculate_unit_price(
            fillup_data["total_amount_usd"],
            fillup_data["quantity_liters"]
        )
    except (ValueError, ZeroDivisionError):
        metrics["unit_price"] = None

    # If no previous fill-up, return early (first fill-up)
    if previous_fillup is None:
        return metrics

    # Calculate distance since last fill-up
    try:
        distance = calculate_distance_since_last(
            fillup_data["odometer_reading"],
            previous_fillup["odometer_reading"]
        )
        metrics["distance_since_last"] = distance

        # If distance is zero, cannot calculate consumption or cost per km
        if distance == 0:
            return metrics

        # Calculate consumption metric
        try:
            metrics["consumption_metric"] = calculate_consumption_metric(
                fillup_data["quantity_liters"],
                distance
            )
        except (ValueError, ZeroDivisionError):
            metrics["consumption_metric"] = None

        # Calculate cost per km
        try:
            metrics["cost_per_km"] = calculate_cost_per_km(
                fillup_data["total_amount_usd"],
                distance
            )
        except (ValueError, ZeroDivisionError):
            metrics["cost_per_km"] = None

    except (ValueError, ZeroDivisionError):
        # Distance calculation failed (e.g., odometer rollback)
        metrics["distance_since_last"] = None

    return metrics
