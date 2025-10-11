/**
 * Vehicle Filter Component
 *
 * T120: Allows users to filter statistics by specific vehicle
 * Shows "All Vehicles" option and list of user's vehicles
 */

import React from 'react';

const VehicleFilter = ({ vehicles, selectedVehicleId, onVehicleChange, loading }) => {
  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-4 mb-6">
        <div className="animate-pulse">
          <div className="h-10 bg-gray-200 rounded"></div>
        </div>
      </div>
    );
  }

  if (!vehicles || vehicles.length === 0) {
    return null; // Don't show filter if no vehicles
  }

  return (
    <div className="bg-white rounded-lg shadow p-4 mb-6">
      <div className="flex flex-wrap items-center gap-2">
        <label className="text-sm font-medium text-gray-700 mr-2">
          Vehicle:
        </label>
        <select
          value={selectedVehicleId || ''}
          onChange={(e) => onVehicleChange(e.target.value ? parseInt(e.target.value) : null)}
          className="flex-1 min-w-[200px] px-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
        >
          <option value="">All Vehicles</option>
          {vehicles.map((vehicle) => (
            <option key={vehicle.id} value={vehicle.id}>
              {vehicle.name} - {vehicle.year} {vehicle.make} {vehicle.model}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
};

export default VehicleFilter;
