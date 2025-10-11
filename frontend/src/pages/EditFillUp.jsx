/**
 * Edit Fill-Up page component.
 *
 * Features:
 * - Form for editing existing fill-up entry
 * - Pre-fills form with existing data
 * - Loads user's vehicles for selection
 * - Inline validation
 * - API error handling
 * - Success feedback
 * - Navigation back to history
 */

import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import Layout from '../components/layout/Layout';
import FillUpForm from '../components/forms/FillUpForm';
import { listVehicles } from '../services/vehicles';
import { getFillUp, updateFillUp } from '../services/fillups';

export const EditFillUp = () => {
  const navigate = useNavigate();
  const { id } = useParams();
  const [vehicles, setVehicles] = useState([]);
  const [fillup, setFillup] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [isLoadingData, setIsLoadingData] = useState(true);

  // Load vehicles and fill-up data on mount
  useEffect(() => {
    const loadData = async () => {
      try {
        setIsLoadingData(true);

        // Load vehicles and fill-up in parallel
        const [vehiclesData, fillupData] = await Promise.all([
          listVehicles(),
          getFillUp(id)
        ]);

        setVehicles(vehiclesData);
        setFillup(fillupData);
      } catch (err) {
        console.error('Failed to load data:', err);

        let errorMessage = 'Failed to load fill-up data. Please try again.';
        if (err.response?.status === 404) {
          errorMessage = 'Fill-up not found. It may have been deleted.';
        } else if (err.response?.data?.detail) {
          errorMessage = err.response.data.detail;
        }

        setError(errorMessage);
      } finally {
        setIsLoadingData(false);
      }
    };

    loadData();
  }, [id]);

  // Handle form submission
  const handleSubmit = async (fillupData) => {
    try {
      setIsLoading(true);
      setError(null);

      const result = await updateFillUp(id, fillupData);

      // Success! Navigate to history
      navigate('/history', {
        state: {
          message: 'Fill-up updated successfully!',
          fillupId: result.id
        }
      });
    } catch (err) {
      console.error('Failed to update fill-up:', err);

      // Extract error message from API response
      let errorMessage = 'Failed to update fill-up. Please try again.';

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
  if (isLoadingData) {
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

  // Error state (fill-up not found or failed to load)
  if (error && !fillup) {
    return (
      <Layout>
        <div className="max-w-3xl mx-auto">
          <div className="bg-white shadow rounded-lg p-6">
            <h1 className="text-2xl font-bold text-gray-900 mb-4">Edit Fill-Up</h1>

            <div className="rounded-md bg-red-50 p-4 mb-6">
              <div className="flex">
                <div className="flex-shrink-0">
                  <span className="text-red-600">❌</span>
                </div>
                <div className="ml-3">
                  <h3 className="text-sm font-medium text-red-800">
                    Error Loading Fill-Up
                  </h3>
                  <div className="mt-2 text-sm text-red-700">
                    <p>{error}</p>
                  </div>
                  <div className="mt-4">
                    <button
                      onClick={() => navigate('/history')}
                      className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-red-800 bg-red-100 hover:bg-red-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
                    >
                      Back to History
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
            <h1 className="text-2xl sm:text-3xl font-bold text-gray-900">Edit Fill-Up</h1>
            <p className="mt-2 text-sm text-gray-600">
              Update fill-up details. Changes will recalculate metrics for this entry and subsequent entries.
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
          {fillup && (
            <FillUpForm
              vehicles={vehicles}
              onSubmit={handleSubmit}
              onCancel={handleCancel}
              isLoading={isLoading}
              initialData={fillup}
              isEdit={true}
            />
          )}

          {/* Help Text */}
          <div className="mt-6 rounded-md bg-blue-50 p-4">
            <div className="flex">
              <div className="flex-shrink-0">
                <span className="text-blue-500">ℹ️</span>
              </div>
              <div className="ml-3">
                <p className="text-sm text-blue-700">
                  <strong>Note:</strong> Changing the odometer reading or date will automatically recalculate fuel consumption metrics for this entry and all subsequent fill-ups.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default EditFillUp;
