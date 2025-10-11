/**
 * Landing Page Component
 *
 * Fancy landing page for non-authenticated users
 * Features:
 * - Hero section with CTA
 * - Key features showcase
 * - How it works section
 * - Call to action
 */

import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

export function Landing() {
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();

  // Redirect to dashboard if already authenticated
  React.useEffect(() => {
    if (isAuthenticated) {
      navigate('/');
    }
  }, [isAuthenticated, navigate]);

  return (
    <div className="min-h-screen bg-gradient-to-b from-blue-50 to-white">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-2">
              <span className="text-2xl">⛽</span>
              <span className="text-xl font-bold text-gray-900">Fuel Tracker</span>
            </div>
            <div className="flex items-center space-x-4">
              <Link
                to="/signin"
                className="px-4 py-2 text-sm font-medium text-gray-700 hover:text-gray-900"
              >
                Sign In
              </Link>
              <Link
                to="/signup"
                className="px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
              >
                Get Started
              </Link>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 text-center">
        <div className="max-w-3xl mx-auto">
          <h1 className="text-5xl font-bold text-gray-900 mb-6">
            Track Your Fuel. Save Money. Drive Smarter.
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            The simple and powerful way to monitor your vehicle's fuel consumption,
            track expenses, and optimize your driving efficiency.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              to="/signup"
              className="px-8 py-4 bg-blue-600 text-white text-lg font-semibold rounded-lg hover:bg-blue-700 transition-colors shadow-lg hover:shadow-xl"
            >
              Start Tracking Free
            </Link>
            <a
              href="#features"
              className="px-8 py-4 bg-white text-blue-600 text-lg font-semibold rounded-lg hover:bg-gray-50 transition-colors shadow-lg border-2 border-blue-600"
            >
              Learn More
            </a>
          </div>
        </div>

        {/* Hero Visual */}
        <div className="mt-16 relative">
          <div className="bg-white rounded-2xl shadow-2xl p-8 max-w-4xl mx-auto">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="bg-blue-50 rounded-lg p-6 text-center">
                <div className="text-3xl mb-2">📊</div>
                <div className="text-2xl font-bold text-blue-600">8.5</div>
                <div className="text-sm text-gray-600">L/100km</div>
              </div>
              <div className="bg-green-50 rounded-lg p-6 text-center">
                <div className="text-3xl mb-2">💵</div>
                <div className="text-2xl font-bold text-green-600">$1.45</div>
                <div className="text-sm text-gray-600">per liter</div>
              </div>
              <div className="bg-purple-50 rounded-lg p-6 text-center">
                <div className="text-3xl mb-2">💰</div>
                <div className="text-2xl font-bold text-purple-600">$487</div>
                <div className="text-sm text-gray-600">total spent</div>
              </div>
              <div className="bg-orange-50 rounded-lg p-6 text-center">
                <div className="text-3xl mb-2">🚗</div>
                <div className="text-2xl font-bold text-orange-600">3,250</div>
                <div className="text-sm text-gray-600">km driven</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="bg-white py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Everything You Need to Track Fuel
            </h2>
            <p className="text-xl text-gray-600">
              Powerful features designed to give you complete control over your fuel expenses
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {/* Feature 1 */}
            <div className="bg-gray-50 rounded-xl p-8 hover:shadow-lg transition-shadow">
              <div className="text-5xl mb-4">📝</div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">
                Easy Fill-Up Logging
              </h3>
              <p className="text-gray-600">
                Quickly record each fill-up with date, odometer reading, fuel amount,
                and cost. Simple and intuitive interface.
              </p>
            </div>

            {/* Feature 2 */}
            <div className="bg-gray-50 rounded-xl p-8 hover:shadow-lg transition-shadow">
              <div className="text-5xl mb-4">📊</div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">
                Smart Analytics
              </h3>
              <p className="text-gray-600">
                Get insights into your fuel consumption trends, average costs,
                and driving patterns with beautiful charts.
              </p>
            </div>

            {/* Feature 3 */}
            <div className="bg-gray-50 rounded-xl p-8 hover:shadow-lg transition-shadow">
              <div className="text-5xl mb-4">🚗</div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">
                Multiple Vehicles
              </h3>
              <p className="text-gray-600">
                Track fuel for all your vehicles in one place. Compare efficiency
                across different cars, trucks, or motorcycles.
              </p>
            </div>

            {/* Feature 4 */}
            <div className="bg-gray-50 rounded-xl p-8 hover:shadow-lg transition-shadow">
              <div className="text-5xl mb-4">🌍</div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">
                Metric & Imperial
              </h3>
              <p className="text-gray-600">
                Switch between km/L and MPG, kilometers and miles.
                Works perfectly with your preferred units.
              </p>
            </div>

            {/* Feature 5 */}
            <div className="bg-gray-50 rounded-xl p-8 hover:shadow-lg transition-shadow">
              <div className="text-5xl mb-4">📈</div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">
                Brand Comparison
              </h3>
              <p className="text-gray-600">
                Compare fuel efficiency and costs across different vehicle makes
                and models in your fleet.
              </p>
            </div>

            {/* Feature 6 */}
            <div className="bg-gray-50 rounded-xl p-8 hover:shadow-lg transition-shadow">
              <div className="text-5xl mb-4">💾</div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">
                Export Your Data
              </h3>
              <p className="text-gray-600">
                Download your complete fuel history as CSV for your records,
                tax purposes, or further analysis.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 bg-gradient-to-b from-white to-blue-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              How It Works
            </h2>
            <p className="text-xl text-gray-600">
              Start tracking in three simple steps
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="bg-blue-600 text-white w-16 h-16 rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4">
                1
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">
                Add Your Vehicle
              </h3>
              <p className="text-gray-600">
                Enter your vehicle details - make, model, year, and give it a name.
              </p>
            </div>

            <div className="text-center">
              <div className="bg-blue-600 text-white w-16 h-16 rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4">
                2
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">
                Log Your Fill-Ups
              </h3>
              <p className="text-gray-600">
                Each time you fuel up, record the odometer, amount, and cost.
              </p>
            </div>

            <div className="text-center">
              <div className="bg-blue-600 text-white w-16 h-16 rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4">
                3
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">
                Track & Optimize
              </h3>
              <p className="text-gray-600">
                View your stats, analyze trends, and make smarter driving decisions.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-blue-600">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-4xl font-bold text-white mb-6">
            Ready to Start Saving on Fuel?
          </h2>
          <p className="text-xl text-blue-100 mb-8">
            Join thousands of drivers who are tracking their fuel and saving money
          </p>
          <Link
            to="/signup"
            className="inline-block px-8 py-4 bg-white text-blue-600 text-lg font-semibold rounded-lg hover:bg-gray-100 transition-colors shadow-xl"
          >
            Create Free Account
          </Link>
          <p className="text-blue-100 mt-4 text-sm">
            No credit card required • Free forever
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-400 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="flex items-center space-x-2 mb-4 md:mb-0">
              <span className="text-2xl">⛽</span>
              <span className="text-xl font-bold text-white">Fuel Tracker</span>
            </div>
            <div className="flex space-x-6">
              <Link to="/privacy" className="hover:text-white transition-colors">
                Privacy Policy
              </Link>
              <Link to="/terms" className="hover:text-white transition-colors">
                Terms of Service
              </Link>
            </div>
          </div>
          <div className="text-center mt-6 text-sm">
            <p>© {new Date().getFullYear()} Fuel Tracker. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default Landing;
