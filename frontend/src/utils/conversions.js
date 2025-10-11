/**
 * Unit conversion utilities for display formatting.
 * Matches backend conversion logic in backend/src/utils/conversions.py
 */

// Conversion constants (same as backend)
const KM_PER_MILE = 1.60934;
const LITERS_PER_GALLON = 3.78541;
const MPG_L100KM_FACTOR = 235.214;

/**
 * Convert kilometers to miles.
 * @param {number} kilometers - Distance in kilometers
 * @returns {number} Distance in miles
 */
export const kmToMiles = (kilometers) => {
  return kilometers / KM_PER_MILE;
};

/**
 * Convert miles to kilometers.
 * @param {number} miles - Distance in miles
 * @returns {number} Distance in kilometers
 */
export const milesToKm = (miles) => {
  return miles * KM_PER_MILE;
};

/**
 * Convert liters to US gallons.
 * @param {number} liters - Volume in liters
 * @returns {number} Volume in US gallons
 */
export const litersToGallons = (liters) => {
  return liters / LITERS_PER_GALLON;
};

/**
 * Convert US gallons to liters.
 * @param {number} gallons - Volume in US gallons
 * @returns {number} Volume in liters
 */
export const gallonsToLiters = (gallons) => {
  return gallons * LITERS_PER_GALLON;
};

/**
 * Convert fuel efficiency from L/100km to MPG (US).
 * @param {number} litersPer100km - Fuel consumption in liters per 100 kilometers
 * @returns {number} Fuel efficiency in miles per gallon
 */
export const litersPer100kmToMpg = (litersPer100km) => {
  if (litersPer100km <= 0) {
    throw new Error('L/100km must be positive');
  }
  return MPG_L100KM_FACTOR / litersPer100km;
};

/**
 * Convert fuel efficiency from MPG (US) to L/100km.
 * @param {number} mpg - Fuel efficiency in miles per gallon
 * @returns {number} Fuel consumption in liters per 100 kilometers
 */
export const mpgToLitersPer100km = (mpg) => {
  if (mpg <= 0) {
    throw new Error('MPG must be positive');
  }
  return MPG_L100KM_FACTOR / mpg;
};

/**
 * Convert cost per kilometer to cost per mile.
 * @param {number} costPerKm - Cost per kilometer
 * @returns {number} Cost per mile
 */
export const costPerKmToCostPerMile = (costPerKm) => {
  return costPerKm * KM_PER_MILE;
};

/**
 * Convert cost per mile to cost per kilometer.
 * @param {number} costPerMile - Cost per mile
 * @returns {number} Cost per kilometer
 */
export const costPerMileToCostPerKm = (costPerMile) => {
  return costPerMile / KM_PER_MILE;
};

/**
 * Format distance value with user preferences.
 * @param {number} kilometers - Distance in kilometers (canonical storage)
 * @param {string} preferredUnit - 'km' or 'mi'
 * @param {number} [decimals=0] - Number of decimal places
 * @returns {string} Formatted distance with unit
 */
export const formatDistance = (kilometers, preferredUnit = 'km', decimals = 0) => {
  if (kilometers == null) return 'N/A';

  if (preferredUnit === 'mi') {
    const miles = kmToMiles(kilometers);
    return `${miles.toFixed(decimals)} mi`;
  }
  return `${kilometers.toFixed(decimals)} km`;
};

/**
 * Format volume value with user preferences.
 * @param {number} liters - Volume in liters (canonical storage)
 * @param {string} preferredUnit - 'liters' or 'gallons'
 * @param {number} [decimals=2] - Number of decimal places
 * @returns {string} Formatted volume with unit
 */
export const formatVolume = (liters, preferredUnit = 'liters', decimals = 2) => {
  if (liters == null) return 'N/A';

  if (preferredUnit === 'gallons') {
    const gallons = litersToGallons(liters);
    return `${gallons.toFixed(decimals)} gal`;
  }
  return `${liters.toFixed(decimals)} L`;
};

/**
 * Format fuel efficiency with user preferences.
 * @param {number} litersPer100km - Efficiency in L/100km (canonical storage)
 * @param {string} preferredDistanceUnit - 'km' or 'mi'
 * @param {string} preferredVolumeUnit - 'liters' or 'gallons'
 * @param {number} [decimals=1] - Number of decimal places
 * @returns {string} Formatted efficiency with unit
 */
export const formatEfficiency = (
  litersPer100km,
  preferredDistanceUnit = 'km',
  preferredVolumeUnit = 'liters',
  decimals = 1
) => {
  if (litersPer100km == null) return 'N/A';

  // Imperial: show as MPG
  if (preferredDistanceUnit === 'mi' && preferredVolumeUnit === 'gallons') {
    const mpg = litersPer100kmToMpg(litersPer100km);
    return `${mpg.toFixed(decimals)} MPG`;
  }

  // Metric: show as L/100km
  return `${litersPer100km.toFixed(decimals)} L/100km`;
};

/**
 * Format cost per distance with user preferences.
 * @param {number} costPerKm - Cost per kilometer (canonical storage)
 * @param {string} preferredUnit - 'km' or 'mi'
 * @param {number} [decimals=2] - Number of decimal places
 * @returns {string} Formatted cost per distance
 */
export const formatCostPerDistance = (costPerKm, preferredUnit = 'km', decimals = 2) => {
  if (costPerKm == null) return 'N/A';

  if (preferredUnit === 'mi') {
    const costPerMile = costPerKmToCostPerMile(costPerKm);
    return `$${costPerMile.toFixed(decimals)}/mi`;
  }
  return `$${costPerKm.toFixed(decimals)}/km`;
};

/**
 * Format unit price (cost per volume) with user preferences.
 * @param {number} costPerLiter - Cost per liter (canonical storage)
 * @param {string} preferredUnit - 'liters' or 'gallons'
 * @param {number} [decimals=2] - Number of decimal places
 * @returns {string} Formatted unit price
 */
export const formatUnitPrice = (costPerLiter, preferredUnit = 'liters', decimals = 2) => {
  if (costPerLiter == null) return 'N/A';

  if (preferredUnit === 'gallons') {
    const costPerGallon = costPerLiter * LITERS_PER_GALLON;
    return `$${costPerGallon.toFixed(decimals)}/gal`;
  }
  return `$${costPerLiter.toFixed(decimals)}/L`;
};

/**
 * Get distance unit label.
 * @param {string} preferredUnit - 'km' or 'mi'
 * @returns {string} Unit label
 */
export const getDistanceUnit = (preferredUnit = 'km') => {
  return preferredUnit === 'mi' ? 'mi' : 'km';
};

/**
 * Get volume unit label.
 * @param {string} preferredUnit - 'liters' or 'gallons'
 * @returns {string} Unit label
 */
export const getVolumeUnit = (preferredUnit = 'liters') => {
  return preferredUnit === 'gallons' ? 'gal' : 'L';
};

/**
 * Get efficiency unit label.
 * @param {string} preferredDistanceUnit - 'km' or 'mi'
 * @param {string} preferredVolumeUnit - 'liters' or 'gallons'
 * @returns {string} Unit label
 */
export const getEfficiencyUnit = (preferredDistanceUnit = 'km', preferredVolumeUnit = 'liters') => {
  if (preferredDistanceUnit === 'mi' && preferredVolumeUnit === 'gallons') {
    return 'MPG';
  }
  return 'L/100km';
};
