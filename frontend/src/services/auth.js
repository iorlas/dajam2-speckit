/**
 * Authentication API service functions.
 *
 * This module provides functions for authentication operations:
 * - signUp: Create new user account (auto sign-in)
 * - signIn: Authenticate with email and password
 * - signOut: Sign out and invalidate session
 * - getSession: Get current user session info
 *
 * All functions use the API client with session cookie handling.
 */

import api from './api';

/**
 * Sign up a new user account.
 *
 * @param {Object} signUpData - Sign up data
 * @param {string} signUpData.email - User's email address
 * @param {string} signUpData.password - User's password (min 8 chars, 1 letter, 1 number)
 * @param {string} [signUpData.display_name] - User's display name (optional)
 * @returns {Promise<Object>} User data (excludes password)
 * @throws {Error} If sign up fails (email exists, validation error, etc.)
 *
 * @example
 * const user = await signUp({
 *   email: 'user@example.com',
 *   password: 'SecurePass123',
 *   display_name: 'John Doe'
 * });
 */
export async function signUp(signUpData) {
  try {
    const response = await api.post('/auth/signup', signUpData);
    return response.data;
  } catch (error) {
    // Re-throw with user-friendly message
    if (error.status === 400) {
      throw new Error(error.message || 'Email already registered. Please sign in or use a different email.');
    } else if (error.status === 422) {
      // Validation error - extract field errors
      const fieldErrors = error.fieldErrors || {};
      const errorMessages = Object.entries(fieldErrors)
        .map(([field, errors]) => `${field}: ${errors.join(', ')}`)
        .join('; ');
      throw new Error(errorMessages || 'Invalid sign up data. Please check your input.');
    }
    throw new Error(error.message || 'Failed to create account. Please try again.');
  }
}

/**
 * Sign in with email and password.
 *
 * @param {Object} signInData - Sign in credentials
 * @param {string} signInData.email - User's email address
 * @param {string} signInData.password - User's password
 * @returns {Promise<Object>} User data (excludes password)
 * @throws {Error} If sign in fails (invalid credentials, etc.)
 *
 * @example
 * const user = await signIn({
 *   email: 'user@example.com',
 *   password: 'SecurePass123'
 * });
 */
export async function signIn(signInData) {
  try {
    const response = await api.post('/auth/signin', signInData);
    return response.data;
  } catch (error) {
    if (error.status === 401) {
      throw new Error('Invalid email or password. Please try again.');
    }
    throw new Error(error.message || 'Failed to sign in. Please try again.');
  }
}

/**
 * Sign out current user and invalidate session.
 *
 * @returns {Promise<Object>} Success message
 * @throws {Error} If sign out fails
 *
 * @example
 * await signOut();
 */
export async function signOut() {
  try {
    const response = await api.post('/auth/signout');
    return response.data;
  } catch (error) {
    // Sign out should be idempotent - don't throw on 401
    if (error.status === 401) {
      return { message: 'Already signed out' };
    }
    throw new Error(error.message || 'Failed to sign out. Please try again.');
  }
}

/**
 * Get current user session information.
 *
 * @returns {Promise<Object|null>} User data if authenticated, null otherwise
 * @throws {Error} If session check fails (network error, etc.)
 *
 * @example
 * const user = await getSession();
 * if (user) {
 *   console.log('Signed in as:', user.email);
 * } else {
 *   console.log('Not signed in');
 * }
 */
export async function getSession() {
  try {
    const response = await api.get('/auth/session');
    return response.data;
  } catch (error) {
    if (error.status === 401) {
      // Not authenticated - return null instead of throwing
      return null;
    }
    // Other errors (network, server, etc.) should be thrown
    throw new Error(error.message || 'Failed to check session. Please try again.');
  }
}

/**
 * Update user preferences.
 *
 * @param {Object} preferences - Preferences to update
 * @param {string} [preferences.display_name] - Display name
 * @param {string} [preferences.preferred_distance_unit] - 'km' or 'mi'
 * @param {string} [preferences.preferred_volume_unit] - 'liters' or 'gallons'
 * @param {string} [preferences.timezone] - IANA timezone string
 * @returns {Promise<Object>} Updated user data
 * @throws {Error} If update fails
 *
 * @example
 * const user = await updatePreferences({
 *   preferred_distance_unit: 'mi',
 *   preferred_volume_unit: 'gallons'
 * });
 */
export async function updatePreferences(preferences) {
  try {
    const response = await api.patch('/users/me', preferences);
    return response.data;
  } catch (error) {
    if (error.status === 401) {
      throw new Error('Please sign in to update preferences.');
    }
    throw new Error(error.message || 'Failed to update preferences. Please try again.');
  }
}

export default {
  signUp,
  signIn,
  signOut,
  getSession,
  updatePreferences,
};
