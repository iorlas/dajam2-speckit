/**
 * MetricsCard Component
 *
 * Displays calculated metrics for a fill-up entry.
 * Phase 5 (User Story 3) - T096
 *
 * Shows:
 * - Distance since last fill-up (km)
 * - Fuel consumption (L/100km)
 * - Unit price (USD/L)
 * - Cost per km (USD/km)
 *
 * Handles first fill-up case (no metrics available).
 */

import React from 'react';
import PropTypes from 'prop-types';

const MetricsCard = ({ metrics, isFirstFillup = false }) => {
  // If first fill-up, show placeholder message
  if (isFirstFillup || (!metrics.distance_since_last && metrics.distance_since_last !== 0)) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
        <p className="text-sm text-gray-600 italic">
          First fill-up - metrics will be available after your next fill-up
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4 space-y-3">
      <h3 className="text-lg font-semibold text-gray-900 mb-3">
        Calculated Metrics
      </h3>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {/* Distance Since Last */}
        <div className="flex flex-col">
          <span className="text-xs text-gray-500 uppercase tracking-wide">
            Distance Traveled
          </span>
          <span className="text-2xl font-bold text-gray-900">
            {metrics.distance_since_last?.toLocaleString() || '—'}
          </span>
          <span className="text-sm text-gray-600">km</span>
        </div>

        {/* Fuel Consumption */}
        <div className="flex flex-col">
          <span className="text-xs text-gray-500 uppercase tracking-wide flex items-center gap-1">
            Fuel Consumption
            <Tooltip text="Lower is better - less fuel per 100 km" />
          </span>
          <span className="text-2xl font-bold text-gray-900">
            {metrics.consumption_metric?.toFixed(2) || '—'}
          </span>
          <span className="text-sm text-gray-600">L/100km</span>
        </div>

        {/* Unit Price */}
        <div className="flex flex-col">
          <span className="text-xs text-gray-500 uppercase tracking-wide">
            Price Per Liter
          </span>
          <span className="text-2xl font-bold text-gray-900">
            ${metrics.unit_price?.toFixed(2) || '—'}
          </span>
          <span className="text-sm text-gray-600">USD/L</span>
        </div>

        {/* Cost Per Km */}
        <div className="flex flex-col">
          <span className="text-xs text-gray-500 uppercase tracking-wide flex items-center gap-1">
            Cost Per Km
            <Tooltip text="Total cost divided by distance traveled" />
          </span>
          <span className="text-2xl font-bold text-gray-900">
            ${metrics.cost_per_km?.toFixed(2) || '—'}
          </span>
          <span className="text-sm text-gray-600">USD/km</span>
        </div>
      </div>
    </div>
  );
};

/**
 * Simple tooltip component for metric explanations (T099)
 */
const Tooltip = ({ text }) => {
  return (
    <div className="relative inline-block group">
      <svg
        className="w-4 h-4 text-gray-400 cursor-help"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
        />
      </svg>
      <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 px-3 py-2 bg-gray-900 text-white text-xs rounded-lg opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-opacity duration-200 whitespace-nowrap z-10">
        {text}
        <div className="absolute top-full left-1/2 transform -translate-x-1/2 -mt-1">
          <div className="border-4 border-transparent border-t-gray-900"></div>
        </div>
      </div>
    </div>
  );
};

MetricsCard.propTypes = {
  metrics: PropTypes.shape({
    distance_since_last: PropTypes.number,
    unit_price: PropTypes.number,
    consumption_metric: PropTypes.number,
    cost_per_km: PropTypes.number,
  }),
  isFirstFillup: PropTypes.bool,
};

Tooltip.propTypes = {
  text: PropTypes.string.isRequired,
};

export default MetricsCard;
