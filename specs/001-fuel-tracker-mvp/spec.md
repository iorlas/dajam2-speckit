# Feature Specification: Fuel Tracker MVP

**Feature Branch**: `001-fuel-tracker-mvp`
**Created**: 2025-10-11
**Status**: Draft
**Input**: User description: "Fuel Tracker MVP - A web application for drivers to record fuel fill-ups and analyze consumption and costs over time"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Account Creation and First Vehicle Setup (Priority: P1)

A new driver visits the application, creates an account with email/password, and adds their first vehicle to start tracking fuel consumption.

**Why this priority**: Without authentication and vehicle setup, no other features can be used. This is the foundation for all subsequent functionality.

**Independent Test**: Can be fully tested by creating an account, signing in, adding a vehicle with required details (name/label), and verifying the vehicle appears in the user's vehicle list. Delivers the ability for users to establish their presence in the system.

**Acceptance Scenarios**:

1. **Given** a new visitor on the landing page, **When** they click sign up, enter a valid unused email and a password with at least 8 characters including 1 letter and 1 number, **Then** an account is created and they are signed into the application
2. **Given** an authenticated user with no vehicles, **When** they add a vehicle with a required name/label (optionally: make, model, year, fuel type), **Then** the vehicle is saved and appears in their vehicle list
3. **Given** an existing user with credentials, **When** they sign in with correct email and password, **Then** they are authenticated and see their dashboard
4. **Given** an authenticated user, **When** they sign out, **Then** their session is terminated and they return to the landing page

---

### User Story 2 - Recording First Fill-Up (Priority: P1)

A driver with at least one vehicle records their first fuel fill-up, establishing a baseline odometer reading and date for future consumption calculations.

**Why this priority**: The first fill-up establishes the baseline data point required for all subsequent consumption and cost tracking. Without this, the core value proposition cannot be delivered.

**Independent Test**: Can be fully tested by signing in, selecting a vehicle, entering fill-up details (date, odometer, station, brand, grade, liters, total cost), and verifying the entry is saved and visible in history. Delivers the fundamental tracking capability.

**Acceptance Scenarios**:

1. **Given** an authenticated user with at least one vehicle, **When** they create a fill-up entry with all required fields (vehicle, date, odometer reading, station name, fuel brand, fuel grade, quantity in liters, total amount paid, optional notes up to 500 chars), **Then** the entry is saved as a baseline and appears in their fill-up history
2. **Given** a user entering fill-up data, **When** they provide negative or zero liters or amount, **Then** the system prevents submission and displays an error message
3. **Given** a user entering fill-up data, **When** they provide a future date beyond today, **Then** the system prevents submission and displays an error message

---

### User Story 3 - Recording Subsequent Fill-Ups and Viewing Metrics (Priority: P1)

A driver records additional fill-ups for their vehicle and views automatically calculated consumption and cost metrics between fill-ups.

**Why this priority**: This is where the core value proposition is realized—users see meaningful insights about their fuel consumption, efficiency, and costs. Without this, the app is just a data entry tool with no analytical value.

**Independent Test**: Can be fully tested by adding a second fill-up with a higher odometer reading than the first, then viewing the automatically calculated per-fill metrics (distance traveled, unit price, consumption, cost per km). Delivers actionable insights from tracked data.

**Acceptance Scenarios**:

1. **Given** a vehicle with one existing fill-up, **When** a user adds a second fill-up with an odometer reading greater than the previous entry, **Then** the system calculates and displays distance since last fill-up, unit price per liter, consumption (L/100km), and cost per km
2. **Given** a user adding a second fill-up, **When** they enter an odometer reading less than or equal to the previous entry for the same vehicle, **Then** the system prevents submission and displays an error message
3. **Given** a vehicle with multiple fill-ups, **When** a user views their fill-up history, **Then** all entries are displayed sorted by date descending with calculated metrics for each entry after the baseline

---

### User Story 4 - Dashboard Overview with Rolling Averages (Priority: P2)

A driver views their dashboard to see summary statistics and charts for fuel consumption and costs over a selected time period (last 30 days, 90 days, year-to-date, or custom range).

**Why this priority**: The dashboard provides at-a-glance insights and trend visualization, making it easy for users to understand their fuel spending patterns without diving into detailed history. This enhances user engagement but requires existing fill-up data to be meaningful.

**Independent Test**: Can be fully tested by creating multiple fill-ups spanning different time periods, then viewing the dashboard with different period selections (30/90 days, year-to-date, custom range) and verifying that summary cards and charts update accordingly. Delivers consolidated insights at a glance.

**Acceptance Scenarios**:

1. **Given** a user with multiple fill-ups over different dates, **When** they view the dashboard with "last 30 days" selected, **Then** they see cards displaying rolling average consumption, rolling average cost per liter, total spend, total distance, average cost per km, and average distance per day for that period
2. **Given** a user on the dashboard, **When** they change the period selector to "last 90 days" or "year-to-date" or a custom date range, **Then** all cards and charts update to reflect the selected period
3. **Given** a user with multiple vehicles, **When** they select a specific vehicle in the dashboard vehicle selector, **Then** all statistics and charts show data only for that vehicle
4. **Given** a user with multiple vehicles, **When** they select "all vehicles" in the dashboard vehicle selector, **Then** all statistics and charts aggregate data across all their vehicles
5. **Given** a user viewing the dashboard, **When** the selected date range has no fill-up data, **Then** the dashboard displays an empty-state message indicating no data available for the selected period
6. **Given** a user on the dashboard, **When** they view the cost per liter over time chart, **Then** the chart displays a line graph showing how cost per liter has changed over the selected period
7. **Given** a user on the dashboard, **When** they view the consumption over time chart, **Then** the chart displays a line graph showing consumption trends (L/100km or MPG based on user preference) over the selected period

---

### User Story 5 - Brand and Grade Comparison Analysis (Priority: P2)

A driver views detailed statistics comparing fuel consumption and costs across different fuel brands and grades to identify the most cost-effective options.

**Why this priority**: This feature provides actionable insights for cost optimization by helping users identify which brands or fuel grades deliver better value. It builds on existing data but is not essential for basic tracking.

**Independent Test**: Can be fully tested by creating fill-ups with different brands and grades, then viewing the brand/grade comparison page and verifying that the table shows average cost per liter, average consumption, and number of fill-ups for each brand and grade combination. Delivers comparative insights for informed purchasing decisions.

**Acceptance Scenarios**:

1. **Given** a user with fill-ups from multiple brands and grades, **When** they view the brand/grade comparison statistics page, **Then** they see a table displaying for each brand: average cost per liter, average consumption (L/100km or MPG), and number of fill-ups
2. **Given** a user viewing brand/grade statistics, **When** they have fill-ups from multiple grades within the same brand, **Then** each brand-grade combination is displayed as a separate row with its own statistics
3. **Given** a user viewing brand/grade statistics, **When** their data changes (new fill-ups added, existing ones edited or deleted), **Then** the statistics update immediately to reflect the changes

---

### User Story 6 - Managing Multiple Vehicles (Priority: P2)

A driver who owns multiple vehicles adds, edits, and switches between vehicles to track fuel data separately for each one.

**Why this priority**: Multi-vehicle support is a key differentiator mentioned in the MVP scope, but individual drivers can use the core tracking features with just one vehicle. This extends the app's usefulness to households with multiple cars.

**Independent Test**: Can be fully tested by adding a second vehicle, recording fill-ups for each vehicle separately, then using the vehicle selector to view data for each vehicle independently and verifying that statistics are correctly scoped per vehicle. Delivers multi-vehicle tracking capability.

**Acceptance Scenarios**:

1. **Given** an authenticated user, **When** they add a new vehicle with required name/label (and optional make, model, year, fuel type), **Then** the vehicle is added to their account and appears in all vehicle selector dropdowns
2. **Given** a user with multiple vehicles, **When** they edit a vehicle's details (name, make, model, year, fuel type), **Then** the changes are saved and reflected throughout the application
3. **Given** a user with a vehicle that has no associated fill-ups, **When** they delete that vehicle, **Then** the vehicle is permanently removed from their account
4. **Given** a user with a vehicle that has associated fill-ups, **When** they attempt to delete that vehicle, **Then** the system either prevents deletion with a warning message or deletes the vehicle along with all associated fill-up data (with a clear warning before confirmation)

---

### User Story 7 - Customizing User Preferences and Units (Priority: P3)

A driver customizes their profile settings including display name, preferred currency, distance units (km/mi), volume units (L/gal), and timezone to match their preferences and location.

**Why this priority**: User preferences enhance the experience by presenting data in familiar units and formats, but the app functions perfectly well with default metric units. This is a quality-of-life improvement rather than core functionality.

**Independent Test**: Can be fully tested by changing unit preferences (km to mi, L to gal) in settings and verifying that all displayed statistics, charts, and labels throughout the app update to show data in the selected units without altering the underlying stored data. Delivers personalization.

**Acceptance Scenarios**:

1. **Given** an authenticated user, **When** they update their profile with a display name, preferred currency (ISO code), preferred distance unit (km or mi), preferred volume unit (L or gal), and timezone, **Then** the settings are saved and applied throughout the application
2. **Given** a user with data stored in metric units, **When** they change their preferred distance unit from km to miles and volume unit from liters to gallons, **Then** all consumption metrics switch from L/100km to MPG, all distances display in miles, all volumes display in gallons, using correct conversion factors (1 US gallon = 3.78541 L, 1 mile = 1.60934 km)
3. **Given** a user viewing statistics in imperial units, **When** they switch back to metric units in settings, **Then** all data displays correctly in metric units again
4. **Given** a user with a preferred currency set, **When** they view cost data throughout the app, **Then** all currency amounts are formatted according to that currency with appropriate symbols and 2 decimal places

---

### User Story 8 - Editing and Deleting Fill-Up Entries (Priority: P3)

A driver corrects mistakes or removes incorrect fill-up entries, with the system automatically recalculating all affected metrics and statistics.

**Why this priority**: Error correction is important for data integrity, but most users will enter data correctly the first time. This is a maintenance feature that handles exceptions rather than primary workflows.

**Independent Test**: Can be fully tested by creating multiple fill-ups, editing one in the middle of the sequence (changing odometer or date), and verifying that all derived metrics and statistics are recalculated correctly. Then delete an entry and verify that distance calculations between adjacent entries are updated. Delivers data integrity and error correction.

**Acceptance Scenarios**:

1. **Given** a user viewing their fill-up history, **When** they edit an existing fill-up and change any field (date, odometer, liters, amount, station, brand, grade, notes), **Then** the entry is updated and all derived metrics (distance since last, unit price, consumption, cost per km) and aggregated statistics (rolling averages, all-time averages, per-brand stats) are recalculated
2. **Given** a user who edits a fill-up to have a date earlier than an existing later entry, **When** the edit is saved, **Then** the system re-orders the entries chronologically and recalculates distances and metrics based on the new sequence
3. **Given** a user viewing their fill-up history, **When** they delete a fill-up entry, **Then** the entry is permanently removed, distances between the previous and next entries are recalculated (if applicable), and all statistics update accordingly
4. **Given** a user who deletes the baseline (first) fill-up for a vehicle, **When** the deletion is confirmed, **Then** the next chronological entry becomes the new baseline (with no calculated metrics since there's no previous entry to compare against)

---

### User Story 9 - Filtering and Searching Fill-Up History (Priority: P3)

A driver filters their fill-up history by date range, brand, grade, station, or vehicle to find specific entries or analyze subsets of their data.

**Why this priority**: Filtering enhances usability for users with extensive history but is not essential for core tracking and analysis. Most users can navigate their history without advanced filtering initially.

**Independent Test**: Can be fully tested by creating fill-ups with different attributes (various brands, stations, dates, vehicles), then applying filters and verifying that only matching entries are displayed. Delivers enhanced navigation for large datasets.

**Acceptance Scenarios**:

1. **Given** a user viewing their fill-up history, **When** they apply a date range filter, **Then** only fill-ups within that date range are displayed
2. **Given** a user viewing their fill-up history, **When** they filter by a specific fuel brand, **Then** only fill-ups for that brand are displayed
3. **Given** a user viewing their fill-up history, **When** they filter by a specific fuel grade, **Then** only fill-ups for that grade are displayed
4. **Given** a user viewing their fill-up history, **When** they filter by a specific station name, **Then** only fill-ups from that station are displayed
5. **Given** a user with multiple vehicles viewing history, **When** they filter by a specific vehicle, **Then** only fill-ups for that vehicle are displayed
6. **Given** a user with multiple filters applied, **When** they clear all filters, **Then** the full unfiltered history is displayed again

---

### User Story 10 - Data Export and Account Deletion (Priority: P3)

A driver exports their fuel tracking data to CSV format for external analysis or personal records, or permanently deletes their account and all associated data.

**Why this priority**: Data portability and deletion are important for user trust and GDPR compliance, but these are infrequent operations that don't affect daily usage of the app.

**Independent Test**: Can be fully tested by requesting a data export and verifying a CSV file is generated with all user data (vehicles, fill-ups, settings), or by requesting account deletion and verifying all user data is permanently removed from the system. Delivers data portability and privacy control.

**Acceptance Scenarios**:

1. **Given** an authenticated user with fuel tracking data, **When** they request a data export, **Then** the system generates and downloads a CSV file containing all their vehicles, fill-ups, and profile settings
2. **Given** an authenticated user, **When** they request account deletion and confirm the action, **Then** their account and all associated data (vehicles, fill-ups, profile, authentication records) are permanently deleted from the system
3. **Given** a user who has deleted their account, **When** they attempt to sign in with their previous credentials, **Then** the system indicates the account no longer exists

---

### Edge Cases

- What happens when a user enters a fill-up with a date that falls between two existing entries? System must re-order chronologically and recalculate distances and metrics for the affected sequence.
- What happens when a user has only one fill-up for a vehicle? No metrics can be calculated (no previous entry to compare against); the entry serves as the baseline only.
- What happens when a user deletes a fill-up that is between two other entries? The system must recalculate the distance between the remaining adjacent entries.
- What happens when a user switches unit preferences while viewing a chart or dashboard? All displayed values and labels must update immediately to reflect the new unit system.
- What happens when a user tries to add a fill-up with an odometer reading exactly equal to the previous entry? System should reject this as invalid (distance would be zero, making consumption calculations impossible or misleading).
- What happens when a user has fill-ups from multiple years and selects "year-to-date"? System should show data from January 1 of the current year to today only.
- What happens when a user enters a very high odometer reading (e.g., 999999 km)? System should accept valid high values but may want to warn if the distance since last fill-up is unusually large (e.g., >2000 km) to catch potential data entry errors.
- What happens when currency conversion rates change? Not applicable for MVP—users enter amounts in their chosen currency; no live conversion is performed.
- What happens when a user tries to sign up with an email that already exists? System should display a clear error message indicating the email is already registered and offer a link to sign in or reset password.
- What happens when session expires while user is filling out a form? System should either persist form data and redirect to sign-in, or display a clear message about session expiration.

## Requirements *(mandatory)*

### Functional Requirements

#### Authentication & Account Management

- **FR-001**: System MUST allow new users to sign up with an email address and password
- **FR-002**: System MUST validate that email addresses are properly formatted and unique across all accounts
- **FR-003**: System MUST enforce password policy requiring minimum 8 characters with at least 1 letter and 1 number
- **FR-004**: System MUST allow existing users to sign in with their registered email and password
- **FR-005**: System MUST allow authenticated users to sign out, terminating their session
- **FR-006**: System MUST persist user sessions until explicit logout or session expiration
- **FR-007**: System MUST store passwords using strong one-way hashing (bcrypt, Argon2, or equivalent)
- **FR-008**: System MUST use HTTP-only, Secure session cookies
- **FR-009**: System MUST log authentication events (sign-in, sign-out, failed attempts) with user ID and timestamp

#### User Profile & Settings

- **FR-010**: System MUST allow users to set and update their display name (optional)
- **FR-011**: System MUST allow users to set preferred currency (ISO code, defaulting to locale-based inference)
- **FR-012**: System MUST allow users to set preferred distance unit (kilometers or miles)
- **FR-013**: System MUST allow users to set preferred volume unit (liters or gallons)
- **FR-014**: System MUST allow users to set timezone (defaulting to browser timezone)
- **FR-015**: System MUST store all measurement data in canonical metric units (km, L) regardless of user preferences
- **FR-016**: System MUST convert displayed values to user-preferred units using standard conversion factors (1 US gallon = 3.78541 L, 1 mile = 1.60934 km)
- **FR-017**: System MUST apply unit preference changes across all views (dashboard, history, statistics, charts) without altering stored data

#### Vehicle Management

- **FR-018**: System MUST allow users to add new vehicles with a required name/label
- **FR-019**: System MUST allow users to optionally specify vehicle make, model, year, and fuel type
- **FR-020**: System MUST allow users to edit vehicle details (name, make, model, year, fuel type)
- **FR-021**: System MUST allow users to delete vehicles with appropriate warnings if fill-up data exists
- **FR-022**: System MUST associate each fill-up entry with exactly one vehicle
- **FR-023**: System MUST provide vehicle selector controls in dashboard, history, and statistics views to scope data by vehicle or view all vehicles aggregated

#### Fuel Entry Management

- **FR-024**: System MUST allow users to create fill-up entries with required fields: vehicle, date, odometer reading, station name, fuel brand, fuel grade, quantity in liters, total amount paid
- **FR-025**: System MUST allow users to add optional notes to fill-up entries (max 500 characters)
- **FR-026**: System MUST allow users to edit their own fill-up entries, updating any field
- **FR-027**: System MUST allow users to delete their own fill-up entries
- **FR-028**: System MUST display fill-up history sorted by date in descending order (most recent first)
- **FR-029**: System MUST prevent fill-up entries with negative or zero liters
- **FR-030**: System MUST prevent fill-up entries with negative or zero total amount paid
- **FR-031**: System MUST prevent fill-up entries with dates in the future (beyond current date)
- **FR-032**: System MUST validate that odometer readings for the same vehicle are monotonically increasing when ordered chronologically by date
- **FR-033**: System MUST reject fill-up entries where odometer reading is less than or equal to the most recent previous entry for that vehicle
- **FR-034**: System MUST recalculate derived metrics and statistics when a fill-up is edited or deleted
- **FR-035**: System MUST handle fill-ups entered with dates earlier than existing later entries by re-ordering chronologically and recalculating affected metrics
- **FR-036**: System MUST provide pagination or infinite scroll for fill-up history (25 entries per page recommended)
- **FR-037**: System MUST allow users to filter fill-up history by date range, fuel brand, fuel grade, station name, and vehicle
- **FR-038**: System MUST designate the first fill-up entry for each vehicle as the baseline (no calculated metrics, only stores odometer and date)

#### Derived Metrics & Calculations

- **FR-039**: System MUST calculate distance since last fill-up as: current_odometer - previous_odometer (for the same vehicle)
- **FR-040**: System MUST calculate unit price per liter as: total_amount / liters
- **FR-041**: System MUST calculate consumption in metric view as: (liters / distance_since_last) × 100 (L/100km) when distance > 0
- **FR-042**: System MUST calculate consumption in imperial view as: distance_since_last (in miles) / volume (in gallons) (MPG) when distance > 0
- **FR-043**: System MUST calculate cost per km as: total_amount / distance_since_last when distance > 0
- **FR-044**: System MUST calculate cost per mile when imperial units are selected
- **FR-045**: System MUST skip metric calculations when distance since last fill-up is zero or undefined (baseline entries)
- **FR-046**: System MUST calculate rolling window aggregations (default last 30 days, configurable to 90 days, year-to-date, or custom range) including: average cost per liter, average consumption (L/100km or MPG), average distance per day, average cost per km, total spend, total distance
- **FR-047**: System MUST calculate per-brand and per-grade statistics including: all-time average consumption, all-time average cost per liter, all-time average cost per km, number of fill-ups
- **FR-048**: System MUST display currency values with 2 decimal places using locale-aware formatting
- **FR-049**: System MUST display volume values with 2 decimal places
- **FR-050**: System MUST display prices per liter with 2 decimal places (configurable to 3 if needed)
- **FR-051**: System MUST display efficiency (L/100km) with 1 decimal place
- **FR-052**: System MUST display MPG with 1 decimal place
- **FR-053**: System MUST display distances as integers (km or mi)

#### Statistics & Dashboard

- **FR-054**: System MUST provide an overview dashboard displaying summary cards for: current rolling average consumption, rolling average cost per liter, total spend (selected period), total distance, average cost per km, average distance per day
- **FR-055**: System MUST provide a line chart showing cost per liter over time for the selected period
- **FR-056**: System MUST provide a line chart showing consumption (L/100km or MPG) over time for the selected period
- **FR-057**: System MUST provide period selector controls: last 30 days, last 90 days, year-to-date, custom date range
- **FR-058**: System MUST update all dashboard widgets, cards, and charts when the period or vehicle selection changes
- **FR-059**: System MUST display empty-state messaging when the selected period or vehicle has no fill-up data
- **FR-060**: System MUST provide brand/grade comparison table displaying: brand name, grade name, average cost per liter, average consumption, number of fill-ups
- **FR-061**: System MUST update brand/grade comparison statistics immediately when fill-up data changes

#### Data Portability & Privacy

- **FR-062**: System MUST allow authenticated users to export all their data (vehicles, fill-ups, profile settings) in CSV format
- **FR-063**: System MUST allow authenticated users to request permanent account deletion
- **FR-064**: System MUST permanently delete all user data (account, vehicles, fill-ups, profile, authentication records) when account deletion is confirmed
- **FR-065**: System MUST prevent deleted users from signing in with their previous credentials

#### Data Isolation & Security

- **FR-066**: System MUST enforce strict data isolation ensuring users can only access their own data
- **FR-067**: System MUST enforce data access controls at the query layer to prevent cross-user data leakage
- **FR-068**: System MUST provide Terms of Service and Privacy Policy pages (basic templates)
- **FR-069**: System MUST log server errors with correlation IDs and user IDs (hashed or internal) for troubleshooting
- **FR-070**: System MUST display user-friendly error messages without exposing stack traces or technical details

#### User Interface & Navigation

- **FR-071**: System MUST provide a landing/home page for logged-out visitors
- **FR-072**: System MUST provide sign-up and sign-in screens
- **FR-073**: System MUST provide authenticated user dashboard with vehicle selector
- **FR-074**: System MUST provide vehicle management screens (list, add, edit, delete)
- **FR-075**: System MUST provide add/edit fill-up screens with inline validation and helper text
- **FR-076**: System MUST provide fill-up history screen with filtering and sorting
- **FR-077**: System MUST provide statistics/brand-grade comparison screen
- **FR-078**: System MUST provide settings/profile screen
- **FR-079**: System MUST provide legal pages (Terms of Service, Privacy Policy)
- **FR-080**: System MUST provide error page for unexpected errors
- **FR-081**: System MUST provide sticky "Add Fill-Up" button accessible from primary screens
- **FR-082**: System MUST provide tooltips or glossary for metrics (e.g., "L/100km: lower is better")

### Key Entities

- **User**: Represents an individual driver account; attributes include email (unique identifier), hashed password, display name (optional), preferred currency, preferred distance unit, preferred volume unit, timezone, account creation timestamp, authentication events log
- **Vehicle**: Represents a car or other vehicle owned/tracked by a user; attributes include name/label (required), make (optional), model (optional), year (optional), fuel type (optional); each vehicle belongs to exactly one user
- **Fill-Up Entry**: Represents a single fuel fill-up event; attributes include associated vehicle, date, odometer reading, station name, fuel brand, fuel grade, quantity in liters (stored canonically), total amount paid, currency, optional notes (max 500 chars), creation timestamp; derived attributes include distance since last fill-up, unit price per liter, consumption (L/100km or MPG), cost per km/mile; each entry belongs to exactly one vehicle and one user; the first entry per vehicle is the baseline
- **User Preferences**: Settings associated with a user account including display name, currency, distance unit, volume unit, timezone; these preferences control how data is presented but do not affect stored values
- **Session**: Represents an authenticated user session with HTTP-only, Secure cookies; includes session ID, user ID, creation timestamp, expiration timestamp

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can complete account creation from landing page to signed-in dashboard in under 2 minutes
- **SC-002**: Users can record a fuel fill-up entry in under 1 minute after signing in
- **SC-003**: System displays first meaningful dashboard content (summary cards) within 2 seconds on typical broadband connection and mid-range device
- **SC-004**: System processes and displays fill-up history and dashboard queries for up to 5,000 fill-up entries within 500 milliseconds (p95) server-side
- **SC-005**: 90% of users successfully add their first vehicle and first fill-up on first attempt without errors
- **SC-006**: System correctly calculates consumption metrics (L/100km or MPG) matching manual calculations within 0.1 unit tolerance for 100% of entries with valid distance data
- **SC-007**: System correctly converts between metric and imperial units matching standard conversion factors (1 US gallon = 3.78541 L, 1 mile = 1.60934 km) within acceptable floating-point precision for 100% of conversions
- **SC-008**: Zero cross-user data leakage incidents in security testing and production
- **SC-009**: Application starts successfully and applies database schema migrations within 2 minutes after running `docker compose up` on a clean clone
- **SC-010**: All 11 primary screens (landing, sign up, sign in, dashboard, vehicle management, add/edit fill-up, history, statistics, settings, legal pages, error page) are accessible and functional
- **SC-011**: Application remains responsive and functional with up to 1,000 fill-up entries per user without performance degradation
- **SC-012**: Data export generates valid CSV files containing all user data (vehicles, fill-ups, settings) that can be opened in standard spreadsheet applications
- **SC-013**: Account deletion permanently removes 100% of user data from the database with no orphaned records
- **SC-014**: Application is mobile-responsive and usable on devices with screen width ≥360px and desktop screens ≥1280px
- **SC-015**: Application functions correctly on the latest two major versions of Chrome

### Assumptions

- Email verification is not required for MVP; accounts are immediately active upon registration
- Users enter accurate odometer readings; the system validates monotonic increases but does not verify absolute accuracy
- Users enter fuel amounts and costs manually from receipts; OCR and receipt scanning are out of scope
- Currency amounts are entered in the user's preferred currency; no currency conversion or exchange rates are handled
- All timestamps and dates are stored in UTC and converted to user's preferred timezone for display
- Trip logging, route tracking, and telematics integrations are out of scope for MVP
- Multi-user accounts, shared vehicles, fleet management, and organizational features are out of scope for MVP
- Tax reporting, expense approvals, and business/fleet features are out of scope for MVP
- Users are responsible for their own data accuracy; the system provides validation but not verification against external sources
- The application is designed for individual drivers managing personal vehicle data, not commercial fleets
- Admin functionality is not required for MVP; support and maintenance use direct database access or developer tools
- Password reset functionality is assumed to be part of standard authentication but is not explicitly detailed in this spec
- The system uses session-based authentication with CSRF protection; token-based authentication (JWT, OAuth2) is not specified
- Database schema migrations are managed by automated tools (Liquibase or equivalent) and applied on application startup
- The application is deployed using Docker and docker-compose with a PostgreSQL database
- Initial data seeds for development include baseline admin/dev users only; production starts with an empty user database
- Fuel types, brands, and grades are free-text fields entered by users; no predefined lists or autocomplete are specified for MVP (but could be added as enhancements)
- "Year-to-date" is calculated as January 1 of the current calendar year to the current date
- Rolling averages use the specified window (30/90 days) calculated from the current date backwards
- Performance targets assume typical broadband connection (5+ Mbps) and mid-range consumer hardware (laptop or smartphone from the last 3-5 years)
- Security best practices are followed including protection against SQL injection, XSS, CSRF, and other common vulnerabilities
- Code follows consistent style guidelines and best practices for the chosen framework (Spring Boot, NestJS, or .NET as specified in requirements)
- The application is production-ready and can be handed off to a new team the day after deployment
- Users understand basic fuel economy concepts (consumption, cost per liter/gallon, distance per volume)
- The baseline (first) fill-up for a vehicle establishes the starting odometer and date but has no calculated metrics
- When a user has multiple vehicles, statistics can be viewed per vehicle or aggregated across all vehicles
- Empty states and helpful onboarding messages guide new users with no data
