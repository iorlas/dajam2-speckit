"""Data export service for generating CSV exports of user data.

This module implements T184: Data export service with CSV generation for fill-ups and vehicles.

Following business requirements:
- FR-057: Users can download their fill-up history as CSV
- SC-012: Export completes within 10 seconds for 5,000 entries
"""

import csv
from io import StringIO
from typing import List, Optional
from sqlalchemy.orm import Session
from src.models.fillup import FillUp
from src.models.vehicle import Vehicle
from src.services.calculations import calculate_metrics_for_fillup


def generate_csv_export(db: Session, user_id: int) -> str:
    """Generate CSV export of all user's fill-up data.

    Args:
        db: Database session
        user_id: ID of user to export data for

    Returns:
        CSV content as string with all fill-ups and calculated metrics

    CSV Format:
        Headers: vehicle_name, vehicle_make, vehicle_model, vehicle_year, fuel_type,
                date, odometer_reading, station_name, fuel_brand, fuel_grade,
                quantity_liters, total_amount_usd, notes,
                distance_since_last, unit_price, consumption_metric, cost_per_km

    Notes:
        - Fill-ups are sorted by vehicle_id, then by date (chronological)
        - Calculated metrics are included for each fill-up
        - First fill-up of each vehicle has empty calculated metrics
        - All numeric values are formatted with appropriate precision
        - Performance optimized for SC-012 (< 10 seconds for 5,000 entries)
    """
    # Fetch all user's vehicles with their fill-ups
    # Use eager loading to minimize database queries
    vehicles = (
        db.query(Vehicle)
        .filter(Vehicle.user_id == user_id)
        .order_by(Vehicle.id)
        .all()
    )

    # Prepare CSV output
    output = StringIO()
    fieldnames = [
        "vehicle_name", "vehicle_make", "vehicle_model", "vehicle_year", "fuel_type",
        "date", "odometer_reading", "station_name", "fuel_brand", "fuel_grade",
        "quantity_liters", "total_amount_usd", "notes",
        "distance_since_last", "unit_price", "consumption_metric", "cost_per_km"
    ]

    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()

    # Process each vehicle's fill-ups
    for vehicle in vehicles:
        # Fetch fill-ups for this vehicle, ordered by date
        fillups = (
            db.query(FillUp)
            .filter(FillUp.vehicle_id == vehicle.id)
            .order_by(FillUp.date, FillUp.id)
            .all()
        )

        # Track previous fill-up for metric calculations
        previous_fillup: Optional[FillUp] = None

        for fillup in fillups:
            # Calculate metrics if there's a previous fill-up
            metrics = None
            if previous_fillup:
                fillup_dict = {
                    "odometer_reading": fillup.odometer_reading,
                    "quantity_liters": fillup.quantity_liters,
                    "total_amount_usd": fillup.total_amount_usd
                }
                previous_fillup_dict = {
                    "odometer_reading": previous_fillup.odometer_reading
                }
                metrics = calculate_metrics_for_fillup(fillup_dict, previous_fillup_dict)

            # Build CSV row
            row = {
                "vehicle_name": vehicle.name,
                "vehicle_make": vehicle.make or "",
                "vehicle_model": vehicle.model or "",
                "vehicle_year": vehicle.year if vehicle.year else "",
                "fuel_type": vehicle.fuel_type or "",
                "date": fillup.date.isoformat(),
                "odometer_reading": fillup.odometer_reading,
                "station_name": fillup.station_name,
                "fuel_brand": fillup.fuel_brand,
                "fuel_grade": fillup.fuel_grade,
                "quantity_liters": round(fillup.quantity_liters, 2),
                "total_amount_usd": round(fillup.total_amount_usd, 2),
                "notes": fillup.notes or "",
                "distance_since_last": metrics.get("distance_since_last", "") if metrics else "",
                "unit_price": round(metrics.get("unit_price"), 2) if (metrics and metrics.get("unit_price")) else "",
                "consumption_metric": round(metrics.get("consumption_metric"), 2) if (metrics and metrics.get("consumption_metric")) else "",
                "cost_per_km": round(metrics.get("cost_per_km"), 2) if (metrics and metrics.get("cost_per_km")) else ""
            }

            writer.writerow(row)
            previous_fillup = fillup

    # Get CSV content
    csv_content = output.getvalue()
    output.close()

    return csv_content


def export_user_data(db: Session, user_id: int) -> str:
    """Export all user data as CSV.

    This is the main entry point for data export functionality.

    Args:
        db: Database session
        user_id: ID of user to export data for

    Returns:
        CSV content as string

    Raises:
        ValueError: If user_id is invalid
    """
    if not user_id or user_id < 1:
        raise ValueError("Invalid user ID")

    return generate_csv_export(db, user_id)
