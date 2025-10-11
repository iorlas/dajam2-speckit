"""
Statistics service for dashboard and analytics

T111: Implements methods for dashboard summary, rolling averages, and aggregations
T114: Period filtering logic
T115: Empty state handling
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session

from src.models.fillup import FillUp
from src.models.vehicle import Vehicle
from src.services.calculations import (
    calculate_rolling_average_consumption,
    calculate_rolling_average_cost_per_liter,
    calculate_total_spend,
    calculate_total_distance,
    calculate_average_distance_per_day,
    filter_fillups_by_date_range,
    aggregate_by_brand_and_grade,
    calculate_average_cost_per_liter_by_brand,
    calculate_average_consumption_by_brand,
    calculate_cost_per_km,
)


class StatisticsService:
    """Service for calculating dashboard statistics and analytics"""

    def __init__(self, db: Session):
        self.db = db

    def get_dashboard_statistics(
        self,
        user_id: int,
        period: str = "last_30_days",
        vehicle_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get dashboard statistics for a user.

        Args:
            user_id: ID of the user
            period: Period type ('last_30_days', 'last_90_days', 'year_to_date', 'custom')
            vehicle_id: Optional vehicle ID to filter by specific vehicle
            start_date: Start date for custom period
            end_date: End date for custom period

        Returns:
            Dictionary with summary statistics and period info

        Note:
            - T115: Returns None summary if no fill-ups in period
            - T114: Applies period filtering logic
        """
        # Query fill-ups for the user (need to join with Vehicle for user_id)
        from src.models.vehicle import Vehicle
        query = self.db.query(FillUp).join(
            Vehicle, FillUp.vehicle_id == Vehicle.id
        ).filter(Vehicle.user_id == user_id)

        # Filter by vehicle if specified
        if vehicle_id is not None:
            query = query.filter(FillUp.vehicle_id == vehicle_id)

        # Get all fill-ups (we'll filter by date in memory using our calculation functions)
        fillups = query.order_by(FillUp.date.asc(), FillUp.odometer_reading.asc()).all()

        # Convert to dictionaries and calculate metrics for each fill-up
        from src.services.calculations import calculate_metrics_for_fillup

        fillup_dicts = []
        previous_fillup_by_vehicle = {}  # Track previous fill-up per vehicle

        for f in fillups:
            # Get previous fill-up for this vehicle
            previous = previous_fillup_by_vehicle.get(f.vehicle_id)

            # Prepare current fillup data
            current_data = {
                'odometer_reading': f.odometer_reading,
                'quantity_liters': float(f.quantity_liters),
                'total_amount_usd': float(f.total_amount_usd),
            }

            # Prepare previous fillup data if exists
            prev_data = None
            if previous:
                prev_data = {'odometer_reading': previous['odometer_reading']}

            # Calculate metrics
            metrics = calculate_metrics_for_fillup(current_data, prev_data)

            # Build fillup dictionary with calculated metrics
            fillup_dict = {
                'id': f.id,
                'date': f.date,
                'vehicle_id': f.vehicle_id,
                'odometer_reading': f.odometer_reading,
                'quantity_liters': float(f.quantity_liters),
                'total_amount_usd': float(f.total_amount_usd),
                'distance_since_last': metrics['distance_since_last'],
                'unit_price': metrics['unit_price'],
                'consumption_metric': metrics['consumption_metric'],
                'cost_per_km': metrics['cost_per_km'],
            }

            fillup_dicts.append(fillup_dict)

            # Update previous fill-up tracker for this vehicle
            previous_fillup_by_vehicle[f.vehicle_id] = fillup_dict

        # Filter by date range using our calculation function
        filtered_fillups = filter_fillups_by_date_range(
            fillup_dicts,
            period=period,
            start_date=start_date,
            end_date=end_date
        )

        # T115: Empty state handling - return None summary if no data
        if not filtered_fillups:
            return {
                'summary': None,
                'period': period,
                'vehicle_id': vehicle_id
            }

        # Calculate number of days in period for average distance per day
        days = self._get_period_days(period, start_date, end_date)

        # Calculate all summary statistics
        summary = {
            'avg_consumption_metric': calculate_rolling_average_consumption(
                filtered_fillups, days
            ),
            'avg_cost_per_liter': calculate_rolling_average_cost_per_liter(
                filtered_fillups, days
            ),
            'total_spend': calculate_total_spend(filtered_fillups),
            'total_distance': calculate_total_distance(filtered_fillups),
            'avg_distance_per_day': calculate_average_distance_per_day(
                filtered_fillups, days
            ) if days > 0 else 0.0,
            'fillup_count': len(filtered_fillups)
        }

        return {
            'summary': summary,
            'period': period,
            'vehicle_id': vehicle_id
        }

    def get_cost_chart_data(
        self,
        user_id: int,
        period: str = "last_30_days",
        vehicle_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get cost per liter time series data for charts.

        Args:
            user_id: ID of the user
            period: Period type
            vehicle_id: Optional vehicle ID to filter
            start_date: Start date for custom period
            end_date: End date for custom period

        Returns:
            Dictionary with data points for cost chart
        """
        # Query fill-ups for the user (need to join with Vehicle for user_id)
        from src.models.vehicle import Vehicle
        query = self.db.query(FillUp).join(
            Vehicle, FillUp.vehicle_id == Vehicle.id
        ).filter(Vehicle.user_id == user_id)

        # Filter by vehicle if specified
        if vehicle_id is not None:
            query = query.filter(FillUp.vehicle_id == vehicle_id)

        # Get all fill-ups
        fillups = query.order_by(FillUp.date.asc()).all()

        # Convert to dictionaries with calculated unit price
        fillup_dicts = [
            {
                'id': f.id,
                'date': f.date,
                'unit_price': float(f.total_amount_usd) / float(f.quantity_liters),
            }
            for f in fillups
        ]

        # Filter by date range
        filtered_fillups = filter_fillups_by_date_range(
            fillup_dicts,
            period=period,
            start_date=start_date,
            end_date=end_date
        )

        # Create data points (all fill-ups have unit_price)
        data_points = [
            {
                'date': fillup['date'],
                'cost_per_liter': fillup['unit_price'],
                'consumption_metric': None  # Not used for cost chart
            }
            for fillup in filtered_fillups
        ]

        return {
            'data_points': data_points,
            'period': period,
            'vehicle_id': vehicle_id
        }

    def get_consumption_chart_data(
        self,
        user_id: int,
        period: str = "last_30_days",
        vehicle_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get consumption metric time series data for charts.

        Args:
            user_id: ID of the user
            period: Period type
            vehicle_id: Optional vehicle ID to filter
            start_date: Start date for custom period
            end_date: End date for custom period

        Returns:
            Dictionary with data points for consumption chart

        Note:
            Filters out fill-ups with None consumption_metric
            (first fill-up or zero distance entries)
        """
        # Query fill-ups for the user (need to join with Vehicle for user_id)
        from src.models.vehicle import Vehicle
        from src.services.calculations import calculate_metrics_for_fillup

        query = self.db.query(FillUp).join(
            Vehicle, FillUp.vehicle_id == Vehicle.id
        ).filter(Vehicle.user_id == user_id)

        # Filter by vehicle if specified
        if vehicle_id is not None:
            query = query.filter(FillUp.vehicle_id == vehicle_id)

        # Get all fill-ups
        fillups = query.order_by(FillUp.date.asc(), FillUp.odometer_reading.asc()).all()

        # Convert to dictionaries and calculate consumption metrics
        fillup_dicts = []
        previous_fillup_by_vehicle = {}

        for f in fillups:
            # Get previous fill-up for this vehicle
            previous = previous_fillup_by_vehicle.get(f.vehicle_id)

            # Prepare current fillup data
            current_data = {
                'odometer_reading': f.odometer_reading,
                'quantity_liters': float(f.quantity_liters),
                'total_amount_usd': float(f.total_amount_usd),
            }

            # Prepare previous fillup data if exists
            prev_data = None
            if previous:
                prev_data = {'odometer_reading': previous['odometer_reading']}

            # Calculate metrics
            metrics = calculate_metrics_for_fillup(current_data, prev_data)

            # Build fillup dictionary
            fillup_dict = {
                'id': f.id,
                'date': f.date,
                'vehicle_id': f.vehicle_id,
                'odometer_reading': f.odometer_reading,
                'consumption_metric': metrics['consumption_metric'],
            }

            fillup_dicts.append(fillup_dict)

            # Update previous fill-up tracker for this vehicle
            previous_fillup_by_vehicle[f.vehicle_id] = fillup_dict

        # Filter by date range
        filtered_fillups = filter_fillups_by_date_range(
            fillup_dicts,
            period=period,
            start_date=start_date,
            end_date=end_date
        )

        # Create data points - only include fill-ups with consumption metrics
        data_points = [
            {
                'date': fillup['date'],
                'cost_per_liter': None,  # Not used for consumption chart
                'consumption_metric': fillup['consumption_metric']
            }
            for fillup in filtered_fillups
            if fillup['consumption_metric'] is not None
        ]

        return {
            'data_points': data_points,
            'period': period,
            'vehicle_id': vehicle_id
        }

    def _get_period_days(
        self,
        period: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> int:
        """Get number of days in a period.

        Args:
            period: Period type
            start_date: Start date for custom period
            end_date: End date for custom period

        Returns:
            Number of days in the period
        """
        if period == 'last_30_days':
            return 30
        elif period == 'last_90_days':
            return 90
        elif period == 'year_to_date':
            today = datetime.now()
            year_start = datetime(today.year, 1, 1)
            return (today - year_start).days
        elif period == 'custom':
            if start_date and end_date:
                return (end_date - start_date).days
            return 30  # Default fallback
        else:
            return 30  # Default fallback

    def get_brand_comparison(
        self,
        user_id: int,
        period: str = "last_30_days",
        vehicle_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get brand/grade comparison statistics.

        T130: Implements brand comparison by aggregating fill-ups by brand and grade,
        then calculating average cost per liter, average consumption, and fill-up counts.

        Args:
            user_id: ID of the user
            period: Period type ('last_30_days', 'last_90_days', 'year_to_date', 'custom')
            vehicle_id: Optional vehicle ID to filter by specific vehicle
            start_date: Start date for custom period
            end_date: End date for custom period

        Returns:
            Dictionary with list of brand statistics sorted by fillup_count descending

        Note:
            - Returns empty brands list if no fill-ups in period
            - Brands are sorted by fill-up count (most used first)
            - Only includes fill-ups with distance > 0 for consumption averages
        """
        # Query fill-ups for the user (join with Vehicle for user_id)
        from src.services.calculations import calculate_metrics_for_fillup

        query = self.db.query(FillUp).join(
            Vehicle, FillUp.vehicle_id == Vehicle.id
        ).filter(Vehicle.user_id == user_id)

        # Filter by vehicle if specified
        if vehicle_id is not None:
            query = query.filter(FillUp.vehicle_id == vehicle_id)

        # Get all fill-ups
        fillups = query.order_by(FillUp.date.asc(), FillUp.odometer_reading.asc()).all()

        # Convert to dictionaries and calculate metrics for each fill-up
        fillup_dicts = []
        previous_fillup_by_vehicle = {}  # Track previous fill-up per vehicle

        for f in fillups:
            # Get previous fill-up for this vehicle
            previous = previous_fillup_by_vehicle.get(f.vehicle_id)

            # Prepare current fillup data
            current_data = {
                'odometer_reading': f.odometer_reading,
                'quantity_liters': float(f.quantity_liters),
                'total_amount_usd': float(f.total_amount_usd),
            }

            # Prepare previous fillup data if exists
            prev_data = None
            if previous:
                prev_data = {'odometer_reading': previous['odometer_reading']}

            # Calculate metrics
            metrics = calculate_metrics_for_fillup(current_data, prev_data)

            # Build fillup dictionary with all needed fields
            fillup_dict = {
                'id': f.id,
                'date': f.date,
                'vehicle_id': f.vehicle_id,
                'fuel_brand': f.fuel_brand,
                'fuel_grade': f.fuel_grade,
                'odometer_reading': f.odometer_reading,
                'quantity_liters': float(f.quantity_liters),
                'total_amount_usd': float(f.total_amount_usd),
                'distance_since_last': metrics['distance_since_last'],
                'unit_price': metrics['unit_price'],
                'consumption_metric': metrics['consumption_metric'],
                'cost_per_km': metrics['cost_per_km'],
            }

            fillup_dicts.append(fillup_dict)

            # Update previous fill-up tracker for this vehicle
            previous_fillup_by_vehicle[f.vehicle_id] = fillup_dict

        # Filter by date range using our calculation function
        filtered_fillups = filter_fillups_by_date_range(
            fillup_dicts,
            period=period,
            start_date=start_date,
            end_date=end_date
        )

        # If no fill-ups, return empty brands list
        if not filtered_fillups:
            return {
                'brands': [],
                'period': period,
                'vehicle_id': vehicle_id
            }

        # Aggregate by brand and grade
        brand_groups = aggregate_by_brand_and_grade(filtered_fillups)

        # Calculate statistics for each brand/grade
        brand_stats = []
        for group in brand_groups:
            brand_fillups = group['fillups']

            # Calculate average cost per liter
            avg_cost_per_liter = calculate_average_cost_per_liter_by_brand(brand_fillups)

            # Calculate average consumption (only for fill-ups with distance > 0)
            avg_consumption = calculate_average_consumption_by_brand(brand_fillups)

            # Calculate average cost per km (only for fill-ups with distance > 0)
            valid_cost_per_km = [
                f['cost_per_km']
                for f in brand_fillups
                if f.get('distance_since_last') is not None
                and f['distance_since_last'] > 0
                and f.get('cost_per_km') is not None
            ]
            avg_cost_per_km = (
                sum(valid_cost_per_km) / len(valid_cost_per_km)
                if valid_cost_per_km
                else None
            )

            brand_stats.append({
                'fuel_brand': group['fuel_brand'],
                'fuel_grade': group['fuel_grade'],
                'fillup_count': len(brand_fillups),
                'avg_cost_per_liter': avg_cost_per_liter,
                'avg_consumption_metric': avg_consumption,
                'avg_cost_per_km': avg_cost_per_km,
            })

        # Sort by fillup_count descending (most used brands first)
        brand_stats.sort(key=lambda x: x['fillup_count'], reverse=True)

        return {
            'brands': brand_stats,
            'period': period,
            'vehicle_id': vehicle_id
        }
