/**
 * Dashboard page component.
 *
 * T121 & T123: Fully implemented dashboard with statistics API integration
 * Shows fuel consumption statistics, trends, and analytics with:
 * - Summary cards for key metrics
 * - Cost and consumption charts
 * - Period and vehicle filtering
 * - Empty states for no data scenarios
 */

import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import Layout from '../components/layout/Layout';
import SummaryCards from '../components/cards/SummaryCards';
import CostChart from '../components/charts/CostChart';
import ConsumptionChart from '../components/charts/ConsumptionChart';
import PeriodSelector from '../components/PeriodSelector';
import VehicleFilter from '../components/VehicleFilter';
import EmptyState from '../components/EmptyState';
import * as vehicleService from '../services/vehicles';
import api from '../services/api';

export function Dashboard() {
  const { user } = useAuth();

  // State for vehicles
  const [vehicles, setVehicles] = useState([]);
  const [vehiclesLoading, setVehiclesLoading] = useState(true);

  // State for statistics
  const [statistics, setStatistics] = useState(null);
  const [costChartData, setCostChartData] = useState([]);
  const [consumptionChartData, setConsumptionChartData] = useState([]);
  const [statsLoading, setStatsLoading] = useState(false);

  // State for filters
  const [selectedPeriod, setSelectedPeriod] = useState('last_30_days');
  const [selectedVehicleId, setSelectedVehicleId] = useState(null);
  const [customDateRange, setCustomDateRange] = useState(null);

  /**
   * Load vehicles on mount
   */
  useEffect(() => {
    loadVehicles();
  }, []);

  /**
   * Load statistics whenever filters change
   */
  useEffect(() => {
    if (vehicles.length > 0) {
      loadStatistics();
    }
  }, [selectedPeriod, selectedVehicleId, customDateRange, vehicles]);

  const loadVehicles = async () => {
    try {
      setVehiclesLoading(true);
      const data = await vehicleService.listVehicles();
      setVehicles(data);
    } catch (err) {
      console.error('Failed to load vehicles:', err);
    } finally {
      setVehiclesLoading(false);
    }
  };

  const loadStatistics = async () => {
    try {
      setStatsLoading(true);

      // Build query parameters
      const params = new URLSearchParams();
      params.append('period', selectedPeriod);
      if (selectedVehicleId) {
        params.append('vehicle_id', selectedVehicleId);
      }
      if (selectedPeriod === 'custom' && customDateRange) {
        params.append('start_date', customDateRange.startDate);
        params.append('end_date', customDateRange.endDate);
      }

      // Load dashboard statistics, cost chart, and consumption chart in parallel
      const [statsResponse, costResponse, consumptionResponse] = await Promise.all([
        api.get(`/statistics/dashboard?${params.toString()}`),
        api.get(`/statistics/charts/cost?${params.toString()}`),
        api.get(`/statistics/charts/consumption?${params.toString()}`)
      ]);

      setStatistics(statsResponse.data);
      setCostChartData(costResponse.data.data_points);
      setConsumptionChartData(consumptionResponse.data.data_points);
    } catch (err) {
      console.error('Failed to load statistics:', err);
      setStatistics(null);
      setCostChartData([]);
      setConsumptionChartData([]);
    } finally {
      setStatsLoading(false);
    }
  };

  const handlePeriodChange = ({ period, startDate, endDate }) => {
    setSelectedPeriod(period);
    if (period === 'custom') {
      setCustomDateRange({ startDate, endDate });
    } else {
      setCustomDateRange(null);
    }
  };

  const handleVehicleChange = (vehicleId) => {
    setSelectedVehicleId(vehicleId);
  };

  // Loading state
  if (vehiclesLoading) {
    return (
      <Layout>
        <div className="flex items-center justify-center min-h-[50vh]">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <p className="text-gray-600">Loading dashboard...</p>
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div>
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="mt-2 text-sm text-gray-600">
            Track your fuel consumption and spending patterns
          </p>
        </div>

        {/* Empty state - no vehicles */}
        {vehicles.length === 0 && (
          <EmptyState
            icon="🚗"
            title="No vehicles yet"
            message="Get started by adding your first vehicle to begin tracking your fuel consumption."
            actionText="Add Your First Vehicle"
            actionLink="/vehicles"
          />
        )}

        {/* Dashboard content */}
        {vehicles.length > 0 && (
          <>
            {/* Filters */}
            <PeriodSelector
              selectedPeriod={selectedPeriod}
              onPeriodChange={handlePeriodChange}
            />

            <VehicleFilter
              vehicles={vehicles}
              selectedVehicleId={selectedVehicleId}
              onVehicleChange={handleVehicleChange}
              loading={false}
            />

            {/* Summary Cards */}
            <SummaryCards
              summary={statistics?.summary}
              loading={statsLoading}
            />

            {/* Empty state - no fill-ups */}
            {!statsLoading && !statistics?.summary && (
              <EmptyState
                icon="⛽"
                title="No fill-up data"
                message="Start tracking your fuel consumption by adding your first fill-up record."
                actionText="Add Fill-Up"
                actionLink="/fillups/add"
              />
            )}

            {/* Charts - only show if we have data */}
            {statistics?.summary && (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
                <CostChart
                  dataPoints={costChartData}
                  loading={statsLoading}
                />
                <ConsumptionChart
                  dataPoints={consumptionChartData}
                  loading={statsLoading}
                />
              </div>
            )}

            {/* Quick actions */}
            {statistics?.summary && (
              <div className="bg-white rounded-lg shadow p-6">
                <h2 className="text-lg font-semibold text-gray-800 mb-4">
                  Quick Actions
                </h2>
                <div className="flex flex-wrap gap-3">
                  <Link
                    to="/fillups/add"
                    className="inline-flex items-center px-4 py-2 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 transition-colors"
                  >
                    <svg
                      className="w-5 h-5 mr-2"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M12 4v16m8-8H4"
                      />
                    </svg>
                    Add Fill-Up
                  </Link>
                  <Link
                    to="/history"
                    className="inline-flex items-center px-4 py-2 bg-gray-100 text-gray-700 font-medium rounded-lg hover:bg-gray-200 transition-colors"
                  >
                    <svg
                      className="w-5 h-5 mr-2"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
                      />
                    </svg>
                    View History
                  </Link>
                  <Link
                    to="/vehicles"
                    className="inline-flex items-center px-4 py-2 bg-gray-100 text-gray-700 font-medium rounded-lg hover:bg-gray-200 transition-colors"
                  >
                    <svg
                      className="w-5 h-5 mr-2"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M8 7v8a2 2 0 002 2h6M8 7V5a2 2 0 012-2h4.586a1 1 0 01.707.293l4.414 4.414a1 1 0 01.293.707V15a2 2 0 01-2 2h-2M8 7H6a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2v-2"
                      />
                    </svg>
                    Manage Vehicles
                  </Link>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </Layout>
  );
}

export default Dashboard;
