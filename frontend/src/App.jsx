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

// Placeholder components for future user stories
const PlaceholderPage = ({ title }) => (
  <div className="min-h-screen bg-gray-100 flex items-center justify-center">
    <div className="max-w-md w-full text-center bg-white rounded-lg shadow p-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-4">{title}</h1>
      <p className="text-gray-600 mb-4">
        Coming in future user stories
      </p>
      <p className="text-sm text-gray-500">
        This page will be implemented in Phase 5+ (User Stories 3-9)
      </p>
    </div>
  </div>
);

// Placeholder components for pages not yet implemented
const EditFillUp = () => <PlaceholderPage title="Edit Fill-Up" />;
const EditVehicle = () => <PlaceholderPage title="Edit Vehicle" />;
const Settings = () => <PlaceholderPage title="Settings" />;
const BrandComparison = () => <PlaceholderPage title="Brand Comparison" />;

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <PreferencesProvider>
          <Routes>
            {/* Public routes */}
            <Route path="/signin" element={<SignIn />} />
            <Route path="/signup" element={<SignUp />} />

            {/* Protected routes (require authentication) */}
            <Route
              path="/"
              element={
                <ProtectedRoute>
                  <Dashboard />
                </ProtectedRoute>
              }
            />
            <Route path="/dashboard" element={<Navigate to="/" replace />} />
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

            {/* Catch-all redirect to dashboard */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </PreferencesProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
