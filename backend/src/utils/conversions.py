"""
Unit conversion utilities for metric and imperial systems.

All data is stored in metric units (km, liters) in the database.
These utilities convert between metric and imperial for display purposes.

Conversion Constants:
- 1 mile = 1.60934 kilometers
- 1 US gallon = 3.78541 liters
- MPG <-> L/100km magic number: 235.214 (derived from 100 / (1.60934 / 3.78541))
"""

# Conversion constants
KM_PER_MILE = 1.60934
LITERS_PER_GALLON = 3.78541
MPG_L100KM_FACTOR = 235.214  # 100 / (KM_PER_MILE / LITERS_PER_GALLON)


def km_to_miles(kilometers: float) -> float:
    """
    Convert kilometers to miles.

    Args:
        kilometers: Distance in kilometers

    Returns:
        Distance in miles

    Example:
        >>> round(km_to_miles(100), 2)
        62.14
    """
    return kilometers / KM_PER_MILE


def miles_to_km(miles: float) -> float:
    """
    Convert miles to kilometers.

    Args:
        miles: Distance in miles

    Returns:
        Distance in kilometers

    Example:
        >>> round(miles_to_km(62.14), 2)
        100.0
    """
    return miles * KM_PER_MILE


def liters_to_gallons(liters: float) -> float:
    """
    Convert liters to US gallons.

    Args:
        liters: Volume in liters

    Returns:
        Volume in US gallons

    Example:
        >>> round(liters_to_gallons(100), 2)
        26.42
    """
    return liters / LITERS_PER_GALLON


def gallons_to_liters(gallons: float) -> float:
    """
    Convert US gallons to liters.

    Args:
        gallons: Volume in US gallons

    Returns:
        Volume in liters

    Example:
        >>> round(gallons_to_liters(26.42), 2)
        100.0
    """
    return gallons * LITERS_PER_GALLON


def liters_per_100km_to_mpg(liters_per_100km: float) -> float:
    """
    Convert fuel efficiency from L/100km to MPG (US).

    Args:
        liters_per_100km: Fuel consumption in liters per 100 kilometers

    Returns:
        Fuel efficiency in miles per gallon

    Raises:
        ValueError: If liters_per_100km is zero or negative

    Example:
        >>> round(liters_per_100km_to_mpg(8.5), 1)
        27.7
    """
    if liters_per_100km <= 0:
        raise ValueError("L/100km must be positive")

    return MPG_L100KM_FACTOR / liters_per_100km


def mpg_to_liters_per_100km(mpg: float) -> float:
    """
    Convert fuel efficiency from MPG (US) to L/100km.

    Args:
        mpg: Fuel efficiency in miles per gallon

    Returns:
        Fuel consumption in liters per 100 kilometers

    Raises:
        ValueError: If mpg is zero or negative

    Example:
        >>> round(mpg_to_liters_per_100km(27.7), 1)
        8.5
    """
    if mpg <= 0:
        raise ValueError("MPG must be positive")

    return MPG_L100KM_FACTOR / mpg


def cost_per_km_to_cost_per_mile(cost_per_km: float) -> float:
    """
    Convert cost per kilometer to cost per mile.

    Args:
        cost_per_km: Cost per kilometer (e.g., USD per km)

    Returns:
        Cost per mile

    Example:
        >>> round(cost_per_km_to_cost_per_mile(0.12), 2)
        0.19
    """
    return cost_per_km * KM_PER_MILE


def cost_per_mile_to_cost_per_km(cost_per_mile: float) -> float:
    """
    Convert cost per mile to cost per kilometer.

    Args:
        cost_per_mile: Cost per mile (e.g., USD per mile)

    Returns:
        Cost per kilometer

    Example:
        >>> round(cost_per_mile_to_cost_per_km(0.19), 2)
        0.12
    """
    return cost_per_mile / KM_PER_MILE


# Batch conversion functions for API responses


def convert_distance_metric(value: float, to_imperial: bool) -> float:
    """
    Convert distance value based on user preference.

    Args:
        value: Distance in kilometers (canonical storage format)
        to_imperial: If True, convert to miles; if False, keep in kilometers

    Returns:
        Distance in requested unit system
    """
    return km_to_miles(value) if to_imperial else value


def convert_volume_metric(value: float, to_imperial: bool) -> float:
    """
    Convert volume value based on user preference.

    Args:
        value: Volume in liters (canonical storage format)
        to_imperial: If True, convert to gallons; if False, keep in liters

    Returns:
        Volume in requested unit system
    """
    return liters_to_gallons(value) if to_imperial else value


def convert_efficiency_metric(value: float, to_imperial: bool) -> float:
    """
    Convert fuel efficiency based on user preference.

    Args:
        value: Fuel consumption in L/100km (canonical storage format)
        to_imperial: If True, convert to MPG; if False, keep in L/100km

    Returns:
        Fuel efficiency in requested unit system

    Raises:
        ValueError: If value is zero or negative
    """
    if value <= 0:
        raise ValueError("Efficiency value must be positive")

    return liters_per_100km_to_mpg(value) if to_imperial else value


def convert_cost_per_distance(value: float, to_imperial: bool) -> float:
    """
    Convert cost per distance based on user preference.

    Args:
        value: Cost per kilometer (canonical storage format)
        to_imperial: If True, convert to cost per mile; if False, keep cost per km

    Returns:
        Cost per distance in requested unit system
    """
    return cost_per_km_to_cost_per_mile(value) if to_imperial else value
