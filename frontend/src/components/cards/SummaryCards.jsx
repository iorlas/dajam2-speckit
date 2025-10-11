/**
 * Dashboard Summary Cards Component
 *
 * T116: Displays summary statistics cards for:
 * - Average consumption
 * - Average cost per liter
 * - Total spend
 * - Total distance
 *
 * Shows empty state when no data is available.
 */

import React from 'react';

const SummaryCards = ({ summary, loading }) => {
  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="bg-white rounded-lg shadow p-6 animate-pulse">
            <div className="h-4 bg-gray-200 rounded w-3/4 mb-4"></div>
            <div className="h-8 bg-gray-200 rounded w-1/2"></div>
          </div>
        ))}
      </div>
    );
  }

  // Empty state - no data
  if (!summary) {
    return (
      <div className="bg-white rounded-lg shadow p-6 mb-6 text-center">
        <p className="text-gray-500">
          No data available for the selected period. Add some fill-ups to see statistics.
        </p>
      </div>
    );
  }

  const cards = [
    {
      title: 'Average Consumption',
      value: summary.avg_consumption_metric
        ? `${summary.avg_consumption_metric.toFixed(2)} L/100km`
        : 'N/A',
      description: 'Lower is better',
      icon: '⛽',
      color: 'text-blue-600',
      bgColor: 'bg-blue-50'
    },
    {
      title: 'Average Cost/Liter',
      value: summary.avg_cost_per_liter
        ? `$${summary.avg_cost_per_liter.toFixed(2)}/L`
        : 'N/A',
      description: 'Average fuel price',
      icon: '💵',
      color: 'text-green-600',
      bgColor: 'bg-green-50'
    },
    {
      title: 'Total Spend',
      value: `$${summary.total_spend.toFixed(2)}`,
      description: `${summary.fillup_count} fill-ups`,
      icon: '💰',
      color: 'text-purple-600',
      bgColor: 'bg-purple-50'
    },
    {
      title: 'Total Distance',
      value: `${summary.total_distance.toLocaleString()} km`,
      description: `${summary.avg_distance_per_day.toFixed(1)} km/day`,
      icon: '🚗',
      color: 'text-orange-600',
      bgColor: 'bg-orange-50'
    }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
      {cards.map((card, index) => (
        <div
          key={index}
          className="bg-white rounded-lg shadow hover:shadow-lg transition-shadow p-6"
        >
          <div className="flex items-start justify-between mb-4">
            <div className="flex-1">
              <h3 className="text-sm font-medium text-gray-600 mb-1">
                {card.title}
              </h3>
              <p className={`text-2xl font-bold ${card.color}`}>
                {card.value}
              </p>
            </div>
            <div className={`text-3xl ${card.bgColor} rounded-lg p-3`}>
              {card.icon}
            </div>
          </div>
          <p className="text-xs text-gray-500">{card.description}</p>
        </div>
      ))}
    </div>
  );
};

export default SummaryCards;
