/**
 * Protected Route wrapper component.
 *
 * Wraps routes that require authentication. If user is not authenticated,
 * redirects to sign-in page. Shows loading state while checking auth.
 */

import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

/**
 * ProtectedRoute component.
 *
 * @param {Object} props - Component props
 * @param {React.ReactNode} props.children - Child components to render if authenticated
 * @returns {React.ReactElement} Protected content or redirect
 *
 * @example
 * <Route path="/vehicles" element={
 *   <ProtectedRoute>
 *     <VehiclesPage />
 *   </ProtectedRoute>
 * } />
 */
export function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  // Show loading state while checking authentication
  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  // If not authenticated, redirect to sign-in page
  // Save the attempted location so we can redirect back after sign-in
  if (!user) {
    return <Navigate to="/signin" state={{ from: location }} replace />;
  }

  // User is authenticated, render protected content
  return children;
}

export default ProtectedRoute;
