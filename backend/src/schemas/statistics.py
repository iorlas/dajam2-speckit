"""
Pydantic schemas for statistics endpoints

T112: Schemas for dashboard statistics, summary data, and chart data points
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class DashboardSummary(BaseModel):
    """Summary statistics for the dashboard"""
    avg_consumption_metric: Optional[float] = Field(
        None,
        description="Average fuel consumption in L/100km (None if no data with metrics)"
    )
    avg_cost_per_liter: Optional[float] = Field(
        None,
        description="Average cost per liter in USD/L (None if no data)"
    )
    total_spend: float = Field(
        description="Total amount spent in USD"
    )
    total_distance: int = Field(
        description="Total distance traveled in km"
    )
    avg_distance_per_day: float = Field(
        description="Average distance traveled per day in km/day"
    )
    fillup_count: int = Field(
        description="Number of fill-ups in the period"
    )


class DashboardStatisticsResponse(BaseModel):
    """Response for dashboard statistics endpoint"""
    summary: Optional[DashboardSummary] = Field(
        description="Summary statistics (None if no data in period)"
    )
    period: str = Field(
        description="Period used for calculation (e.g., 'last_30_days')"
    )
    vehicle_id: Optional[int] = Field(
        None,
        description="Vehicle ID if filtered by vehicle"
    )


class ChartDataPoint(BaseModel):
    """Single data point for a chart"""
    date: datetime = Field(
        description="Date of the fill-up"
    )
    cost_per_liter: Optional[float] = Field(
        None,
        description="Cost per liter in USD/L for this fill-up"
    )
    consumption_metric: Optional[float] = Field(
        None,
        description="Consumption metric in L/100km for this fill-up (None if first fillup or zero distance)"
    )


class ChartDataResponse(BaseModel):
    """Response for chart time series endpoints"""
    data_points: List[ChartDataPoint] = Field(
        description="List of data points for the chart"
    )
    period: str = Field(
        description="Period used for filtering"
    )
    vehicle_id: Optional[int] = Field(
        None,
        description="Vehicle ID if filtered by vehicle"
    )


# ============================================================================
# Phase 7 (User Story 5) - Brand Comparison Schemas
# ============================================================================


class BrandStatistics(BaseModel):
    """T131: Statistics for a specific brand/grade combination"""
    fuel_brand: str = Field(
        description="Fuel brand name (normalized)"
    )
    fuel_grade: str = Field(
        description="Fuel grade (e.g., Regular, Premium, Diesel)"
    )
    fillup_count: int = Field(
        description="Number of fill-ups with this brand/grade"
    )
    avg_cost_per_liter: Optional[float] = Field(
        None,
        description="Average cost per liter in USD/L (None if no data)"
    )
    avg_consumption_metric: Optional[float] = Field(
        None,
        description="Average fuel consumption in L/100km (None if no fill-ups with distance > 0)"
    )
    avg_cost_per_km: Optional[float] = Field(
        None,
        description="Average cost per km in USD/km (None if no fill-ups with distance > 0)"
    )


class BrandComparisonResponse(BaseModel):
    """T131: Response for brand comparison endpoint"""
    brands: List[BrandStatistics] = Field(
        description="List of brand/grade combinations with statistics"
    )
    period: str = Field(
        description="Period used for filtering"
    )
    vehicle_id: Optional[int] = Field(
        None,
        description="Vehicle ID if filtered by vehicle"
    )
