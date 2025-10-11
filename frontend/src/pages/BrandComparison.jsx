/**
 * Brand Comparison Page
 *
 * T133 & T135: Display fuel brand and grade comparison statistics
 * Allows users to compare average costs and consumption across different brands
 */

import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import Layout from '../components/layout/Layout';
import BrandTable from '../components/tables/BrandTable';
import PeriodSelector from '../components/PeriodSelector';
import VehicleFilter from '../components/VehicleFilter';
import EmptyState from '../components/EmptyState';
import * as vehicleService from '../services/vehicles';
import api from '../services/api';

export function BrandComparison() {
  const { user } = useAuth();

  // State for vehicles
  const [vehicles, setVehicles] = useState([]);
  const [vehiclesLoading, setVehiclesLoading] = useState(true);

  // State for brand comparison data
  const [brandData, setBrandData] = useState([]);
  const [dataLoading, setDataLoading] = useState(false);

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
   * Load brand comparison data when vehicles are first loaded
   */
  useEffect(() => {
    if (vehicles.length > 0 && !vehiclesLoading) {
      loadBrandComparison();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [vehicles.length, vehiclesLoading]);

  /**
   * Load brand comparison data whenever filters change
   */
  useEffect(() => {
    if (vehicles.length > 0) {
      loadBrandComparison();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedPeriod, selectedVehicleId, customDateRange]);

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

  const loadBrandComparison = async () => {
    try {
      setDataLoading(true);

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

      console.log('[BrandComparison] Loading with params:', {
        period: selectedPeriod,
        vehicleId: selectedVehicleId,
        customDateRange
      });

      // Load brand comparison data
      const response = await api.get(`/statistics/brands?${params.toString()}`);
      console.log('[BrandComparison] Received data:', response.data);
      setBrandData(response.data.brands);
    } catch (err) {
      console.error('Failed to load brand comparison:', err);
      setBrandData([]);
    } finally {
      setDataLoading(false);
    }
  };

  const handlePeriodChange = ({ period, startDate, endDate }) => {
    console.log('[BrandComparison] Period changed:', { period, startDate, endDate });
    setSelectedPeriod(period);
    if (period === 'custom') {
      setCustomDateRange({ startDate, endDate });
    } else {
      setCustomDateRange(null);
    }
  };

  const handleVehicleChange = (vehicleId) => {
    console.log('[BrandComparison] Vehicle changed:', vehicleId);
    setSelectedVehicleId(vehicleId);
  };

  // Loading state
  if (vehiclesLoading) {
    return (
      <Layout>
        <div className="flex items-center justify-center min-h-[50vh]">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <p className="text-gray-600">Loading brand comparison...</p>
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
          <h1 className="text-3xl font-bold text-gray-900">Brand Comparison</h1>
          <p className="mt-2 text-sm text-gray-600">
            Compare fuel brands and grades to find the best value and efficiency
          </p>
        </div>

        {/* Empty state - no vehicles */}
        {vehicles.length === 0 && (
          <EmptyState
            icon="🚗"
            title="No vehicles yet"
            message="Add a vehicle and record some fill-ups to start comparing fuel brands."
            actionText="Add Your First Vehicle"
            actionLink="/vehicles"
          />
        )}

        {/* Brand comparison content */}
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

            {/* Info card */}
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
              <div className="flex">
                <div className="flex-shrink-0">
                  <svg
                    className="h-5 w-5 text-blue-600"
                    fill="currentColor"
                    viewBox="0 0 20 20"
                  >
                    <path
                      fillRule="evenodd"
                      d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
                      clipRule="evenodd"
                    />
                  </svg>
                </div>
                <div className="ml-3 flex-1">
                  <h3 className="text-sm font-medium text-blue-800">
                    How to interpret this data
                  </h3>
                  <div className="mt-2 text-sm text-blue-700">
                    <ul className="list-disc pl-5 space-y-1">
                      <li>
                        <strong>Avg Price/L:</strong> Lower is better for saving money at the pump
                      </li>
                      <li>
                        <strong>Avg Consumption:</strong> Lower L/100km means better fuel efficiency
                      </li>
                      <li>
                        <strong>Avg Cost/km:</strong> Overall driving cost per kilometer traveled
                      </li>
                      <li>
                        <strong>Fill-ups:</strong> More data points provide more reliable averages
                      </li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>

            {/* Brand comparison table */}
            {!dataLoading && brandData.length === 0 ? (
              <EmptyState
                icon="⛽"
                title="No brand data"
                message="Record fill-ups with different fuel brands to see comparison statistics."
                actionText="Add Fill-Up"
                actionLink="/fillups/add"
              />
            ) : (
              <BrandTable brands={brandData} loading={dataLoading} />
            )}

            {/* Additional insights */}
            {brandData.length > 0 && !dataLoading && (
              <div className="mt-6 bg-white rounded-lg shadow p-6">
                <h2 className="text-lg font-semibold text-gray-800 mb-3">
                  Tips for Using Brand Comparison
                </h2>
                <div className="space-y-2 text-sm text-gray-600">
                  <p>
                    • <strong>Sample size matters:</strong> Brands with more fill-ups provide more reliable statistics
                  </p>
                  <p>
                    • <strong>Consider both price and efficiency:</strong> The cheapest fuel isn't always the best value if it reduces efficiency
                  </p>
                  <p>
                    • <strong>Track seasonal variations:</strong> Use the period filter to compare brands across different seasons
                  </p>
                  <p>
                    • <strong>Premium vs Regular:</strong> Compare if premium fuel provides better efficiency that justifies the higher cost
                  </p>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </Layout>
  );
}

export default BrandComparison;
