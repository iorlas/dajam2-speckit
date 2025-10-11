/**
 * Consumption Chart Component
 *
 * T118: Displays consumption metric (L/100km or MPG) over time using Recharts
 * Shows fuel efficiency trends across fill-ups
 * Uses PreferencesContext to display units according to user preferences.
 */

import React from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine
} from 'recharts';
import { usePreferences } from '../../contexts/PreferencesContext';
import { litersPer100kmToMpg } from '../../utils/conversions';

const ConsumptionChart = ({ dataPoints, loading }) => {
  const { distanceUnit, volumeUnit, getEfficiencyUnit, isImperial } = usePreferences();
  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="animate-pulse">
          <div className="h-6 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="h-64 bg-gray-100 rounded"></div>
        </div>
      </div>
    );
  }

  if (!dataPoints || dataPoints.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">
          Fuel Consumption Trend
        </h3>
        <div className="h-64 flex items-center justify-center text-gray-500">
          No consumption data available. Need at least 2 fill-ups to calculate consumption.
        </div>
      </div>
    );
  }

  // Transform data for Recharts
  const chartData = dataPoints.map((point) => {
    let consumptionValue = null;
    if (point.consumption_metric) {
      // Convert to imperial (MPG) if needed
      consumptionValue = isImperial()
        ? litersPer100kmToMpg(point.consumption_metric)
        : point.consumption_metric;
    }

    return {
      date: new Date(point.date).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric'
      }),
      consumption: consumptionValue ? parseFloat(consumptionValue.toFixed(2)) : null,
      fullDate: new Date(point.date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    };
  });

  // Calculate average for reference line
  const validConsumptions = chartData
    .filter(d => d.consumption !== null)
    .map(d => d.consumption);
  const avgConsumption = validConsumptions.length > 0
    ? (validConsumptions.reduce((sum, val) => sum + val, 0) / validConsumptions.length).toFixed(2)
    : null;

  const efficiencyUnit = getEfficiencyUnit();

  // Custom tooltip
  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const efficiencyTip = isImperial()
        ? 'Higher is more efficient'
        : 'Lower is more efficient';

      return (
        <div className="bg-white border border-gray-300 rounded-lg shadow-lg p-3">
          <p className="text-sm font-medium text-gray-800 mb-1">
            {payload[0].payload.fullDate}
          </p>
          <p className="text-sm text-blue-600 font-semibold">
            {payload[0].value} {efficiencyUnit}
          </p>
          <p className="text-xs text-gray-500 mt-1">
            {efficiencyTip}
          </p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-800">
          Fuel Consumption Trend
        </h3>
        {avgConsumption && (
          <div className="text-sm text-gray-600">
            Average: <span className="font-semibold text-blue-600">{avgConsumption} {efficiencyUnit}</span>
          </div>
        )}
      </div>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
          <XAxis
            dataKey="date"
            tick={{ fontSize: 12 }}
            stroke="#6b7280"
          />
          <YAxis
            tick={{ fontSize: 12 }}
            stroke="#6b7280"
            tickFormatter={(value) => `${value}`}
            label={{ value: efficiencyUnit, angle: -90, position: 'insideLeft', style: { fontSize: 12 } }}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend
            wrapperStyle={{ fontSize: '14px' }}
            iconType="line"
          />
          {avgConsumption && (
            <ReferenceLine
              y={avgConsumption}
              stroke="#9ca3af"
              strokeDasharray="5 5"
              label={{
                value: 'Average',
                position: 'right',
                fill: '#6b7280',
                fontSize: 12
              }}
            />
          )}
          <Line
            type="monotone"
            dataKey="consumption"
            name={`Consumption (${efficiencyUnit})`}
            stroke="#3b82f6"
            strokeWidth={2}
            dot={{ fill: '#3b82f6', r: 4 }}
            activeDot={{ r: 6 }}
          />
        </LineChart>
      </ResponsiveContainer>
      <p className="text-xs text-gray-500 mt-2 text-center">
        💡 Tip: {isImperial() ? 'Higher' : 'Lower'} values indicate better fuel efficiency
      </p>
    </div>
  );
};

export default ConsumptionChart;
