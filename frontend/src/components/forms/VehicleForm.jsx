/**
 * Vehicle form component.
 *
 * Reusable form for creating or editing vehicles.
 * Supports both add and edit modes with validation.
 */

import React, { useState, useEffect } from 'react';
import * as vehicleService from '../../services/vehicles';

/**
 * VehicleForm component.
 *
 * @param {Object} props - Component props
 * @param {Object} props.vehicle - Existing vehicle data (for edit mode)
 * @param {Function} props.onSuccess - Callback when form is successfully submitted
 * @param {Function} props.onCancel - Callback when form is cancelled
 * @param {string} props.submitLabel - Custom label for submit button (default: "Save Vehicle")
 * @returns {React.ReactElement}
 */
export function VehicleForm({ vehicle = null, onSuccess, onCancel, submitLabel = 'Save Vehicle' }) {
  const isEditMode = !!vehicle;

  const [formData, setFormData] = useState({
    name: '',
    make: '',
    model: '',
    year: '',
    fuel_type: '',
  });
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  /**
   * Initialize form with existing vehicle data if in edit mode.
   */
  useEffect(() => {
    if (vehicle) {
      setFormData({
        name: vehicle.name || '',
        make: vehicle.make || '',
        model: vehicle.model || '',
        year: vehicle.year ? vehicle.year.toString() : '',
        fuel_type: vehicle.fuel_type || '',
      });
    }
  }, [vehicle]);

  /**
   * Handle form field changes.
   */
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));

    // Clear field error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }));
    }
  };

  /**
   * Validate form fields.
   */
  const validate = () => {
    const newErrors = {};

    // Vehicle name is required
    if (!formData.name.trim()) {
      newErrors.name = 'Vehicle name is required';
    }

    // Year validation (optional, but must be valid if provided)
    if (formData.year && formData.year.trim()) {
      const yearNum = parseInt(formData.year);
      if (isNaN(yearNum) || yearNum < 1900 || yearNum > 2100) {
        newErrors.year = 'Please enter a valid year (1900-2100)';
      }
    }

    return newErrors;
  };

  /**
   * Handle form submission.
   */
  const handleSubmit = async (e) => {
    e.preventDefault();

    // Validate form
    const validationErrors = validate();
    if (Object.keys(validationErrors).length > 0) {
      setErrors(validationErrors);
      return;
    }

    // Prepare vehicle data
    const vehicleData = {
      name: formData.name.trim(),
      make: formData.make.trim() || null,
      model: formData.model.trim() || null,
      year: formData.year && formData.year.trim() ? parseInt(formData.year) : null,
      fuel_type: formData.fuel_type.trim() || null,
    };

    // Submit form
    setIsSubmitting(true);
    try {
      let savedVehicle;
      if (isEditMode) {
        savedVehicle = await vehicleService.updateVehicle(vehicle.id, vehicleData);
      } else {
        savedVehicle = await vehicleService.createVehicle(vehicleData);
      }
      onSuccess(savedVehicle);
    } catch (err) {
      setErrors({ submit: err.message || `Failed to ${isEditMode ? 'update' : 'create'} vehicle` });
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Global error message */}
      {errors.submit && (
        <div className="rounded-md bg-red-50 p-4">
          <div className="flex">
            <div className="ml-3">
              <h3 className="text-sm font-medium text-red-800">{errors.submit}</h3>
            </div>
          </div>
        </div>
      )}

      {/* Vehicle Name (required) */}
      <div>
        <label htmlFor="name" className="block text-sm font-medium text-gray-700">
          Vehicle Name <span className="text-red-500">*</span>
        </label>
        <div className="mt-1">
          <input
            type="text"
            id="name"
            name="name"
            required
            value={formData.name}
            onChange={handleChange}
            className={`appearance-none block w-full px-3 py-2 border ${
              errors.name ? 'border-red-300' : 'border-gray-300'
            } rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm`}
            placeholder="e.g., My Honda Civic"
          />
          {errors.name && (
            <p className="mt-2 text-sm text-red-600">{errors.name}</p>
          )}
          <p className="mt-1 text-xs text-gray-500">
            Give your vehicle a friendly name to identify it easily
          </p>
        </div>
      </div>

      {/* Make and Model */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2">
        <div>
          <label htmlFor="make" className="block text-sm font-medium text-gray-700">
            Make
          </label>
          <div className="mt-1">
            <input
              type="text"
              id="make"
              name="make"
              value={formData.make}
              onChange={handleChange}
              className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
              placeholder="e.g., Honda"
            />
            <p className="mt-1 text-xs text-gray-500">Optional</p>
          </div>
        </div>

        <div>
          <label htmlFor="model" className="block text-sm font-medium text-gray-700">
            Model
          </label>
          <div className="mt-1">
            <input
              type="text"
              id="model"
              name="model"
              value={formData.model}
              onChange={handleChange}
              className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
              placeholder="e.g., Civic"
            />
            <p className="mt-1 text-xs text-gray-500">Optional</p>
          </div>
        </div>
      </div>

      {/* Year and Fuel Type */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2">
        <div>
          <label htmlFor="year" className="block text-sm font-medium text-gray-700">
            Year
          </label>
          <div className="mt-1">
            <input
              type="number"
              id="year"
              name="year"
              value={formData.year}
              onChange={handleChange}
              min="1900"
              max="2100"
              className={`appearance-none block w-full px-3 py-2 border ${
                errors.year ? 'border-red-300' : 'border-gray-300'
              } rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm`}
              placeholder="e.g., 2020"
            />
            {errors.year && (
              <p className="mt-2 text-sm text-red-600">{errors.year}</p>
            )}
            <p className="mt-1 text-xs text-gray-500">Optional</p>
          </div>
        </div>

        <div>
          <label htmlFor="fuel_type" className="block text-sm font-medium text-gray-700">
            Fuel Type
          </label>
          <div className="mt-1">
            <input
              type="text"
              id="fuel_type"
              name="fuel_type"
              value={formData.fuel_type}
              onChange={handleChange}
              className="appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
              placeholder="e.g., Regular Unleaded"
            />
            <p className="mt-1 text-xs text-gray-500">Optional</p>
          </div>
        </div>
      </div>

      {/* Form actions */}
      <div className="flex justify-end space-x-3 pt-4 border-t border-gray-200">
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            disabled={isSubmitting}
            className="px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Cancel
          </button>
        )}
        <button
          type="submit"
          disabled={isSubmitting}
          className={`px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 ${
            isSubmitting ? 'opacity-50 cursor-not-allowed' : ''
          }`}
        >
          {isSubmitting ? (isEditMode ? 'Updating...' : 'Adding...') : submitLabel}
        </button>
      </div>
    </form>
  );
}

export default VehicleForm;
