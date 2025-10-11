/**
 * Fill-up service functions for API communication.
 *
 * Provides:
 * - listFillUps: Get paginated fill-ups with filters
 * - createFillUp: Record new fill-up entry
 * - getFillUp: Get single fill-up details
 * - updateFillUp: Edit existing fill-up
 * - deleteFillUp: Remove fill-up entry
 */

import api from './api';

/**
 * List fill-ups with pagination and filters
 * @param {Object} params - Query parameters
 * @param {number} params.page - Page number (1-indexed)
 * @param {number} params.limit - Entries per page
 * @param {number} params.vehicle_id - Filter by vehicle ID
 * @param {string} params.start_date - Filter by date range start (YYYY-MM-DD)
 * @param {string} params.end_date - Filter by date range end (YYYY-MM-DD)
 * @param {string} params.brand - Filter by fuel brand (partial match)
 * @param {string} params.grade - Filter by fuel grade (partial match)
 * @param {string} params.station - Filter by station name (partial match)
 * @returns {Promise<Object>} Paginated fill-ups response
 */
export const listFillUps = async (params = {}) => {
  const response = await api.get('/fillups', { params });
  return response.data;
};

/**
 * Create new fill-up entry
 * @param {Object} fillupData - Fill-up data
 * @param {number} fillupData.vehicle_id - Vehicle ID
 * @param {string} fillupData.date - Fill-up date (YYYY-MM-DD)
 * @param {number} fillupData.odometer_reading - Odometer reading in km
 * @param {string} fillupData.station_name - Gas station name
 * @param {string} fillupData.fuel_brand - Fuel brand name
 * @param {string} fillupData.fuel_grade - Fuel grade
 * @param {number} fillupData.quantity_liters - Fuel volume in liters
 * @param {number} fillupData.total_amount_usd - Total cost in USD
 * @param {string} fillupData.notes - Optional notes
 * @returns {Promise<Object>} Created fill-up with calculated metrics
 */
export const createFillUp = async (fillupData) => {
  const response = await api.post('/fillups', fillupData);
  return response.data;
};

/**
 * Get single fill-up by ID
 * @param {number} id - Fill-up ID
 * @returns {Promise<Object>} Fill-up details with metrics
 */
export const getFillUp = async (id) => {
  const response = await api.get(`/fillups/${id}`);
  return response.data;
};

/**
 * Update existing fill-up
 * @param {number} id - Fill-up ID
 * @param {Object} fillupData - Updated fill-up data (partial)
 * @returns {Promise<Object>} Updated fill-up with recalculated metrics
 */
export const updateFillUp = async (id, fillupData) => {
  const response = await api.patch(`/fillups/${id}`, fillupData);
  return response.data;
};

/**
 * Delete fill-up entry
 * @param {number} id - Fill-up ID
 * @returns {Promise<void>}
 */
export const deleteFillUp = async (id) => {
  await api.delete(`/fillups/${id}`);
};
