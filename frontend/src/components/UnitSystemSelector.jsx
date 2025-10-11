/**
 * Unit System Selector Component
 *
 * Allows users to switch between metric and imperial unit systems
 * Matches the style of other filter components (VehicleFilter, PeriodSelector)
 */

import React from 'react';
import { usePreferences } from '../contexts/PreferencesContext';

const UnitSystemSelector = () => {
  const { isMetric, updateDistanceUnit, updateVolumeUnit } = usePreferences();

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

  return (
    <div className="bg-white rounded-lg shadow p-4 mb-6">
      <div className="flex flex-wrap items-center gap-2">
        <label className="text-sm font-medium text-gray-700 mr-2">
          Unit System:
        </label>
        <select
          value={isMetric() ? 'metric' : 'imperial'}
          onChange={handleUnitChange}
          className="flex-1 min-w-[200px] px-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
        >
          <option value="metric">Metric (km, L, L/100km)</option>
          <option value="imperial">Imperial (mi, gal, MPG)</option>
        </select>
      </div>
    </div>
  );
};

export default UnitSystemSelector;
