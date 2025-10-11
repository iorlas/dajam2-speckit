import api from './api';

/**
 * User profile and preferences service.
 * Handles API calls for user profile management.
 */

/**
 * Get current user profile with preferences.
 * @returns {Promise<Object>} User profile data
 */
export const getUserProfile = async () => {
  const response = await api.get('/users/me');
  return response.data;
};

/**
 * Update user preferences.
 * @param {Object} preferences - Preference updates
 * @param {string} [preferences.display_name] - User's display name
 * @param {string} [preferences.preferred_distance_unit] - 'km' or 'mi'
 * @param {string} [preferences.preferred_volume_unit] - 'liters' or 'gallons'
 * @param {string} [preferences.timezone] - IANA timezone string
 * @returns {Promise<Object>} Updated user profile
 */
export const updateUserPreferences = async (preferences) => {
  const response = await api.patch('/users/me', preferences);
  return response.data;
};

/**
 * Export all user data as CSV file.
 * Downloads CSV file containing all fill-ups and vehicle data.
 *
 * @returns {Promise<Blob>} CSV file blob
 */
export const exportUserData = async () => {
  const response = await api.get('/users/me/export', {
    responseType: 'blob', // Important for file download
  });
  return response.data;
};

/**
 * Permanently delete user account and all associated data.
 * This action cannot be undone.
 *
 * @returns {Promise<void>}
 */
export const deleteUserAccount = async () => {
  await api.delete('/users/me');
};
