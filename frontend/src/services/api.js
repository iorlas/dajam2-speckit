/**
 * API client wrapper for making HTTP requests to the backend.
 *
 * This module provides a configured Axios instance with:
 * - Base URL configuration
 * - Credentials/cookie support for session auth
 * - Error handling and response interceptors
 * - Correlation ID support for request tracing
 */

import axios from 'axios';

// Get API base URL from environment variable
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

// Create axios instance with default configuration
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true, // Include cookies for session auth
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // 10 second timeout
});

// Request interceptor to add correlation ID
apiClient.interceptors.request.use(
  (config) => {
    // Generate or use existing correlation ID for request tracing
    if (!config.headers['X-Correlation-ID']) {
      config.headers['X-Correlation-ID'] = crypto.randomUUID();
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => {
    // Success response - return data directly
    return response;
  },
  (error) => {
    // Handle different error scenarios
    if (error.response) {
      // Server responded with error status
      const { status, data } = error.response;

      // Extract error message from standardized API error response
      const errorMessage = data?.error?.message || 'An error occurred';
      const errorCode = data?.error?.code || 'UNKNOWN_ERROR';
      const fieldErrors = data?.error?.errors || null;

      // Create enhanced error object
      const enhancedError = new Error(errorMessage);
      enhancedError.status = status;
      enhancedError.code = errorCode;
      enhancedError.fieldErrors = fieldErrors;
      enhancedError.originalError = error;

      // Handle specific status codes
      if (status === 401) {
        // Unauthorized - user needs to sign in
        // Dispatch event for auth context to handle
        window.dispatchEvent(new CustomEvent('auth:unauthorized'));
      } else if (status === 403) {
        // Forbidden - user doesn't have permission
        console.error('Access forbidden:', errorMessage);
      } else if (status === 422) {
        // Validation error - field-level errors available
        console.error('Validation error:', fieldErrors);
      } else if (status >= 500) {
        // Server error
        console.error('Server error:', errorMessage);
      }

      return Promise.reject(enhancedError);
    } else if (error.request) {
      // Request was made but no response received (network error)
      const networkError = new Error('Network error - please check your connection');
      networkError.code = 'NETWORK_ERROR';
      networkError.originalError = error;
      return Promise.reject(networkError);
    } else {
      // Something else happened
      return Promise.reject(error);
    }
  }
);

/**
 * API client object with HTTP methods.
 * Use this for all API requests.
 *
 * Examples:
 *   const response = await api.get('/vehicles');
 *   const response = await api.post('/fillups', { data });
 *   const response = await api.patch('/vehicles/123', { name: 'New Name' });
 */
export const api = {
  get: (url, config) => apiClient.get(url, config),
  post: (url, data, config) => apiClient.post(url, data, config),
  put: (url, data, config) => apiClient.put(url, data, config),
  patch: (url, data, config) => apiClient.patch(url, data, config),
  delete: (url, config) => apiClient.delete(url, config),
};

export default api;
