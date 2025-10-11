/**
 * Empty State Component
 *
 * T122: Displays empty state message when no data is available
 * Provides guidance on what users need to do
 */

import React from 'react';
import { Link } from 'react-router-dom';

const EmptyState = ({
  icon = '📊',
  title = 'No Data Available',
  message = 'There is no data to display for the selected period.',
  actionText = 'Add Fill-Up',
  actionLink = '/add-fillup',
  showAction = true
}) => {
  return (
    <div className="bg-white rounded-lg shadow p-12 text-center">
      <div className="text-6xl mb-4">{icon}</div>
      <h3 className="text-xl font-semibold text-gray-800 mb-2">
        {title}
      </h3>
      <p className="text-gray-600 mb-6 max-w-md mx-auto">
        {message}
      </p>
      {showAction && actionLink && (
        <Link
          to={actionLink}
          className="inline-block px-6 py-3 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 transition-colors"
        >
          {actionText}
        </Link>
      )}
    </div>
  );
};

export default EmptyState;
