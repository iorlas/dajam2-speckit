"""
Statistics API endpoints

T113: Implements dashboard statistics, cost chart, and consumption chart endpoints
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from src.db.session import get_db
from src.auth.dependencies import get_current_user
from src.models.user import User
from src.services.statistics import StatisticsService
from src.schemas.statistics import (
    DashboardStatisticsResponse,
    DashboardSummary,
    ChartDataResponse,
    BrandComparisonResponse,
    BrandStatistics
)

router = APIRouter(prefix="/statistics", tags=["statistics"])


@router.get("/dashboard", response_model=DashboardStatisticsResponse)
def get_dashboard_statistics(
    period: str = Query("last_30_days", description="Period: last_30_days, last_90_days, year_to_date, custom"),
    vehicle_id: Optional[int] = Query(None, description="Filter by specific vehicle"),
    start_date: Optional[str] = Query(None, description="Start date for custom period (ISO format)"),
    end_date: Optional[str] = Query(None, description="End date for custom period (ISO format)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get dashboard statistics for the current user.

    Calculates:
    - Average consumption metric (L/100km)
    - Average cost per liter (USD/L)
    - Total spend (USD)
    - Total distance (km)
    - Average distance per day (km/day)
    - Fill-up count

    Supports filtering by:
    - Period (last 30/90 days, year-to-date, custom)
    - Specific vehicle

    Returns None summary if no fill-ups exist in the period.
    """
    # Parse dates for custom period
    start_date_obj = None
    end_date_obj = None
    if period == "custom":
        if start_date:
            start_date_obj = datetime.fromisoformat(start_date)
        if end_date:
            end_date_obj = datetime.fromisoformat(end_date)

    # Get statistics from service
    stats_service = StatisticsService(db)
    result = stats_service.get_dashboard_statistics(
        user_id=current_user.id,
        period=period,
        vehicle_id=vehicle_id,
        start_date=start_date_obj,
        end_date=end_date_obj
    )

    # Convert summary to Pydantic model if it exists
    summary = None
    if result['summary'] is not None:
        summary = DashboardSummary(**result['summary'])

    return DashboardStatisticsResponse(
        summary=summary,
        period=result['period'],
        vehicle_id=result['vehicle_id']
    )


@router.get("/charts/cost", response_model=ChartDataResponse)
def get_cost_chart_data(
    period: str = Query("last_30_days", description="Period: last_30_days, last_90_days, year_to_date, custom"),
    vehicle_id: Optional[int] = Query(None, description="Filter by specific vehicle"),
    start_date: Optional[str] = Query(None, description="Start date for custom period (ISO format)"),
    end_date: Optional[str] = Query(None, description="End date for custom period (ISO format)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get cost per liter time series data for charts.

    Returns data points with:
    - Date of fill-up
    - Cost per liter (unit price)

    Useful for visualizing fuel price trends over time.
    """
    # Parse dates for custom period
    start_date_obj = None
    end_date_obj = None
    if period == "custom":
        if start_date:
            start_date_obj = datetime.fromisoformat(start_date)
        if end_date:
            end_date_obj = datetime.fromisoformat(end_date)

    # Get chart data from service
    stats_service = StatisticsService(db)
    result = stats_service.get_cost_chart_data(
        user_id=current_user.id,
        period=period,
        vehicle_id=vehicle_id,
        start_date=start_date_obj,
        end_date=end_date_obj
    )

    return ChartDataResponse(**result)


@router.get("/charts/consumption", response_model=ChartDataResponse)
def get_consumption_chart_data(
    period: str = Query("last_30_days", description="Period: last_30_days, last_90_days, year_to_date, custom"),
    vehicle_id: Optional[int] = Query(None, description="Filter by specific vehicle"),
    start_date: Optional[str] = Query(None, description="Start date for custom period (ISO format)"),
    end_date: Optional[str] = Query(None, description="End date for custom period (ISO format)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get consumption metric time series data for charts.

    Returns data points with:
    - Date of fill-up
    - Consumption metric (L/100km)

    Only includes fill-ups with valid consumption metrics
    (excludes first fill-up and zero-distance entries).

    Useful for visualizing fuel efficiency trends over time.
    """
    # Parse dates for custom period
    start_date_obj = None
    end_date_obj = None
    if period == "custom":
        if start_date:
            start_date_obj = datetime.fromisoformat(start_date)
        if end_date:
            end_date_obj = datetime.fromisoformat(end_date)

    # Get chart data from service
    stats_service = StatisticsService(db)
    result = stats_service.get_consumption_chart_data(
        user_id=current_user.id,
        period=period,
        vehicle_id=vehicle_id,
        start_date=start_date_obj,
        end_date=end_date_obj
    )

    return ChartDataResponse(**result)


# ============================================================================
# Phase 7 (User Story 5) - Brand Comparison Endpoint
# ============================================================================


@router.get("/brands", response_model=BrandComparisonResponse)
def get_brand_comparison(
    period: str = Query("last_30_days", description="Period: last_30_days, last_90_days, year_to_date, custom"),
    vehicle_id: Optional[int] = Query(None, description="Filter by specific vehicle"),
    start_date: Optional[str] = Query(None, description="Start date for custom period (ISO format)"),
    end_date: Optional[str] = Query(None, description="End date for custom period (ISO format)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    T132: Get brand/grade comparison statistics for the current user.

    Compares different fuel brands and grades based on:
    - Average cost per liter (USD/L)
    - Average fuel consumption (L/100km)
    - Average cost per km (USD/km)
    - Number of fill-ups with each brand/grade

    Results are sorted by fill-up count (most used brands first).

    Supports filtering by:
    - Period (last 30/90 days, year-to-date, custom)
    - Specific vehicle

    Returns empty brands list if no fill-ups exist in the period.

    Note:
    - Consumption averages only include fill-ups with distance > 0
    - Brand names are normalized (case-insensitive, whitespace trimmed)
    """
    # Parse dates for custom period
    start_date_obj = None
    end_date_obj = None
    if period == "custom":
        if start_date:
            start_date_obj = datetime.fromisoformat(start_date)
        if end_date:
            end_date_obj = datetime.fromisoformat(end_date)

    # Get brand comparison data from service
    stats_service = StatisticsService(db)
    result = stats_service.get_brand_comparison(
        user_id=current_user.id,
        period=period,
        vehicle_id=vehicle_id,
        start_date=start_date_obj,
        end_date=end_date_obj
    )

    # Convert brand statistics to Pydantic models
    brand_stats = [BrandStatistics(**brand) for brand in result['brands']]

    return BrandComparisonResponse(
        brands=brand_stats,
        period=result['period'],
        vehicle_id=result['vehicle_id']
    )
