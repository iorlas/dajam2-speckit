/**
 * Authentication context provider for managing user session state.
 *
 * This context provides:
 * - Current user information
 * - Authentication state (loading, authenticated, unauthenticated)
 * - Sign in, sign up, sign out functions
 * - Automatic session restoration on app load
 */

import React, { createContext, useContext, useState, useEffect } from 'react';
import * as authService from '../services/auth';

// Create auth context
const AuthContext = createContext(null);

/**
 * Hook to access auth context.
 * Must be used within AuthProvider.
 *
 * @returns {Object} Auth context value
 */
export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

/**
 * Authentication provider component.
 * Wrap your app with this to provide auth context.
 */
export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  /**
   * Check if user has an active session on app load.
   */
  useEffect(() => {
    const checkSession = async () => {
      try {
        const userData = await authService.getSession();
        setUser(userData);
      } catch (err) {
        // No active session or session expired
        setUser(null);
      } finally {
        setLoading(false);
      }
    };

    checkSession();
  }, []);

  /**
   * Listen for unauthorized events from API client.
   * Automatically sign out user when they get a 401 response.
   * Only show session expired message if user was previously authenticated.
   */
  useEffect(() => {
    const handleUnauthorized = () => {
      // Only show error if user was logged in (not on initial load)
      if (user) {
        setError('Your session has expired. Please sign in again.');
      }
      setUser(null);
    };

    window.addEventListener('auth:unauthorized', handleUnauthorized);
    return () => {
      window.removeEventListener('auth:unauthorized', handleUnauthorized);
    };
  }, [user]);

  /**
   * Sign in with email and password.
   */
  const signIn = async (email, password) => {
    try {
      setLoading(true);
      setError(null);

      const userData = await authService.signIn({ email, password });
      setUser(userData);
      return userData;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  /**
   * Sign up new user account.
   */
  const signUp = async (email, password, displayName) => {
    try {
      setLoading(true);
      setError(null);

      const userData = await authService.signUp({
        email,
        password,
        display_name: displayName
      });
      setUser(userData);
      return userData;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  /**
   * Sign out current user.
   */
  const signOut = async () => {
    try {
      setLoading(true);
      setError(null);

      await authService.signOut();
      setUser(null);
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  /**
   * Clear any authentication errors.
   */
  const clearError = () => {
    setError(null);
  };

  /**
   * Refresh user data (e.g., after updating preferences).
   */
  const refreshUser = async () => {
    try {
      const userData = await authService.getSession();
      setUser(userData);
      return userData;
    } catch (err) {
      console.error('Failed to refresh user:', err);
      throw err;
    }
  };

  const value = {
    user,
    loading,
    error,
    isAuthenticated: !!user,
    signIn,
    signUp,
    signOut,
    clearError,
    refreshUser,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export default AuthContext;
