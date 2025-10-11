/**
 * Preferences context provider for managing user unit preferences.
 *
 * This context provides:
 * - Distance unit preference (km or miles)
 * - Volume unit preference (liters or gallons)
 * - Functions to update preferences
 * - Local storage persistence
 */

import React, { createContext, useContext, useState, useEffect } from 'react';

// Create preferences context
const PreferencesContext = createContext(null);

/**
 * Hook to access preferences context.
 * Must be used within PreferencesProvider.
 *
 * @returns {Object} Preferences context value
 */
export const usePreferences = () => {
  const context = useContext(PreferencesContext);
  if (!context) {
    throw new Error('usePreferences must be used within PreferencesProvider');
  }
  return context;
};

/**
 * Preferences provider component.
 * Wrap your app with this to provide preferences context.
 */
export const PreferencesProvider = ({ children }) => {
  // Initialize preferences from localStorage or use defaults
  const [distanceUnit, setDistanceUnit] = useState(() => {
    return localStorage.getItem('distanceUnit') || 'km';
  });

  const [volumeUnit, setVolumeUnit] = useState(() => {
    return localStorage.getItem('volumeUnit') || 'liters';
  });

  /**
   * Update distance unit preference.
   * Saves to localStorage for persistence.
   *
   * @param {string} unit - 'km' or 'mi'
   */
  const updateDistanceUnit = (unit) => {
    if (unit !== 'km' && unit !== 'mi') {
      console.error('Invalid distance unit:', unit);
      return;
    }
    setDistanceUnit(unit);
    localStorage.setItem('distanceUnit', unit);

    // TODO: Sync with backend when user preferences endpoint is ready
    // await api.patch('/users/me', { preferred_distance_unit: unit });
  };

  /**
   * Update volume unit preference.
   * Saves to localStorage for persistence.
   *
   * @param {string} unit - 'liters' or 'gallons'
   */
  const updateVolumeUnit = (unit) => {
    if (unit !== 'liters' && unit !== 'gallons') {
      console.error('Invalid volume unit:', unit);
      return;
    }
    setVolumeUnit(unit);
    localStorage.setItem('volumeUnit', unit);

    // TODO: Sync with backend when user preferences endpoint is ready
    // await api.patch('/users/me', { preferred_volume_unit: unit });
  };

  /**
   * Get efficiency unit based on distance and volume units.
   * - Metric: L/100km
   * - Imperial: MPG (miles per gallon)
   *
   * @returns {string} Efficiency unit label
   */
  const getEfficiencyUnit = () => {
    if (distanceUnit === 'km' && volumeUnit === 'liters') {
      return 'L/100km';
    } else if (distanceUnit === 'mi' && volumeUnit === 'gallons') {
      return 'MPG';
    } else {
      // Mixed units - show metric by default
      return 'L/100km';
    }
  };

  /**
   * Get unit price unit based on volume preference.
   *
   * @returns {string} Unit price label (e.g., '$/L' or '$/gal')
   */
  const getUnitPriceLabel = () => {
    return volumeUnit === 'liters' ? '$/L' : '$/gal';
  };

  /**
   * Get cost per distance unit based on distance preference.
   *
   * @returns {string} Cost per distance label (e.g., '$/km' or '$/mi')
   */
  const getCostPerDistanceLabel = () => {
    return distanceUnit === 'km' ? '$/km' : '$/mi';
  };

  /**
   * Check if user is using metric units.
   *
   * @returns {boolean} True if using metric (km + liters)
   */
  const isMetric = () => {
    return distanceUnit === 'km' && volumeUnit === 'liters';
  };

  /**
   * Check if user is using imperial units.
   *
   * @returns {boolean} True if using imperial (miles + gallons)
   */
  const isImperial = () => {
    return distanceUnit === 'mi' && volumeUnit === 'gallons';
  };

  const value = {
    distanceUnit,
    volumeUnit,
    updateDistanceUnit,
    updateVolumeUnit,
    getEfficiencyUnit,
    getUnitPriceLabel,
    getCostPerDistanceLabel,
    isMetric,
    isImperial,
  };

  return (
    <PreferencesContext.Provider value={value}>
      {children}
    </PreferencesContext.Provider>
  );
};

export default PreferencesContext;
