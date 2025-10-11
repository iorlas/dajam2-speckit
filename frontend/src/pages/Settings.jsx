import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { usePreferences } from '../contexts/PreferencesContext';
import { getUserProfile, updateUserPreferences, exportUserData, deleteUserAccount } from '../services/users';
import Layout from '../components/layout/Layout';

export default function Settings() {
  const { user, refreshUser, signOut } = useAuth();
  const { updateDistanceUnit, updateVolumeUnit } = usePreferences();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [message, setMessage] = useState(null);
  const [error, setError] = useState(null);

  const [formData, setFormData] = useState({
    display_name: '',
    preferred_distance_unit: 'km',
    preferred_volume_unit: 'liters',
    timezone: 'UTC',
  });

  useEffect(() => {
    loadUserProfile();
  }, []);

  const loadUserProfile = async () => {
    try {
      setLoading(true);
      const profile = await getUserProfile();
      setFormData({
        display_name: profile.display_name || '',
        preferred_distance_unit: profile.preferred_distance_unit || 'km',
        preferred_volume_unit: profile.preferred_volume_unit || 'liters',
        timezone: profile.timezone || 'UTC',
      });

      // Initialize PreferencesContext with user's saved preferences
      updateDistanceUnit(profile.preferred_distance_unit || 'km');
      updateVolumeUnit(profile.preferred_volume_unit || 'liters');
    } catch (err) {
      setError('Failed to load preferences');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setMessage(null);
    setSaving(true);

    try {
      // Only send fields that have values
      const updates = {};
      if (formData.display_name) updates.display_name = formData.display_name;
      if (formData.preferred_distance_unit) updates.preferred_distance_unit = formData.preferred_distance_unit;
      if (formData.preferred_volume_unit) updates.preferred_volume_unit = formData.preferred_volume_unit;
      if (formData.timezone) updates.timezone = formData.timezone;

      await updateUserPreferences(updates);

      // Update PreferencesContext to reflect changes immediately in UI
      if (updates.preferred_distance_unit) {
        updateDistanceUnit(updates.preferred_distance_unit);
      }
      if (updates.preferred_volume_unit) {
        updateVolumeUnit(updates.preferred_volume_unit);
      }

      // Refresh user context to update preferences throughout the app
      if (refreshUser) {
        await refreshUser();
      }

      setMessage('Preferences saved successfully!');

      // Clear message after 3 seconds
      setTimeout(() => setMessage(null), 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save preferences');
      console.error(err);
    } finally {
      setSaving(false);
    }
  };

  // T188 & T190: Handle data export
  const handleExportData = async () => {
    setError(null);
    setExporting(true);

    try {
      const blob = await exportUserData();

      // Create download link
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `fuel_tracker_data_${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);

      setMessage('Data exported successfully!');
      setTimeout(() => setMessage(null), 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to export data');
      console.error(err);
    } finally {
      setExporting(false);
    }
  };

  // T189 & T191: Handle account deletion
  const handleDeleteAccount = async () => {
    setError(null);
    setDeleting(true);

    try {
      await deleteUserAccount();

      // Sign out user and redirect to home page
      if (signOut) {
        await signOut();
      }
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete account');
      console.error(err);
      setDeleting(false);
    }
  };

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center py-12">
          <div className="text-gray-600">Loading preferences...</div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="max-w-2xl mx-auto">
        <div className="bg-white shadow rounded-lg">
          <div className="px-6 py-4 border-b border-gray-200">
            <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
            <p className="mt-1 text-sm text-gray-600">
              Manage your account preferences and display units
            </p>
          </div>

          <form onSubmit={handleSubmit} className="px-6 py-4 space-y-6">
            {/* Display Name */}
            <div>
              <label htmlFor="display_name" className="block text-sm font-medium text-gray-700">
                Display Name
              </label>
              <input
                type="text"
                id="display_name"
                name="display_name"
                value={formData.display_name}
                onChange={handleChange}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                placeholder="Your name"
              />
              <p className="mt-1 text-xs text-gray-500">
                Optional: How you'd like to be addressed
              </p>
            </div>

            {/* Distance Unit */}
            <div>
              <label htmlFor="preferred_distance_unit" className="block text-sm font-medium text-gray-700">
                Distance Unit
              </label>
              <select
                id="preferred_distance_unit"
                name="preferred_distance_unit"
                value={formData.preferred_distance_unit}
                onChange={handleChange}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
              >
                <option value="km">Kilometers (km)</option>
                <option value="mi">Miles (mi)</option>
              </select>
              <p className="mt-1 text-xs text-gray-500">
                Choose your preferred unit for distances
              </p>
            </div>

            {/* Volume Unit */}
            <div>
              <label htmlFor="preferred_volume_unit" className="block text-sm font-medium text-gray-700">
                Volume Unit
              </label>
              <select
                id="preferred_volume_unit"
                name="preferred_volume_unit"
                value={formData.preferred_volume_unit}
                onChange={handleChange}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
              >
                <option value="liters">Liters (L)</option>
                <option value="gallons">Gallons (gal)</option>
              </select>
              <p className="mt-1 text-xs text-gray-500">
                Choose your preferred unit for fuel volumes
              </p>
            </div>

            {/* Timezone */}
            <div>
              <label htmlFor="timezone" className="block text-sm font-medium text-gray-700">
                Timezone
              </label>
              <select
                id="timezone"
                name="timezone"
                value={formData.timezone}
                onChange={handleChange}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
              >
                <option value="UTC">UTC</option>
                <option value="America/New_York">Eastern Time</option>
                <option value="America/Chicago">Central Time</option>
                <option value="America/Denver">Mountain Time</option>
                <option value="America/Los_Angeles">Pacific Time</option>
                <option value="Europe/London">London</option>
                <option value="Europe/Paris">Paris</option>
                <option value="Asia/Tokyo">Tokyo</option>
                <option value="Australia/Sydney">Sydney</option>
              </select>
              <p className="mt-1 text-xs text-gray-500">
                Your local timezone for date and time display
              </p>
            </div>

            {/* Unit Preview */}
            <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
              <h3 className="text-sm font-medium text-blue-900 mb-2">Preview</h3>
              <div className="text-xs text-blue-800 space-y-1">
                <p>Distance: 100 {formData.preferred_distance_unit === 'mi' ? 'miles' : 'kilometers'}</p>
                <p>Volume: 40 {formData.preferred_volume_unit === 'gallons' ? 'gallons' : 'liters'}</p>
                <p>
                  Efficiency: {formData.preferred_distance_unit === 'mi' && formData.preferred_volume_unit === 'gallons'
                    ? '27.5 MPG'
                    : '8.5 L/100km'}
                </p>
              </div>
            </div>

            {/* Success Message */}
            {message && (
              <div className="bg-green-50 border border-green-200 rounded-md p-4">
                <p className="text-sm text-green-800">{message}</p>
              </div>
            )}

            {/* Error Message */}
            {error && (
              <div className="bg-red-50 border border-red-200 rounded-md p-4">
                <p className="text-sm text-red-800">{error}</p>
              </div>
            )}

            {/* Submit Button */}
            <div className="flex justify-end space-x-3">
              <button
                type="button"
                onClick={loadUserProfile}
                className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                disabled={saving}
              >
                Reset
              </button>
              <button
                type="submit"
                className="px-4 py-2 bg-blue-600 text-white rounded-md text-sm font-medium hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
                disabled={saving}
              >
                {saving ? 'Saving...' : 'Save Preferences'}
              </button>
            </div>
          </form>
        </div>

        {/* Current User Info */}
        <div className="mt-6 bg-white shadow rounded-lg px-6 py-4">
          <h2 className="text-lg font-medium text-gray-900 mb-2">Account Information</h2>
          <div className="text-sm text-gray-600 space-y-1">
            <p><span className="font-medium">Email:</span> {user?.email}</p>
            <p><span className="font-medium">Account created:</span> {user?.created_at ? new Date(user.created_at).toLocaleDateString() : 'N/A'}</p>
          </div>
        </div>

        {/* T188: Data Export Section */}
        <div className="mt-6 bg-white shadow rounded-lg px-6 py-4">
          <h2 className="text-lg font-medium text-gray-900 mb-2">Data Export</h2>
          <p className="text-sm text-gray-600 mb-4">
            Download all your fill-up history and vehicle data as a CSV file.
          </p>
          <button
            onClick={handleExportData}
            disabled={exporting}
            className="px-4 py-2 bg-green-600 text-white rounded-md text-sm font-medium hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {exporting ? 'Exporting...' : 'Export Data as CSV'}
          </button>
        </div>

        {/* T189: Account Deletion Section */}
        <div className="mt-6 bg-white shadow rounded-lg px-6 py-4 border-2 border-red-200">
          <h2 className="text-lg font-medium text-red-900 mb-2">Danger Zone</h2>
          <p className="text-sm text-gray-600 mb-4">
            Permanently delete your account and all associated data. This action cannot be undone.
          </p>

          {!showDeleteConfirm ? (
            <button
              onClick={() => setShowDeleteConfirm(true)}
              className="px-4 py-2 bg-red-600 text-white rounded-md text-sm font-medium hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
            >
              Delete Account
            </button>
          ) : (
            <div className="space-y-3">
              <div className="bg-red-50 border border-red-300 rounded-md p-4">
                <p className="text-sm font-medium text-red-800 mb-2">
                  ⚠️ Are you absolutely sure?
                </p>
                <p className="text-xs text-red-700">
                  This will permanently delete your account, all vehicles, and all fill-up records.
                  This action cannot be undone.
                </p>
              </div>
              <div className="flex space-x-3">
                <button
                  onClick={() => setShowDeleteConfirm(false)}
                  className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                  disabled={deleting}
                >
                  Cancel
                </button>
                <button
                  onClick={handleDeleteAccount}
                  disabled={deleting}
                  className="px-4 py-2 bg-red-600 text-white rounded-md text-sm font-medium hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {deleting ? 'Deleting...' : 'Yes, Delete My Account'}
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}
