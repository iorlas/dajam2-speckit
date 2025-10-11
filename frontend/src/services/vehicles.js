/**
 * Vehicle API service functions.
 *
 * This module provides functions for vehicle operations:
 * - listVehicles: Get all user's vehicles
 * - createVehicle: Create new vehicle
 * - getVehicle: Get single vehicle by ID
 * - updateVehicle: Update vehicle details
 * - deleteVehicle: Delete vehicle (cascade deletes fill-ups)
 *
 * All operations enforce tenant isolation - users can only access their own vehicles.
 */

import api from './api';

/**
 * Get all vehicles for the authenticated user.
 *
 * @returns {Promise<Array>} Array of vehicle objects (may be empty)
 * @throws {Error} If request fails
 *
 * @example
 * const vehicles = await listVehicles();
 * console.log('User has', vehicles.length, 'vehicles');
 */
export async function listVehicles() {
  try {
    const response = await api.get('/vehicles');
    return response.data;
  } catch (error) {
    if (error.status === 401) {
      throw new Error('Please sign in to view vehicles.');
    }
    throw new Error(error.message || 'Failed to load vehicles. Please try again.');
  }
}

/**
 * Create a new vehicle.
 *
 * @param {Object} vehicleData - Vehicle creation data
 * @param {string} vehicleData.name - Vehicle name (required)
 * @param {string} [vehicleData.make] - Manufacturer (optional)
 * @param {string} [vehicleData.model] - Model name (optional)
 * @param {number} [vehicleData.year] - Model year (optional, >= 1900, <= current_year + 1)
 * @param {string} [vehicleData.fuel_type] - Fuel type (optional)
 * @returns {Promise<Object>} Created vehicle object
 * @throws {Error} If creation fails
 *
 * @example
 * const vehicle = await createVehicle({
 *   name: 'My Honda Civic',
 *   make: 'Honda',
 *   model: 'Civic',
 *   year: 2020,
 *   fuel_type: 'Gasoline'
 * });
 */
export async function createVehicle(vehicleData) {
  try {
    const response = await api.post('/vehicles', vehicleData);
    return response.data;
  } catch (error) {
    if (error.status === 401) {
      throw new Error('Please sign in to create a vehicle.');
    } else if (error.status === 422) {
      // Validation error
      const fieldErrors = error.fieldErrors || {};
      const errorMessages = Object.entries(fieldErrors)
        .map(([field, errors]) => `${field}: ${errors.join(', ')}`)
        .join('; ');
      throw new Error(errorMessages || 'Invalid vehicle data. Please check your input.');
    }
    throw new Error(error.message || 'Failed to create vehicle. Please try again.');
  }
}

/**
 * Get a single vehicle by ID.
 *
 * @param {number} vehicleId - Vehicle ID
 * @returns {Promise<Object>} Vehicle object
 * @throws {Error} If vehicle not found or not owned by user
 *
 * @example
 * const vehicle = await getVehicle(123);
 */
export async function getVehicle(vehicleId) {
  try {
    const response = await api.get(`/vehicles/${vehicleId}`);
    return response.data;
  } catch (error) {
    if (error.status === 401) {
      throw new Error('Please sign in to view vehicle.');
    } else if (error.status === 404) {
      throw new Error('Vehicle not found or you don\'t have permission to access it.');
    }
    throw new Error(error.message || 'Failed to load vehicle. Please try again.');
  }
}

/**
 * Update a vehicle's details.
 *
 * @param {number} vehicleId - Vehicle ID
 * @param {Object} updateData - Fields to update (all optional)
 * @param {string} [updateData.name] - Vehicle name
 * @param {string} [updateData.make] - Manufacturer
 * @param {string} [updateData.model] - Model name
 * @param {number} [updateData.year] - Model year
 * @param {string} [updateData.fuel_type] - Fuel type
 * @returns {Promise<Object>} Updated vehicle object
 * @throws {Error} If update fails
 *
 * @example
 * const vehicle = await updateVehicle(123, {
 *   name: 'Updated Vehicle Name',
 *   year: 2021
 * });
 */
export async function updateVehicle(vehicleId, updateData) {
  try {
    const response = await api.patch(`/vehicles/${vehicleId}`, updateData);
    return response.data;
  } catch (error) {
    if (error.status === 401) {
      throw new Error('Please sign in to update vehicle.');
    } else if (error.status === 404) {
      throw new Error('Vehicle not found or you don\'t have permission to update it.');
    } else if (error.status === 422) {
      // Validation error
      const fieldErrors = error.fieldErrors || {};
      const errorMessages = Object.entries(fieldErrors)
        .map(([field, errors]) => `${field}: ${errors.join(', ')}`)
        .join('; ');
      throw new Error(errorMessages || 'Invalid vehicle data. Please check your input.');
    }
    throw new Error(error.message || 'Failed to update vehicle. Please try again.');
  }
}

/**
 * Delete a vehicle (cascade deletes all fill-ups).
 *
 * @param {number} vehicleId - Vehicle ID
 * @param {boolean} confirm - Whether user has confirmed deletion (required if fill-ups exist)
 * @returns {Promise<Object>} Deletion summary with deleted fill-ups count
 * @throws {Error} If deletion fails or confirmation needed
 *
 * @example
 * try {
 *   const result = await deleteVehicle(123);
 * } catch (error) {
 *   if (error.needsConfirmation) {
 *     // Show warning with fill-up count
 *     const confirmed = window.confirm(error.message);
 *     if (confirmed) {
 *       const result = await deleteVehicle(123, true);
 *     }
 *   }
 * }
 *
 * @note Shows confirmation dialog automatically if vehicle has fill-ups (FR-019a)
 */
export async function deleteVehicle(vehicleId, confirm = false) {
  try {
    const url = confirm ? `/vehicles/${vehicleId}?confirm=true` : `/vehicles/${vehicleId}`;
    const response = await api.delete(url);
    return response.data;
  } catch (error) {
    if (error.status === 401) {
      throw new Error('Please sign in to delete vehicle.');
    } else if (error.status === 404) {
      throw new Error('Vehicle not found or you don\'t have permission to delete it.');
    } else if (error.status === 400 && error.message && error.message.includes('confirm')) {
      // Backend requires confirmation due to existing fill-ups
      const confirmError = new Error(error.message);
      confirmError.needsConfirmation = true;
      throw confirmError;
    }
    throw new Error(error.message || 'Failed to delete vehicle. Please try again.');
  }
}

export default {
  listVehicles,
  createVehicle,
  getVehicle,
  updateVehicle,
  deleteVehicle,
};
