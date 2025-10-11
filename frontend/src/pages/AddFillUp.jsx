/**
 * Add Fill-Up page component.
 *
 * Features:
 * - Form for recording new fill-up entry
 * - Loads user's vehicles for selection
 * - Inline validation
 * - API error handling
 * - Success feedback
 * - Navigation back to history
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Layout from '../components/layout/Layout';
import FillUpForm from '../components/forms/FillUpForm';
import { listVehicles } from '../services/vehicles';
import { createFillUp } from '../services/fillups';

export const AddFillUp = () => {
  const navigate = useNavigate();
  const [vehicles, setVehicles] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [isLoadingVehicles, setIsLoadingVehicles] = useState(true);

  // Load vehicles on mount
  useEffect(() => {
    const loadVehicles = async () => {
      try {
        setIsLoadingVehicles(true);
        const data = await listVehicles();
        setVehicles(data);
      } catch (err) {
        console.error('Failed to load vehicles:', err);
        setError('Failed to load vehicles. Please try again.');
      } finally {
        setIsLoadingVehicles(false);
      }
    };

    loadVehicles();
  }, []);

  // Handle form submission
  const handleSubmit = async (fillupData) => {
    try {
      setIsLoading(true);
      setError(null);

      const result = await createFillUp(fillupData);

      // Success! Navigate to history
      navigate('/history', {
        state: {
          message: 'Fill-up recorded successfully!',
          fillupId: result.id
        }
      });
    } catch (err) {
      console.error('Failed to create fill-up:', err);

      // Extract error message from API response
      let errorMessage = 'Failed to record fill-up. Please try again.';

      if (err.response?.data?.detail) {
        if (typeof err.response.data.detail === 'string') {
          errorMessage = err.response.data.detail;
        } else if (Array.isArray(err.response.data.detail)) {
          // Validation errors from FastAPI
          const errors = err.response.data.detail
            .map(e => e.msg)
            .join(', ');
          errorMessage = `Validation error: ${errors}`;
        }
      } else if (err.message) {
        errorMessage = err.message;
      }

      setError(errorMessage);
      // Scroll to top to show error
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } finally {
      setIsLoading(false);
    }
  };

  // Handle cancel
  const handleCancel = () => {
    navigate('/history');
  };

  // Loading state
  if (isLoadingVehicles) {
    return (
      <Layout>
        <div className="max-w-3xl mx-auto">
          <div className="bg-white shadow rounded-lg p-6">
            <div className="animate-pulse space-y-4">
              <div className="h-8 bg-gray-200 rounded w-1/3"></div>
              <div className="h-4 bg-gray-200 rounded w-2/3"></div>
              <div className="space-y-3">
                <div className="h-10 bg-gray-200 rounded"></div>
                <div className="h-10 bg-gray-200 rounded"></div>
                <div className="h-10 bg-gray-200 rounded"></div>
              </div>
            </div>
          </div>
        </div>
      </Layout>
    );
  }

  // No vehicles state
  if (vehicles.length === 0) {
    return (
      <Layout>
        <div className="max-w-3xl mx-auto">
          <div className="bg-white shadow rounded-lg p-6">
            <h1 className="text-2xl font-bold text-gray-900 mb-4">Add Fill-Up</h1>

            <div className="rounded-md bg-yellow-50 p-4 mb-6">
              <div className="flex">
                <div className="flex-shrink-0">
                  <span className="text-yellow-600">⚠️</span>
                </div>
                <div className="ml-3">
                  <h3 className="text-sm font-medium text-yellow-800">
                    No Vehicles Found
                  </h3>
                  <div className="mt-2 text-sm text-yellow-700">
                    <p>
                      You need to add a vehicle before you can record fill-ups.
                    </p>
                  </div>
                  <div className="mt-4">
                    <button
                      onClick={() => navigate('/vehicles')}
                      className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-yellow-800 bg-yellow-100 hover:bg-yellow-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-yellow-500"
                    >
                      Go to Vehicles
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="max-w-3xl mx-auto">
        <div className="bg-white shadow rounded-lg p-6 sm:p-8">
          {/* Header */}
          <div className="mb-6">
            <h1 className="text-2xl sm:text-3xl font-bold text-gray-900">Add Fill-Up</h1>
            <p className="mt-2 text-sm text-gray-600">
              Record a new fuel fill-up entry with all receipt details
            </p>
          </div>

          {/* Error Message */}
          {error && (
            <div className="rounded-md bg-red-50 p-4 mb-6">
              <div className="flex">
                <div className="flex-shrink-0">
                  <span className="text-red-600">❌</span>
                </div>
                <div className="ml-3">
                  <h3 className="text-sm font-medium text-red-800">
                    Error
                  </h3>
                  <div className="mt-2 text-sm text-red-700">
                    <p>{error}</p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Form */}
          <FillUpForm
            vehicles={vehicles}
            onSubmit={handleSubmit}
            onCancel={handleCancel}
            isLoading={isLoading}
          />

          {/* Help Text */}
          <div className="mt-6 rounded-md bg-gray-50 p-4">
            <div className="flex">
              <div className="flex-shrink-0">
                <span className="text-gray-500">💡</span>
              </div>
              <div className="ml-3">
                <p className="text-sm text-gray-700">
                  <strong>Tip:</strong> Enter all values from your receipt. The odometer reading must be greater than your previous fill-up.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default AddFillUp;
