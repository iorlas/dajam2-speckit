"""
Calculation utilities for fill-up metrics.

This module implements all calculation logic for fuel consumption tracking:
- T091: Distance, unit price, consumption metric, cost per km calculations
- FR-035 through FR-038: Metric calculation formulas
- T100-T105: Rolling averages, aggregations, and date filtering for statistics
"""

from typing import Dict, Any, Optional, List
from decimal import Decimal
from datetime import datetime, timedelta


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


# ============================================================================
# Phase 6 (User Story 4) - Dashboard Statistics Functions
# ============================================================================


def calculate_rolling_average_consumption(
    fillups: List[Dict[str, Any]],
    days: int
) -> Optional[float]:
    """Calculate rolling average consumption over a time window.

    Formula: avg_consumption = sum(consumption_metrics) / count(valid_entries)

    Args:
        fillups: List of fill-up dictionaries containing 'date' and 'consumption_metric'
        days: Number of days to include in the rolling window

    Returns:
        Average consumption in L/100km, or None if no valid data

    Note:
        - Filters fill-ups within the specified day window
        - Skips entries with None consumption_metric
        - Returns None if no valid consumption metrics exist
    """
    if not fillups:
        return None

    from datetime import date as date_type

    today = datetime.now()
    cutoff_date = today - timedelta(days=days)

    def normalize_date(dt):
        """Convert any date/datetime to datetime for comparison."""
        if isinstance(dt, str):
            dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        if isinstance(dt, date_type) and not isinstance(dt, datetime):
            # Convert date to datetime (midnight)
            dt = datetime.combine(dt, datetime.min.time())
        return dt

    # Filter fillups within the time window and with valid consumption metrics
    valid_consumptions = []
    for fillup in fillups:
        fillup_date = normalize_date(fillup['date'])

        if fillup_date >= cutoff_date:
            consumption = fillup.get('consumption_metric')
            if consumption is not None:
                valid_consumptions.append(consumption)

    if not valid_consumptions:
        return None

    return sum(valid_consumptions) / len(valid_consumptions)


def calculate_rolling_average_cost_per_liter(
    fillups: List[Dict[str, Any]],
    days: int
) -> Optional[float]:
    """Calculate rolling average cost per liter over a time window.

    Formula: avg_cost_per_liter = sum(unit_prices) / count(entries)

    Args:
        fillups: List of fill-up dictionaries containing 'date' and 'unit_price'
        days: Number of days to include in the rolling window

    Returns:
        Average cost per liter in USD/L, or None if no data

    Note:
        - Filters fill-ups within the specified day window
        - All fill-ups should have unit_price (calculated for all entries)
        - Returns None if no entries exist
    """
    if not fillups:
        return None

    from datetime import date as date_type

    today = datetime.now()
    cutoff_date = today - timedelta(days=days)

    def normalize_date(dt):
        """Convert any date/datetime to datetime for comparison."""
        if isinstance(dt, str):
            dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        if isinstance(dt, date_type) and not isinstance(dt, datetime):
            # Convert date to datetime (midnight)
            dt = datetime.combine(dt, datetime.min.time())
        return dt

    # Filter fillups within the time window
    valid_prices = []
    for fillup in fillups:
        fillup_date = normalize_date(fillup['date'])

        if fillup_date >= cutoff_date:
            unit_price = fillup.get('unit_price')
            if unit_price is not None:
                valid_prices.append(unit_price)

    if not valid_prices:
        return None

    return sum(valid_prices) / len(valid_prices)


def calculate_total_spend(
    fillups: List[Dict[str, Any]]
) -> float:
    """Calculate total amount spent on fuel.

    Formula: total_spend = sum(total_amount_usd)

    Args:
        fillups: List of fill-up dictionaries containing 'total_amount_usd'

    Returns:
        Total amount spent in USD (0.0 if no fill-ups)
    """
    if not fillups:
        return 0.0

    total = sum(fillup.get('total_amount_usd', 0.0) for fillup in fillups)
    return float(total)


def calculate_total_distance(
    fillups: List[Dict[str, Any]]
) -> int:
    """Calculate total distance traveled.

    Formula: total_distance = sum(distance_since_last) for all non-None distances

    Args:
        fillups: List of fill-up dictionaries containing 'distance_since_last'

    Returns:
        Total distance in km (0 if no fill-ups with distance)

    Note:
        - Skips first fill-up (distance_since_last = None)
        - Includes zero distances (same odometer reading)
    """
    if not fillups:
        return 0

    total = 0
    for fillup in fillups:
        distance = fillup.get('distance_since_last')
        if distance is not None:
            total += distance

    return int(total)


def calculate_average_distance_per_day(
    fillups: List[Dict[str, Any]],
    days: int
) -> float:
    """Calculate average distance traveled per day.

    Formula: avg_distance_per_day = total_distance / days

    Args:
        fillups: List of fill-up dictionaries containing 'distance_since_last'
        days: Number of days in the period

    Returns:
        Average distance per day in km/day (0.0 if no distance data)

    Raises:
        ValueError: If days is zero or negative
    """
    if days <= 0:
        raise ValueError(f"Days must be positive, got {days}")

    total_distance = calculate_total_distance(fillups)
    return total_distance / days


def filter_fillups_by_date_range(
    fillups: List[Dict[str, Any]],
    period: str,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> List[Dict[str, Any]]:
    """Filter fill-ups by date range.

    Args:
        fillups: List of fill-up dictionaries containing 'date'
        period: Period type - 'last_30_days', 'last_90_days', 'year_to_date', or 'custom'
        start_date: Start date for custom period (required if period='custom')
        end_date: End date for custom period (required if period='custom')

    Returns:
        Filtered list of fill-ups within the specified date range

    Raises:
        ValueError: If period='custom' but start_date or end_date not provided
    """
    if not fillups:
        return []

    from datetime import date as date_type

    today = datetime.now()

    def normalize_date(dt):
        """Convert any date/datetime to datetime for comparison."""
        if isinstance(dt, str):
            dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        if isinstance(dt, date_type) and not isinstance(dt, datetime):
            # Convert date to datetime (midnight)
            dt = datetime.combine(dt, datetime.min.time())
        return dt

    # Determine date range based on period
    if period == 'last_30_days':
        cutoff_date = today - timedelta(days=30)
        filtered = []
        for fillup in fillups:
            fillup_date = normalize_date(fillup['date'])
            if fillup_date >= cutoff_date:
                filtered.append(fillup)
        return filtered

    elif period == 'last_90_days':
        cutoff_date = today - timedelta(days=90)
        filtered = []
        for fillup in fillups:
            fillup_date = normalize_date(fillup['date'])
            if fillup_date >= cutoff_date:
                filtered.append(fillup)
        return filtered

    elif period == 'year_to_date':
        year_start = datetime(today.year, 1, 1)
        filtered = []
        for fillup in fillups:
            fillup_date = normalize_date(fillup['date'])
            if fillup_date >= year_start:
                filtered.append(fillup)
        return filtered

    elif period == 'custom':
        if start_date is None or end_date is None:
            raise ValueError("start_date and end_date required for custom period")

        # Normalize the bounds
        start_date = normalize_date(start_date)
        end_date = normalize_date(end_date)

        filtered = []
        for fillup in fillups:
            fillup_date = normalize_date(fillup['date'])
            if start_date <= fillup_date <= end_date:
                filtered.append(fillup)
        return filtered

    else:
        raise ValueError(f"Invalid period: {period}")


# ============================================================================
# Phase 7 (User Story 5) - Brand Comparison Functions
# ============================================================================


def aggregate_by_brand_and_grade(
    fillups: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """Aggregate fill-ups by brand and grade.

    Groups fill-ups by normalized brand name and grade, preparing data
    for calculating averages and statistics.

    Args:
        fillups: List of fill-up dictionaries containing 'fuel_brand' and 'fuel_grade'

    Returns:
        List of unique brand/grade combinations with their fill-ups grouped together

    Note:
        - Brand names are normalized: trimmed and lowercased for consistent grouping
        - Returns list of dictionaries with 'fuel_brand', 'fuel_grade', and grouped data
    """
    if not fillups:
        return []

    # Normalize brand names (trim whitespace, lowercase)
    def normalize_brand(brand: str) -> str:
        return brand.strip().lower() if brand else ""

    # Group by normalized brand and grade
    from collections import defaultdict
    grouped: Dict[tuple, List[Dict]] = defaultdict(list)

    for fillup in fillups:
        brand = fillup.get('fuel_brand', '')
        grade = fillup.get('fuel_grade', '')

        # Normalize brand for grouping
        normalized_brand = normalize_brand(brand)

        # Use original (trimmed) brand for display, normalized for grouping key
        key = (normalized_brand, grade.strip() if grade else "")
        grouped[key].append(fillup)

    # Convert to list format with original brand names (capitalized properly)
    result = []
    for (normalized_brand, grade), fillups_list in grouped.items():
        # Get the original brand name from the first fillup in the group
        original_brand = fillups_list[0]['fuel_brand'].strip()
        result.append({
            'fuel_brand': original_brand,
            'fuel_grade': grade,
            'fillups': fillups_list
        })

    return result


def calculate_average_cost_per_liter_by_brand(
    fillups: List[Dict[str, Any]]
) -> Optional[float]:
    """Calculate average cost per liter for a brand/grade.

    Formula: avg_cost_per_liter = sum(unit_prices) / count(fillups)

    Args:
        fillups: List of fill-up dictionaries for a specific brand/grade

    Returns:
        Average cost per liter in USD/L, or None if no data

    Note:
        - All fill-ups should have unit_price calculated
        - Returns None if no valid unit prices exist
    """
    if not fillups:
        return None

    valid_prices = []
    for fillup in fillups:
        unit_price = fillup.get('unit_price')
        if unit_price is not None:
            valid_prices.append(unit_price)

    if not valid_prices:
        return None

    return sum(valid_prices) / len(valid_prices)


def calculate_average_consumption_by_brand(
    fillups: List[Dict[str, Any]]
) -> Optional[float]:
    """Calculate average consumption for a brand/grade.

    Formula: avg_consumption = sum(consumption_metrics) / count(valid_entries)

    Args:
        fillups: List of fill-up dictionaries for a specific brand/grade

    Returns:
        Average consumption in L/100km, or None if no valid data

    Note:
        - Only includes fill-ups with distance_since_last > 0
        - Skips first fill-ups and zero-distance entries
        - Returns None if no valid consumption metrics exist
    """
    if not fillups:
        return None

    valid_consumptions = []
    for fillup in fillups:
        # Only include fill-ups with valid distance and consumption
        distance = fillup.get('distance_since_last')
        consumption = fillup.get('consumption_metric')

        if distance is not None and distance > 0 and consumption is not None:
            valid_consumptions.append(consumption)

    if not valid_consumptions:
        return None

    return sum(valid_consumptions) / len(valid_consumptions)


def count_fillups_by_brand_grade(
    fillups: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """Count fill-ups for each brand/grade combination.

    Args:
        fillups: List of fill-up dictionaries containing 'fuel_brand' and 'fuel_grade'

    Returns:
        List of dictionaries with 'fuel_brand', 'fuel_grade', and 'count' for each combination

    Note:
        - Uses normalized brand names (trimmed, case-insensitive)
        - Returns empty list if no fill-ups
    """
    if not fillups:
        return []

    # Group and count
    from collections import defaultdict
    counts: Dict[tuple, int] = defaultdict(int)

    def normalize_brand(brand: str) -> str:
        return brand.strip().lower() if brand else ""

    # Track original brand names for display
    original_brands: Dict[tuple, str] = {}

    for fillup in fillups:
        brand = fillup.get('fuel_brand', '')
        grade = fillup.get('fuel_grade', '')

        normalized_brand = normalize_brand(brand)
        key = (normalized_brand, grade.strip() if grade else "")

        counts[key] += 1

        # Store original brand name (first occurrence)
        if key not in original_brands:
            original_brands[key] = brand.strip()

    # Convert to list format
    result = []
    for (normalized_brand, grade), count in counts.items():
        result.append({
            'fuel_brand': original_brands[(normalized_brand, grade)],
            'fuel_grade': grade,
            'count': count
        })

    return result

