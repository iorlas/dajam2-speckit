/**
 * Unified Filter Panel Component
 *
 * Combines Period, Vehicle, and Unit System filters into a single organized panel
 * Provides consistent styling and responsive layout for all dashboard filters
 */

import React, { useState } from 'react';
import { usePreferences } from '../contexts/PreferencesContext';

const FilterPanel = ({
  // Period props
  selectedPeriod,
  onPeriodChange,
  // Vehicle props
  vehicles,
  selectedVehicleId,
  onVehicleChange,
  vehiclesLoading
}) => {
  const { isMetric, updateDistanceUnit, updateVolumeUnit } = usePreferences();
  const [showCustom, setShowCustom] = useState(false);
  const [customStart, setCustomStart] = useState('');
  const [customEnd, setCustomEnd] = useState('');

  const periods = [
    { value: 'last_30_days', label: 'Last 30 Days' },
    { value: 'last_90_days', label: 'Last 90 Days' },
    { value: 'year_to_date', label: 'Year to Date' },
    { value: 'custom', label: 'Custom Range' }
  ];

  const handlePeriodChange = (value) => {
    if (value === 'custom') {
      setShowCustom(true);
    } else {
      setShowCustom(false);
      onPeriodChange({ period: value });
    }
  };

  const handleCustomApply = () => {
    if (customStart && customEnd) {
      onPeriodChange({
        period: 'custom',
        startDate: customStart,
        endDate: customEnd
      });
      setShowCustom(false);
    }
  };

  const handleCustomCancel = () => {
    setShowCustom(false);
    setCustomStart('');
    setCustomEnd('');
  };

  const handleUnitChange = (e) => {
    const system = e.target.value;
    if (system === 'metric') {
      updateDistanceUnit('km');
      updateVolumeUnit('liters');
    } else if (system === 'imperial') {
      updateDistanceUnit('mi');
      updateVolumeUnit('gallons');
    }
  };

  if (vehiclesLoading) {
    return (
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <div className="animate-pulse">
          <div className="h-10 bg-gray-200 rounded mb-4"></div>
          <div className="h-10 bg-gray-200 rounded"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow p-6 mb-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Time Period Filter */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">
            Time Period
          </label>
          <div className="flex flex-wrap gap-2">
            {periods.map((period) => (
              <button
                key={period.value}
                onClick={() => handlePeriodChange(period.value)}
                className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  selectedPeriod === period.value
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {period.label}
              </button>
            ))}
          </div>
        </div>

        {/* Vehicle Filter */}
        <div>
          <label htmlFor="vehicle-filter" className="block text-sm font-medium text-gray-700 mb-3">
            Vehicle
          </label>
          <select
            id="vehicle-filter"
            value={selectedVehicleId || ''}
            onChange={(e) => onVehicleChange(e.target.value ? parseInt(e.target.value) : null)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
          >
            <option value="">All Vehicles</option>
            {vehicles && vehicles.map((vehicle) => (
              <option key={vehicle.id} value={vehicle.id}>
                {vehicle.name} - {vehicle.year} {vehicle.make} {vehicle.model}
              </option>
            ))}
          </select>
        </div>

        {/* Unit System Filter */}
        <div>
          <label htmlFor="unit-system-filter" className="block text-sm font-medium text-gray-700 mb-3">
            Unit System
          </label>
          <select
            id="unit-system-filter"
            value={isMetric() ? 'metric' : 'imperial'}
            onChange={handleUnitChange}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
          >
            <option value="metric">Metric (km, L, L/100km)</option>
            <option value="imperial">Imperial (mi, gal, MPG)</option>
          </select>
        </div>
      </div>

      {/* Custom Date Range Section */}
      {showCustom && (
        <div className="mt-6 p-4 bg-gray-50 rounded-lg border border-gray-200">
          <h4 className="text-sm font-medium text-gray-700 mb-3">
            Select Custom Date Range
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
            <div>
              <label className="block text-xs text-gray-600 mb-1">
                Start Date
              </label>
              <input
                type="date"
                value={customStart}
                onChange={(e) => setCustomStart(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-600 mb-1">
                End Date
              </label>
              <input
                type="date"
                value={customEnd}
                onChange={(e) => setCustomEnd(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
          <div className="flex gap-2">
            <button
              onClick={handleCustomApply}
              disabled={!customStart || !customEnd}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
            >
              Apply
            </button>
            <button
              onClick={handleCustomCancel}
              className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-300"
            >
              Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default FilterPanel;
