/**
 * Brand Comparison Table Component
 *
 * T134: Displays brand/grade statistics in a sortable table
 * Shows average costs, consumption, and number of fill-ups per brand/grade
 */

import React, { useState } from 'react';

const BrandTable = ({ brands, loading }) => {
  const [sortColumn, setSortColumn] = useState('fillup_count');
  const [sortDirection, setSortDirection] = useState('desc');

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <div className="animate-pulse p-8">
          <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="space-y-3">
            <div className="h-10 bg-gray-200 rounded"></div>
            <div className="h-10 bg-gray-200 rounded"></div>
            <div className="h-10 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>
    );
  }

  if (!brands || brands.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow p-8 text-center">
        <p className="text-gray-600">No brand data available for the selected period.</p>
        <p className="text-sm text-gray-500 mt-2">Add more fill-ups to see brand comparisons.</p>
      </div>
    );
  }

  const handleSort = (column) => {
    if (sortColumn === column) {
      // Toggle direction if same column
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      // New column - default to descending
      setSortColumn(column);
      setSortDirection('desc');
    }
  };

  const sortedBrands = [...brands].sort((a, b) => {
    const aValue = a[sortColumn] ?? -Infinity;
    const bValue = b[sortColumn] ?? -Infinity;

    if (sortDirection === 'asc') {
      return aValue > bValue ? 1 : -1;
    } else {
      return aValue < bValue ? 1 : -1;
    }
  });

  const SortIcon = ({ column }) => {
    if (sortColumn !== column) {
      return (
        <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16V4m0 0L3 8m4-4l4 4m6 0v12m0 0l4-4m-4 4l-4-4" />
        </svg>
      );
    }

    return sortDirection === 'asc' ? (
      <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 15l7-7 7 7" />
      </svg>
    ) : (
      <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
      </svg>
    );
  };

  const formatCurrency = (value) => {
    if (value === null || value === undefined) return '—';
    return `$${value.toFixed(2)}`;
  };

  const formatConsumption = (value) => {
    if (value === null || value === undefined) return '—';
    return `${value.toFixed(1)} L/100km`;
  };

  return (
    <div className="bg-white rounded-lg shadow overflow-hidden">
      {/* Desktop table view */}
      <div className="hidden md:block overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th
                scope="col"
                className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                onClick={() => handleSort('fuel_brand')}
              >
                <div className="flex items-center space-x-1">
                  <span>Brand</span>
                  <SortIcon column="fuel_brand" />
                </div>
              </th>
              <th
                scope="col"
                className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                onClick={() => handleSort('fuel_grade')}
              >
                <div className="flex items-center space-x-1">
                  <span>Grade</span>
                  <SortIcon column="fuel_grade" />
                </div>
              </th>
              <th
                scope="col"
                className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                onClick={() => handleSort('fillup_count')}
              >
                <div className="flex items-center justify-end space-x-1">
                  <span>Fill-ups</span>
                  <SortIcon column="fillup_count" />
                </div>
              </th>
              <th
                scope="col"
                className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                onClick={() => handleSort('avg_cost_per_liter')}
              >
                <div className="flex items-center justify-end space-x-1">
                  <span>Avg Price/L</span>
                  <SortIcon column="avg_cost_per_liter" />
                </div>
              </th>
              <th
                scope="col"
                className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                onClick={() => handleSort('avg_consumption_metric')}
              >
                <div className="flex items-center justify-end space-x-1">
                  <span>Avg Consumption</span>
                  <SortIcon column="avg_consumption_metric" />
                </div>
              </th>
              <th
                scope="col"
                className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                onClick={() => handleSort('avg_cost_per_km')}
              >
                <div className="flex items-center justify-end space-x-1">
                  <span>Avg Cost/km</span>
                  <SortIcon column="avg_cost_per_km" />
                </div>
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {sortedBrands.map((brand, index) => (
              <tr key={`${brand.fuel_brand}-${brand.fuel_grade}-${index}`} className="hover:bg-gray-50">
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  {brand.fuel_brand}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700">
                  {brand.fuel_grade}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700 text-right">
                  {brand.fillup_count}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700 text-right">
                  {formatCurrency(brand.avg_cost_per_liter)}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700 text-right">
                  {formatConsumption(brand.avg_consumption_metric)}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700 text-right">
                  {formatCurrency(brand.avg_cost_per_km)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Mobile card view */}
      <div className="md:hidden divide-y divide-gray-200">
        {sortedBrands.map((brand, index) => (
          <div key={`${brand.fuel_brand}-${brand.fuel_grade}-${index}`} className="p-4">
            <div className="flex justify-between items-start mb-3">
              <div>
                <h3 className="text-lg font-semibold text-gray-900">{brand.fuel_brand}</h3>
                <p className="text-sm text-gray-600">{brand.fuel_grade}</p>
              </div>
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                {brand.fillup_count} fill-ups
              </span>
            </div>
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div>
                <span className="text-gray-500 block">Avg Price/L</span>
                <span className="font-medium text-gray-900">{formatCurrency(brand.avg_cost_per_liter)}</span>
              </div>
              <div>
                <span className="text-gray-500 block">Avg Cost/km</span>
                <span className="font-medium text-gray-900">{formatCurrency(brand.avg_cost_per_km)}</span>
              </div>
              <div className="col-span-2">
                <span className="text-gray-500 block">Avg Consumption</span>
                <span className="font-medium text-gray-900">{formatConsumption(brand.avg_consumption_metric)}</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default BrandTable;
