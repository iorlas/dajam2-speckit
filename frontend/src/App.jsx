/**
 * Main App component with routing and context providers.
 *
 * Provides:
 * - React Router for navigation
 * - Auth context for user session
 * - Preferences context for unit settings
 * - Route structure for all 8 screens
 */

import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { PreferencesProvider } from './contexts/PreferencesContext';
import { ProtectedRoute } from './components/ProtectedRoute';

// Implemented pages (Phase 3 - User Story 1)
import { SignIn } from './pages/SignIn';
import { SignUp } from './pages/SignUp';
import { Dashboard } from './pages/Dashboard';
import { Vehicles } from './pages/Vehicles';

// Implemented pages (Phase 4 - User Story 2)
import { History } from './pages/History';
import { AddFillUp } from './pages/AddFillUp';

// Implemented pages (Phase 7 - User Story 5)
import { BrandComparison } from './pages/BrandComparison';

// Implemented pages (Phase 8 - User Story 6)
import { EditVehicle } from './pages/EditVehicle';

// Implemented pages (Phase 9 - User Story 7)
import Settings from './pages/Settings';

// Implemented pages (Phase 10 - User Story 8)
import { EditFillUp } from './pages/EditFillUp';

// Implemented pages (Phase 12 - Polish)
import Terms from './pages/Terms';
import Privacy from './pages/Privacy';

// Landing page
import { Landing } from './pages/Landing';
import { useAuth } from './contexts/AuthContext';

// Helper component to show Landing or Dashboard based on auth status
function Home() {
  const { isAuthenticated, loading } = useAuth();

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

  // Show Dashboard if authenticated, Landing if not
  return isAuthenticated ? <Dashboard /> : <Landing />;
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <PreferencesProvider>
          <Routes>
            {/* Landing/Dashboard - shows Landing for guests, Dashboard for authenticated */}
            <Route path="/" element={<Home />} />
            <Route path="/dashboard" element={<Navigate to="/" replace />} />

            {/* Public routes */}
            <Route path="/signin" element={<SignIn />} />
            <Route path="/signup" element={<SignUp />} />

            {/* Protected routes (require authentication) */}
            <Route
              path="/history"
              element={
                <ProtectedRoute>
                  <History />
                </ProtectedRoute>
              }
            />
            <Route
              path="/fillups/add"
              element={
                <ProtectedRoute>
                  <AddFillUp />
                </ProtectedRoute>
              }
            />
            <Route
              path="/fillups/:id/edit"
              element={
                <ProtectedRoute>
                  <EditFillUp />
                </ProtectedRoute>
              }
            />
            <Route
              path="/vehicles"
              element={
                <ProtectedRoute>
                  <Vehicles />
                </ProtectedRoute>
              }
            />
            <Route
              path="/vehicles/:id/edit"
              element={
                <ProtectedRoute>
                  <EditVehicle />
                </ProtectedRoute>
              }
            />
            <Route
              path="/settings"
              element={
                <ProtectedRoute>
                  <Settings />
                </ProtectedRoute>
              }
            />
            <Route
              path="/comparison"
              element={
                <ProtectedRoute>
                  <BrandComparison />
                </ProtectedRoute>
              }
            />

            {/* Public informational pages */}
            <Route path="/terms" element={<Terms />} />
            <Route path="/privacy" element={<Privacy />} />

            {/* Catch-all redirect to dashboard */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </PreferencesProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
