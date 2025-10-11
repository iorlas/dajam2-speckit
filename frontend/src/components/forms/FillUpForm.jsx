/**
 * Fill-up form component with all required fields.
 *
 * Features:
 * - Vehicle selector
 * - Date picker (no future dates)
 * - Odometer reading (km)
 * - Station name
 * - Fuel brand and grade
 * - Quantity (liters)
 * - Total amount (USD)
 * - Optional notes (max 500 chars)
 * - Inline validation
 * - Mobile-responsive
 */

import React, { useState, useEffect } from 'react';

const FillUpForm = ({ vehicles, onSubmit, onCancel, initialData = null, isLoading = false }) => {
  const [formData, setFormData] = useState({
    vehicle_id: initialData?.vehicle_id || '',
    date: initialData?.date || new Date().toISOString().split('T')[0],
    odometer_reading: initialData?.odometer_reading || '',
    station_name: initialData?.station_name || '',
    fuel_brand: initialData?.fuel_brand || '',
    fuel_grade: initialData?.fuel_grade || '',
    quantity_liters: initialData?.quantity_liters || '',
    total_amount_usd: initialData?.total_amount_usd || '',
    notes: initialData?.notes || '',
  });

  const [errors, setErrors] = useState({});
  const [touched, setTouched] = useState({});

  // Set default vehicle if only one exists
  useEffect(() => {
    if (!formData.vehicle_id && vehicles && vehicles.length === 1) {
      setFormData(prev => ({ ...prev, vehicle_id: vehicles[0].id }));
    }
  }, [vehicles, formData.vehicle_id]);

  // Validate field
  const validateField = (name, value) => {
    switch (name) {
      case 'vehicle_id':
        return !value ? 'Please select a vehicle' : '';

      case 'date':
        if (!value) return 'Date is required';
        const selectedDate = new Date(value);
        const today = new Date();
        today.setHours(23, 59, 59, 999); // End of today
        if (selectedDate > today) return 'Date cannot be in the future';
        return '';

      case 'odometer_reading':
        if (!value) return 'Odometer reading is required';
        const odometer = Number(value);
        if (isNaN(odometer) || odometer < 0) return 'Must be a non-negative number';
        if (!Number.isInteger(odometer)) return 'Must be a whole number';
        return '';

      case 'station_name':
        return !value || value.trim() === '' ? 'Station name is required' : '';

      case 'fuel_brand':
        return !value || value.trim() === '' ? 'Fuel brand is required' : '';

      case 'fuel_grade':
        return !value || value.trim() === '' ? 'Fuel grade is required' : '';

      case 'quantity_liters':
        if (!value) return 'Fuel quantity is required';
        const quantity = Number(value);
        if (isNaN(quantity) || quantity <= 0) return 'Must be greater than 0';
        return '';

      case 'total_amount_usd':
        if (!value) return 'Total amount is required';
        const amount = Number(value);
        if (isNaN(amount) || amount <= 0) return 'Must be greater than 0';
        return '';

      case 'notes':
        if (value && value.length > 500) return 'Notes cannot exceed 500 characters';
        return '';

      default:
        return '';
    }
  };

  // Handle field change
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));

    // Validate on change if field was touched
    if (touched[name]) {
      setErrors(prev => ({ ...prev, [name]: validateField(name, value) }));
    }
  };

  // Handle field blur
  const handleBlur = (e) => {
    const { name, value } = e.target;
    setTouched(prev => ({ ...prev, [name]: true }));
    setErrors(prev => ({ ...prev, [name]: validateField(name, value) }));
  };

  // Validate all fields
  const validateForm = () => {
    const newErrors = {};
    Object.keys(formData).forEach(key => {
      if (key !== 'notes') { // Notes is optional
        const error = validateField(key, formData[key]);
        if (error) newErrors[key] = error;
      }
    });
    setErrors(newErrors);
    setTouched(Object.keys(formData).reduce((acc, key) => ({ ...acc, [key]: true }), {}));
    return Object.keys(newErrors).length === 0;
  };

  // Handle form submit
  const handleSubmit = (e) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    // Convert string values to numbers for API
    const submitData = {
      ...formData,
      vehicle_id: Number(formData.vehicle_id),
      odometer_reading: Number(formData.odometer_reading),
      quantity_liters: Number(formData.quantity_liters),
      total_amount_usd: Number(formData.total_amount_usd),
      notes: formData.notes.trim() || null,
    };

    onSubmit(submitData);
  };

  // Calculate unit price preview
  const getUnitPrice = () => {
    const quantity = Number(formData.quantity_liters);
    const amount = Number(formData.total_amount_usd);
    if (quantity > 0 && amount > 0) {
      return (amount / quantity).toFixed(2);
    }
    return null;
  };

  const unitPrice = getUnitPrice();

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Vehicle Selector */}
      <div>
        <label htmlFor="vehicle_id" className="block text-sm font-medium text-gray-700">
          Vehicle <span className="text-red-500">*</span>
        </label>
        <select
          id="vehicle_id"
          name="vehicle_id"
          value={formData.vehicle_id}
          onChange={handleChange}
          onBlur={handleBlur}
          disabled={isLoading}
          className={`mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm ${
            errors.vehicle_id && touched.vehicle_id ? 'border-red-500' : ''
          }`}
        >
          <option value="">Select a vehicle</option>
          {vehicles && vehicles.map(vehicle => (
            <option key={vehicle.id} value={vehicle.id}>
              {vehicle.name}
            </option>
          ))}
        </select>
        {errors.vehicle_id && touched.vehicle_id && (
          <p className="mt-1 text-sm text-red-600">{errors.vehicle_id}</p>
        )}
      </div>

      {/* Date */}
      <div>
        <label htmlFor="date" className="block text-sm font-medium text-gray-700">
          Date <span className="text-red-500">*</span>
        </label>
        <input
          type="date"
          id="date"
          name="date"
          value={formData.date}
          onChange={handleChange}
          onBlur={handleBlur}
          max={new Date().toISOString().split('T')[0]}
          disabled={isLoading}
          className={`mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm ${
            errors.date && touched.date ? 'border-red-500' : ''
          }`}
        />
        {errors.date && touched.date && (
          <p className="mt-1 text-sm text-red-600">{errors.date}</p>
        )}
      </div>

      {/* Odometer Reading */}
      <div>
        <label htmlFor="odometer_reading" className="block text-sm font-medium text-gray-700">
          Odometer Reading (km) <span className="text-red-500">*</span>
        </label>
        <input
          type="number"
          id="odometer_reading"
          name="odometer_reading"
          value={formData.odometer_reading}
          onChange={handleChange}
          onBlur={handleBlur}
          min="0"
          step="1"
          disabled={isLoading}
          className={`mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm ${
            errors.odometer_reading && touched.odometer_reading ? 'border-red-500' : ''
          }`}
          placeholder="45000"
        />
        {errors.odometer_reading && touched.odometer_reading && (
          <p className="mt-1 text-sm text-red-600">{errors.odometer_reading}</p>
        )}
      </div>

      {/* Station Name */}
      <div>
        <label htmlFor="station_name" className="block text-sm font-medium text-gray-700">
          Station Name <span className="text-red-500">*</span>
        </label>
        <input
          type="text"
          id="station_name"
          name="station_name"
          value={formData.station_name}
          onChange={handleChange}
          onBlur={handleBlur}
          maxLength={100}
          disabled={isLoading}
          className={`mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm ${
            errors.station_name && touched.station_name ? 'border-red-500' : ''
          }`}
          placeholder="Shell Downtown"
        />
        {errors.station_name && touched.station_name && (
          <p className="mt-1 text-sm text-red-600">{errors.station_name}</p>
        )}
      </div>

      {/* Fuel Brand and Grade - Side by side on larger screens */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2">
        {/* Fuel Brand */}
        <div>
          <label htmlFor="fuel_brand" className="block text-sm font-medium text-gray-700">
            Fuel Brand <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            id="fuel_brand"
            name="fuel_brand"
            value={formData.fuel_brand}
            onChange={handleChange}
            onBlur={handleBlur}
            maxLength={50}
            disabled={isLoading}
            className={`mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm ${
              errors.fuel_brand && touched.fuel_brand ? 'border-red-500' : ''
            }`}
            placeholder="Shell"
          />
          {errors.fuel_brand && touched.fuel_brand && (
            <p className="mt-1 text-sm text-red-600">{errors.fuel_brand}</p>
          )}
        </div>

        {/* Fuel Grade */}
        <div>
          <label htmlFor="fuel_grade" className="block text-sm font-medium text-gray-700">
            Fuel Grade <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            id="fuel_grade"
            name="fuel_grade"
            value={formData.fuel_grade}
            onChange={handleChange}
            onBlur={handleBlur}
            maxLength={50}
            disabled={isLoading}
            className={`mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm ${
              errors.fuel_grade && touched.fuel_grade ? 'border-red-500' : ''
            }`}
            placeholder="Regular"
          />
          {errors.fuel_grade && touched.fuel_grade && (
            <p className="mt-1 text-sm text-red-600">{errors.fuel_grade}</p>
          )}
        </div>
      </div>

      {/* Quantity and Amount - Side by side on larger screens */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2">
        {/* Quantity */}
        <div>
          <label htmlFor="quantity_liters" className="block text-sm font-medium text-gray-700">
            Fuel Quantity (liters) <span className="text-red-500">*</span>
          </label>
          <input
            type="number"
            id="quantity_liters"
            name="quantity_liters"
            value={formData.quantity_liters}
            onChange={handleChange}
            onBlur={handleBlur}
            min="0.01"
            step="0.01"
            disabled={isLoading}
            className={`mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm ${
              errors.quantity_liters && touched.quantity_liters ? 'border-red-500' : ''
            }`}
            placeholder="40.00"
          />
          {errors.quantity_liters && touched.quantity_liters && (
            <p className="mt-1 text-sm text-red-600">{errors.quantity_liters}</p>
          )}
        </div>

        {/* Total Amount */}
        <div>
          <label htmlFor="total_amount_usd" className="block text-sm font-medium text-gray-700">
            Total Amount (USD) <span className="text-red-500">*</span>
          </label>
          <input
            type="number"
            id="total_amount_usd"
            name="total_amount_usd"
            value={formData.total_amount_usd}
            onChange={handleChange}
            onBlur={handleBlur}
            min="0.01"
            step="0.01"
            disabled={isLoading}
            className={`mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm ${
              errors.total_amount_usd && touched.total_amount_usd ? 'border-red-500' : ''
            }`}
            placeholder="50.00"
          />
          {errors.total_amount_usd && touched.total_amount_usd && (
            <p className="mt-1 text-sm text-red-600">{errors.total_amount_usd}</p>
          )}
        </div>
      </div>

      {/* Unit Price Preview */}
      {unitPrice && (
        <div className="rounded-md bg-blue-50 p-4">
          <div className="flex">
            <div className="flex-shrink-0">
              <span className="text-blue-600">ℹ️</span>
            </div>
            <div className="ml-3">
              <p className="text-sm text-blue-700">
                Unit price: <span className="font-semibold">${unitPrice}/L</span>
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Notes */}
      <div>
        <label htmlFor="notes" className="block text-sm font-medium text-gray-700">
          Notes (optional)
        </label>
        <textarea
          id="notes"
          name="notes"
          value={formData.notes}
          onChange={handleChange}
          onBlur={handleBlur}
          maxLength={500}
          rows={3}
          disabled={isLoading}
          className={`mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm ${
            errors.notes && touched.notes ? 'border-red-500' : ''
          }`}
          placeholder="Any additional notes about this fill-up..."
        />
        <p className="mt-1 text-sm text-gray-500">
          {formData.notes.length}/500 characters
        </p>
        {errors.notes && touched.notes && (
          <p className="mt-1 text-sm text-red-600">{errors.notes}</p>
        )}
      </div>

      {/* Form Actions */}
      <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            disabled={isLoading}
            className="w-full sm:w-auto px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Cancel
          </button>
        )}
        <button
          type="submit"
          disabled={isLoading}
          className="w-full sm:w-auto px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isLoading ? 'Saving...' : (initialData ? 'Update Fill-Up' : 'Add Fill-Up')}
        </button>
      </div>
    </form>
  );
};

export default FillUpForm;
