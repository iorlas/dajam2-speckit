import Layout from '../components/layout/Layout';

export default function Privacy() {
  return (
    <Layout>
      <div className="max-w-4xl mx-auto py-8 px-4">
        <h1 className="text-3xl font-bold text-gray-900 mb-6">Privacy Policy</h1>

        <div className="prose prose-sm max-w-none">
          <p className="text-gray-600 mb-6">
            <strong>Last Updated:</strong> October 2025
          </p>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">1. Introduction</h2>
            <p className="text-gray-700 mb-4">
              This Privacy Policy explains how the Fuel Tracker MVP ("we," "us," or "the Service") collects, uses, and protects your personal information. We are committed to protecting your privacy and ensuring you have a positive experience using our application.
            </p>
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">2. Information We Collect</h2>
            <p className="text-gray-700 mb-4">
              The Fuel Tracker MVP operates on a local-first architecture. We collect and store the following information:
            </p>

            <h3 className="text-xl font-semibold text-gray-900 mt-6 mb-3">Account Information</h3>
            <ul className="list-disc pl-6 text-gray-700 mb-4">
              <li>Email address (used for account identification and authentication)</li>
              <li>Password (stored as a cryptographic hash, never in plain text)</li>
              <li>Display name (optional)</li>
              <li>User preferences (distance units, volume units, timezone)</li>
            </ul>

            <h3 className="text-xl font-semibold text-gray-900 mt-6 mb-3">Vehicle Data</h3>
            <ul className="list-disc pl-6 text-gray-700 mb-4">
              <li>Vehicle name, make, model, year, and fuel type</li>
              <li>Creation and modification timestamps</li>
            </ul>

            <h3 className="text-xl font-semibold text-gray-900 mt-6 mb-3">Fill-Up Data</h3>
            <ul className="list-disc pl-6 text-gray-700 mb-4">
              <li>Date and time of fill-up</li>
              <li>Odometer reading</li>
              <li>Station name and fuel brand</li>
              <li>Fuel grade, quantity, and total cost</li>
              <li>Optional notes</li>
            </ul>
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">3. How We Use Your Information</h2>
            <p className="text-gray-700 mb-4">
              We use your information solely for the following purposes:
            </p>
            <ul className="list-disc pl-6 text-gray-700 mb-4">
              <li>To provide and maintain the Service</li>
              <li>To authenticate your account and manage sessions</li>
              <li>To calculate fuel consumption metrics and statistics</li>
              <li>To display your data in your preferred units</li>
              <li>To enable data export functionality</li>
            </ul>
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">4. Data Storage and Security</h2>
            <p className="text-gray-700 mb-4">
              Your data is stored using industry-standard security practices:
            </p>
            <ul className="list-disc pl-6 text-gray-700 mb-4">
              <li>Passwords are hashed using bcrypt before storage</li>
              <li>Sessions use HTTP-only cookies to prevent XSS attacks</li>
              <li>All database queries enforce tenant isolation (you can only access your own data)</li>
              <li>Data is stored locally in your specified database (SQLite or PostgreSQL)</li>
            </ul>
            <p className="text-gray-700 mb-4">
              <strong>Important:</strong> As a local-first application, you are responsible for the security and backup of your database. We recommend:
            </p>
            <ul className="list-disc pl-6 text-gray-700 mb-4">
              <li>Regularly backing up your database</li>
              <li>Using strong, unique passwords</li>
              <li>Keeping your system and dependencies updated</li>
              <li>Restricting access to your database</li>
            </ul>
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">5. Data Sharing and Third Parties</h2>
            <p className="text-gray-700 mb-4">
              <strong>We do not share, sell, or transfer your data to third parties.</strong>
            </p>
            <p className="text-gray-700 mb-4">
              The Fuel Tracker MVP is a local-first application, meaning:
            </p>
            <ul className="list-disc pl-6 text-gray-700 mb-4">
              <li>Your data stays on your local system or your specified database</li>
              <li>No external services are used for data processing or storage</li>
              <li>No analytics or tracking services are integrated</li>
              <li>No third-party APIs are called with your data</li>
            </ul>
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">6. Your Data Rights</h2>
            <p className="text-gray-700 mb-4">
              You have complete control over your data:
            </p>
            <ul className="list-disc pl-6 text-gray-700 mb-4">
              <li><strong>Access:</strong> You can view all your data through the application interface</li>
              <li><strong>Export:</strong> You can download all your data as a CSV file at any time through the Settings page</li>
              <li><strong>Update:</strong> You can edit your vehicles, fill-ups, and preferences at any time</li>
              <li><strong>Delete:</strong> You can permanently delete individual fill-ups, vehicles, or your entire account</li>
            </ul>
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">7. Account Deletion</h2>
            <p className="text-gray-700 mb-4">
              You can delete your account at any time through the Settings page. Account deletion is permanent and irreversible. When you delete your account:
            </p>
            <ul className="list-disc pl-6 text-gray-700 mb-4">
              <li>All your personal information is deleted immediately</li>
              <li>All your vehicles are deleted</li>
              <li>All your fill-up records are deleted</li>
              <li>Your session is invalidated</li>
              <li>You will not be able to recover this data</li>
            </ul>
            <p className="text-gray-700 mb-4">
              <strong>Recommendation:</strong> Export your data before deleting your account if you want to keep a copy.
            </p>
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">8. Cookies and Session Management</h2>
            <p className="text-gray-700 mb-4">
              The Service uses HTTP-only session cookies for authentication purposes. These cookies:
            </p>
            <ul className="list-disc pl-6 text-gray-700 mb-4">
              <li>Are essential for the Service to function</li>
              <li>Are not accessible via JavaScript (HTTP-only flag)</li>
              <li>Expire when you sign out or close your browser</li>
              <li>Do not track your activity across other websites</li>
            </ul>
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">9. Children's Privacy</h2>
            <p className="text-gray-700 mb-4">
              The Service is not intended for use by children under the age of 13. We do not knowingly collect personal information from children under 13. If you believe we have inadvertently collected such information, please contact us immediately.
            </p>
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">10. Changes to Privacy Policy</h2>
            <p className="text-gray-700 mb-4">
              We may update this Privacy Policy from time to time. We will notify you of any changes by updating the "Last Updated" date at the top of this policy. We encourage you to review this Privacy Policy periodically for any changes.
            </p>
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">11. Data Retention</h2>
            <p className="text-gray-700 mb-4">
              We retain your data for as long as your account is active. You can delete your data at any time through the Settings page. After account deletion, your data is immediately removed from the database.
            </p>
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">12. Contact Information</h2>
            <p className="text-gray-700 mb-4">
              If you have any questions about this Privacy Policy or how we handle your data, please contact us through the project repository or documentation.
            </p>
          </section>

          <div className="mt-12 p-6 bg-blue-50 border border-blue-200 rounded-md">
            <p className="text-sm text-blue-900">
              <strong>Note:</strong> This is a sample Privacy Policy for the Fuel Tracker MVP. In a production environment, you should have this policy reviewed by legal counsel to ensure it meets your specific requirements and complies with applicable privacy laws (GDPR, CCPA, etc.) in your jurisdiction.
            </p>
          </div>
        </div>
      </div>
    </Layout>
  );
}
