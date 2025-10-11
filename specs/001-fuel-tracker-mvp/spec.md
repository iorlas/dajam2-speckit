# Feature Specification: Fuel Tracker MVP

**Feature Branch**: `001-fuel-tracker-mvp`
**Created**: 2025-10-11
**Status**: Draft
**Input**: User description: "See @docs/INITIAL_REQUIREMENTS.md"

## Clarifications

### Session 2025-10-11

- Q: What currency support is needed for MVP? → A: USD only
- Q: How should the system handle vehicle deletion when fill-ups exist? → A: Warn user and require explicit confirmation, then cascade delete all associated fill-ups
- Q: What is the session timeout duration? → A: 24 hours
- Q: What pagination approach for history list? → A: Traditional pagination with page numbers (25 entries per page)
- Q: What is the default unit system? → A: Metric (km, liters) - users can switch to imperial
- Q: How should fuel brand and grade be entered? → A: Free text input
- Q: How should the history list be sorted? → A: By date descending (newest first), with filters (date range, brand, grade, station, vehicle) always visible
- Q: What elements should the reusable top-bar contain? → A: Logo, main navigation links (Dashboard, History, Statistics), vehicle selector, user menu (settings, logout)
- Q: What data should be visible in each row of the history list? → A: Comprehensive table with columns: date, odometer, station, brand/grade, liters, amount paid, unit price, consumption (L/100km or MPG), distance since last
- Q: How should users access edit and delete actions for fill-ups in the history list? → A: Actions column with edit and delete icon buttons in each row
- Q: How should the Add Fill-Up form be presented when the user clicks the button? → A: Navigate to separate dedicated page with the fill-up entry form

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Account Creation and First Vehicle Setup (Priority: P1)

A driver wants to start tracking their fuel consumption. They visit the application, create an account with their email and password, and add their first vehicle to begin tracking.

**Why this priority**: This is the absolute foundation - without user accounts and at least one vehicle, no other functionality can be used. This represents the minimum entry point.

**Independent Test**: Can be fully tested by completing sign-up flow, logging in, adding a vehicle, and verifying the user can access their dashboard with the vehicle listed. Delivers immediate value by establishing the user's tracking foundation.

**Acceptance Scenarios**:

1. **Given** a new visitor on the landing page, **When** they sign up with a valid email and password (minimum 8 characters, at least 1 letter and 1 number), **Then** an account is created and they are automatically signed in
2. **Given** a signed-in user with no vehicles, **When** they add their first vehicle with a name, **Then** the vehicle appears in their vehicle list and becomes selectable
3. **Given** a signed-in user, **When** they log out and sign back in with their credentials, **Then** their session is restored and their vehicle data is accessible

---

### User Story 2 - Recording First Fill-Up (Priority: P1)

After setting up their account and vehicle, a driver records their first fuel fill-up by entering the receipt details (station name, fuel brand/grade, amount paid, liters) and current odometer reading.

**Why this priority**: The first fill-up establishes the baseline for all future calculations. This is the core data entry flow that enables the primary value proposition.

**Independent Test**: Can be tested by creating a fill-up entry with all required fields and verifying it's saved and displayed in the history. Delivers value by capturing the baseline data point.

**Acceptance Scenarios**:

1. **Given** a user with at least one vehicle, **When** they add a fill-up with all required fields (date, odometer, station, brand, grade, liters, total cost), **Then** the entry is saved and appears in their history
2. **Given** a user entering their first fill-up for a vehicle, **When** they submit the entry, **Then** it's stored as the baseline with no calculated metrics (since there's no previous entry to compare)
3. **Given** a user on the add fill-up form, **When** they attempt to submit with missing required fields, **Then** validation errors appear with clear messages

---

### User Story 3 - Recording Subsequent Fill-Ups and Viewing Metrics (Priority: P1)

A driver returns after driving more and records their next fill-up. The system calculates distance traveled, fuel efficiency, and costs based on the difference from the previous fill-up.

**Why this priority**: This unlocks the actual analytics value - users can now see their consumption patterns, which is the primary reason for using the app.

**Independent Test**: Can be tested by adding a second fill-up with a higher odometer reading and verifying calculated metrics (distance since last, L/100km, cost per km) appear correctly. Delivers core value of consumption tracking.

**Acceptance Scenarios**:

1. **Given** a vehicle with at least one previous fill-up, **When** a user adds a new fill-up with a higher odometer reading, **Then** the system calculates and displays distance since last fill-up, consumption (L/100km), unit price, and cost per km
2. **Given** a user adding a fill-up, **When** they enter an odometer value lower than or equal to the previous entry for that vehicle, **Then** validation prevents submission with an error message
3. **Given** a user with multiple fill-ups, **When** they view their history, **Then** entries are sorted by date (newest first) with calculated metrics displayed for each entry after the first

---

### User Story 4 - Viewing Dashboard and Statistics (Priority: P2)

A driver with multiple fill-ups wants to understand their overall fuel consumption patterns. They access the dashboard to see rolling averages, trends over time, and aggregated statistics.

**Why this priority**: This provides the analytical insights that help users optimize their driving and spending, representing the higher-order value beyond simple data entry.

**Independent Test**: Can be tested by viewing the dashboard with at least 2 fill-ups and verifying that summary cards (average consumption, average cost per liter, total spend, total distance) and charts (cost over time, consumption over time) display correctly. Delivers actionable insights.

**Acceptance Scenarios**:

1. **Given** a user with multiple fill-ups, **When** they view the dashboard, **Then** they see cards displaying rolling average consumption, rolling average cost per liter, total spend, total distance, average cost per km, and average distance per day for the selected period
2. **Given** a user on the dashboard, **When** they change the period selector (last 30/90 days, year-to-date, custom range), **Then** all metrics and charts update to reflect the selected period
3. **Given** a user with multiple vehicles, **When** they change the vehicle selector, **Then** all statistics update to show data for the selected vehicle or all vehicles combined
4. **Given** a user viewing the dashboard for a period with no fill-ups, **Then** empty-state messaging appears explaining no data is available

---

### User Story 5 - Comparing Fuel Brands and Grades (Priority: P2)

A driver wants to determine which fuel brand or grade gives them the best value. They access the brand/grade comparison view to see average costs and consumption broken down by brand and grade.

**Why this priority**: This enables cost optimization decisions, which is a key secondary benefit but requires sufficient data to be meaningful.

**Independent Test**: Can be tested by viewing the brand/grade comparison table with fill-ups from at least 2 different brands/grades and verifying average cost per liter, average consumption, and fill-up count are displayed correctly for each. Delivers comparative insights.

**Acceptance Scenarios**:

1. **Given** a user with fill-ups from multiple brands/grades, **When** they view the brand/grade comparison, **Then** they see a table showing each brand with average cost per liter, average consumption, and number of fill-ups
2. **Given** brand/grade comparison data, **When** calculations are performed, **Then** only fill-ups with valid consumption data (distance > 0) are included in averages

---

### User Story 6 - Managing Multiple Vehicles (Priority: P2)

A driver owns multiple vehicles and wants to track fuel consumption for each separately. They add additional vehicles and can switch between them when recording fill-ups and viewing statistics.

**Why this priority**: Multi-vehicle support is part of the MVP but is secondary to single-vehicle tracking. Users with one vehicle get full value without this.

**Independent Test**: Can be tested by adding a second vehicle, recording fill-ups for both vehicles, and verifying that statistics can be filtered by vehicle and that vehicle selection works correctly. Delivers value for multi-vehicle households.

**Acceptance Scenarios**:

1. **Given** a user with one vehicle, **When** they add a second vehicle, **Then** both vehicles appear in the vehicle selector across the app
2. **Given** a user with multiple vehicles, **When** they add a fill-up, **Then** they must select which vehicle the fill-up is for
3. **Given** a user with fill-ups for multiple vehicles, **When** they filter dashboard or history by vehicle, **Then** only data for the selected vehicle appears
4. **Given** a user viewing a vehicle, **When** they edit or delete it, **Then** the change is reflected immediately (with appropriate warnings if deleting a vehicle with fill-ups)

---

### User Story 7 - Adjusting Preferences and Units (Priority: P3)

A driver in the United States prefers to see measurements in gallons and miles rather than liters and kilometers. They access settings to change their preferred units (currency is fixed at USD for MVP).

**Why this priority**: This is a usability enhancement that makes the app accessible to users in different regions, but the core functionality works without it (defaulting to metric).

**Independent Test**: Can be tested by changing unit preferences (km/mi, L/gal) and verifying all displayed metrics convert correctly while stored data remains unchanged. Delivers localization value.

**Acceptance Scenarios**:

1. **Given** a user on the settings page, **When** they change their preferred distance unit from km to mi, **Then** all distance displays and efficiency metrics (MPG instead of L/100km) update throughout the app
2. **Given** a user changing units, **When** they switch between metric and imperial, **Then** conversions use the documented formulas (1 US gallon = 3.78541 L, 1 mile = 1.60934 km)
3. **Given** a user with custom preferences, **When** they view statistics, **Then** displayed values reflect their preferences but stored canonical data remains in metric units

---

### User Story 8 - Editing and Deleting Fill-Ups (Priority: P3)

A driver realizes they made an error in a previous fill-up entry (wrong odometer reading or fuel amount). They edit the entry to correct the mistake, and the system recalculates all dependent metrics.

**Why this priority**: Error correction is important for data accuracy but is not needed for the primary flow. Most users enter data correctly initially.

**Independent Test**: Can be tested by editing a fill-up's odometer or volume and verifying that metrics for that entry and subsequent entries are recalculated. Delivers data quality management.

**Acceptance Scenarios**:

1. **Given** a user viewing their fill-up history, **When** they edit an existing fill-up, **Then** the changes are saved and all calculated metrics for that entry and subsequent entries are recalculated
2. **Given** a user with multiple fill-ups, **When** they delete a middle entry, **Then** the system recalculates distances and metrics for the entry following the deleted one
3. **Given** a user editing a fill-up, **When** they change the date to be earlier than a later entry, **Then** the system maintains correct chronological order and recalculates metrics accordingly

---

### User Story 9 - Data Export and Account Deletion (Priority: P3)

A privacy-conscious user wants to download their data or delete their account permanently. They access these options from their settings.

**Why this priority**: This is a compliance and privacy feature (GDPR-friendly) that's legally important but rarely used in normal operation.

**Independent Test**: Can be tested by requesting a data export and receiving a CSV file with all fill-up data, and by deleting an account and verifying all user data is removed. Delivers privacy compliance.

**Acceptance Scenarios**:

1. **Given** a user in settings, **When** they request a data export, **Then** they receive a CSV file containing all their fill-ups and vehicle information
2. **Given** a user requesting account deletion, **When** they confirm deletion, **Then** their account, vehicles, fill-ups, and all personal data are permanently removed
3. **Given** a deleted account, **When** someone attempts to sign in with those credentials, **Then** authentication fails as if the account never existed

---

### Edge Cases

- **What happens when a user enters a fill-up with a future date?** System prevents submission and shows validation error (dates cannot be beyond today).
- **What happens when odometer reading is entered incorrectly (too low)?** Validation prevents submission with clear error message explaining odometer must be greater than previous reading for that vehicle.
- **What happens when a user tries to delete a vehicle that has fill-ups?** System displays a warning explaining that all associated fill-ups will be permanently deleted and requires explicit confirmation before proceeding with cascade deletion.
- **What happens when a fill-up has zero or negative liters/amount?** Validation prevents submission with error message requiring positive values.
- **What happens when no fill-ups exist for the selected period?** Dashboard and charts display empty-state messaging explaining no data is available for the selected timeframe.
- **What happens when a user has only one fill-up?** Baseline entry is displayed in history but no calculated metrics appear (since metrics require comparison with previous entry).
- **How does the system handle very high odometer values (rollover)?** Out of scope for MVP. Odometer rollover is extremely rare and will be treated as an invalid reading requiring manual intervention.
- **What happens when a user switches vehicles mid-trip?** Each vehicle maintains its own independent fill-up sequence and odometer tracking.
- **What happens when editing a fill-up creates an odometer sequence violation?** Validation prevents the edit and shows error explaining the odometer value conflicts with adjacent entries.

## Requirements *(mandatory)*

### Functional Requirements

#### Authentication & Account Management

- **FR-001**: System MUST allow users to sign up with email and password
- **FR-002**: System MUST validate email format and enforce uniqueness across all accounts
- **FR-003**: System MUST enforce password policy: minimum 8 characters with at least 1 letter and 1 number
- **FR-004**: System MUST allow users to sign in with their email and password credentials
- **FR-005**: System MUST allow users to sign out, invalidating their current session
- **FR-006**: System MUST maintain user sessions for 24 hours of inactivity or until explicit logout
- **FR-007**: System MUST prevent unauthorized access to user data (strict tenant isolation)

#### User Profile & Preferences

- **FR-008**: System MUST allow users to set and update their display name
- **FR-009**: System MUST use USD currency for all monetary values in MVP (currency selection not supported)
- **FR-010**: System MUST allow users to select preferred distance unit (kilometers or miles), defaulting to kilometers
- **FR-011**: System MUST allow users to select preferred volume unit (liters or gallons), defaulting to liters
- **FR-012**: System MUST allow users to set time zone preference (defaulting to browser time zone)
- **FR-013**: System MUST store all measurements in canonical metric units (km, L) regardless of user preferences
- **FR-014**: System MUST convert stored metric values to user's preferred units for display only
- **FR-015**: System MUST use documented conversion factors: 1 US gallon = 3.78541 L, 1 mile = 1.60934 km

#### Vehicle Management

- **FR-016**: System MUST allow users to create multiple vehicles with a required name/label
- **FR-017**: System MUST allow users to optionally specify make, model, year, and fuel type for vehicles
- **FR-018**: System MUST allow users to edit vehicle information
- **FR-019**: System MUST allow users to delete vehicles
- **FR-019a**: System MUST display a warning and require explicit confirmation when deleting a vehicle that has associated fill-ups, then cascade delete all fill-ups
- **FR-020**: System MUST associate each fuel entry with exactly one vehicle
- **FR-021**: System MUST provide vehicle selection in dashboard, history, and statistics views
- **FR-022**: System MUST support filtering statistics by individual vehicle or aggregating across all vehicles

#### Fuel Entry Management

- **FR-023**: System MUST allow users to create fill-up entries with required fields: vehicle, date, odometer reading, station name, fuel brand (free text), fuel grade (free text), quantity (liters), total amount paid
- **FR-024**: System MUST allow users to add optional notes to fill-up entries (maximum 500 characters)
- **FR-025**: System MUST allow users to edit their own fill-up entries
- **FR-026**: System MUST allow users to delete their own fill-up entries
- **FR-027**: System MUST display fill-up history sorted by date (descending - newest first)
- **FR-027a**: System MUST display fill-up history as a comprehensive table with columns: date, odometer reading, station name, fuel brand, fuel grade, quantity (liters or gallons per user preference), total amount paid, unit price (per liter or gallon), consumption (L/100km or MPG), distance since last fill-up
- **FR-027b**: System MUST include an actions column in the history table with edit and delete icon buttons for each fill-up entry
- **FR-028**: System MUST provide filtering for history by date range, brand, grade, station, and vehicle
- **FR-028a**: System MUST display filter controls prominently and persistently on the history page (filters are not optional or hidden)
- **FR-029**: System MUST implement traditional pagination with page numbers for history (25 entries per page)
- **FR-030**: System MUST validate that odometer readings are greater than the previous reading for the same vehicle
- **FR-031**: System MUST prevent negative or zero values for liters and amount paid
- **FR-032**: System MUST prevent entry of future dates beyond the current date
- **FR-033**: System MUST recalculate all dependent metrics when a fill-up is edited or deleted
- **FR-034**: System MUST maintain correct chronological order when fill-up dates are edited

#### Calculations & Metrics

- **FR-035**: System MUST calculate distance_since_last as current_odometer minus previous_odometer for the same vehicle
- **FR-036**: System MUST calculate unit_price as total amount divided by liters
- **FR-037**: System MUST calculate fuel consumption in metric view as (liters / distance_since_last) × 100 for L/100km
- **FR-038**: System MUST calculate fuel efficiency in imperial view as distance_since_last (miles) / volume (gallons) for MPG
- **FR-039**: System MUST calculate cost_per_km as total amount divided by distance_since_last (when distance > 0)
- **FR-040**: System MUST calculate cost_per_mile when user preferences are set to imperial units
- **FR-041**: System MUST compute rolling window averages (default last 30 days, user-configurable) for: average cost per liter, average consumption, average distance per day, average cost per km, total spend, total distance
- **FR-042**: System MUST compute all-time averages per brand and per grade: average consumption, average cost per liter, average cost per km, fill-up count
- **FR-043**: System MUST only include fill-ups with distance > 0 in consumption and efficiency calculations
- **FR-044**: System MUST display currency values with 2 decimal places (locale-aware formatting)
- **FR-045**: System MUST display volumes with 2 decimal places
- **FR-046**: System MUST display prices per liter with 2 decimal places
- **FR-047**: System MUST display efficiency (L/100km or MPG) with 1 decimal place
- **FR-048**: System MUST display distances as integer values (no decimals)

#### Statistics & Dashboards

- **FR-049**: System MUST provide an overview dashboard with summary cards showing: rolling average consumption, rolling average cost per liter, total spend, total distance, average cost per km, average distance per day
- **FR-050**: System MUST display a line chart showing cost per liter over time on the dashboard
- **FR-051**: System MUST display a line chart showing consumption (L/100km or MPG) over time on the dashboard
- **FR-052**: System MUST provide period selectors: last 30 days, last 90 days, year-to-date, custom date range
- **FR-053**: System MUST update all dashboard widgets and charts when period or vehicle selection changes
- **FR-054**: System MUST display empty-state messaging when selected period/vehicle has no data
- **FR-055**: System MUST provide brand/grade comparison table showing: brand name, average cost per liter, average consumption, number of fill-ups
- **FR-056**: System MUST default dashboard period to last 30 days

#### Data & Privacy

- **FR-057**: System MUST provide data export functionality delivering user's data in CSV format
- **FR-058**: System MUST allow users to request permanent account deletion
- **FR-059**: System MUST permanently delete all user data (account, vehicles, fill-ups, personal information) when account deletion is confirmed
- **FR-060**: System MUST store only necessary personal information (email address, optional display name)

#### Security

- **FR-061**: System MUST hash passwords using strong one-way hashing algorithm
- **FR-062**: System MUST use HTTP-only and Secure flags for session cookies
- **FR-063**: System MUST enforce data isolation so users can only access their own data
- **FR-064**: System MUST log authentication events (sign-in, sign-out, failed attempts)
- **FR-065**: System MUST display user-friendly error messages without exposing technical details or stack traces
- **FR-066**: System MUST log server errors with correlation IDs for debugging

#### User Experience

- **FR-067**: System MUST provide inline validation and helper text on fill-up entry forms
- **FR-068**: System MUST display computed metrics (unit price, consumption) on fill-up forms as user enters data
- **FR-069**: System MUST provide a persistent "Add Fill-Up" button accessible from main screens that navigates to a dedicated fill-up entry page
- **FR-070**: System MUST provide tooltips or glossary explaining metrics (e.g., "L/100km: lower is better")
- **FR-071**: System MUST be responsive for mobile devices (minimum 360px width) and desktop (minimum 1280px width)
- **FR-072**: System MUST support the latest two major versions of Chrome browser
- **FR-073**: System MUST provide Terms of Service and Privacy Policy pages

#### Layout & Navigation

- **FR-074**: System MUST display a consistent top-bar navigation component across all authenticated screens
- **FR-075**: Top-bar MUST include application logo/name, main navigation links (Dashboard, History, Statistics), vehicle selector dropdown, and user menu (Settings, Logout)
- **FR-076**: System MUST ensure the top-bar layout component is defined once and reused without duplication across all screens
- **FR-077**: Vehicle selector in top-bar MUST display currently selected vehicle and allow switching between user's vehicles or viewing all vehicles
- **FR-078**: User menu in top-bar MUST provide access to Settings page and Logout action

### Key Entities

- **User**: Represents an individual driver account; attributes include email (unique), hashed password, display name, preferred distance unit, preferred volume unit, time zone (currency is fixed at USD for MVP)
- **Vehicle**: Represents a car or vehicle being tracked; attributes include name/label (required), make, model, year, fuel type (all optional); belongs to one user; has many fill-ups
- **Fill-Up**: Represents a single fuel purchase and refueling event; attributes include date, odometer reading, station name, fuel brand, fuel grade, quantity (liters), total amount paid, optional notes; belongs to one vehicle; linked to previous fill-up for the same vehicle to enable metric calculations
- **Calculated Metrics**: Derived values computed from fill-up data; includes distance_since_last, unit_price, consumption (L/100km or MPG), cost_per_km, cost_per_mile; not stored but computed on demand
- **Aggregate Statistics**: Summary values computed across multiple fill-ups; includes rolling averages (30/90 day windows), all-time averages per brand/grade, total spend, total distance; computed on demand based on selected filters

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can complete account creation and add their first vehicle in under 3 minutes
- **SC-002**: Users can record a fill-up entry in under 2 minutes with all required fields
- **SC-003**: Dashboard displays summary statistics and charts within 2 seconds of page load for users with up to 5,000 fill-up entries
- **SC-004**: History and dashboard queries complete within 500ms (95th percentile) server-side processing time for datasets up to 5,000 entries
- **SC-005**: System correctly calculates fuel consumption metrics (L/100km or MPG) with accuracy matching manual calculation
- **SC-006**: System correctly converts between metric and imperial units using documented conversion factors with precision to 2 decimal places
- **SC-007**: 90% of users successfully complete their first fill-up entry without errors on first attempt
- **SC-008**: Application is fully operational within 5 minutes of running `git clone` and `docker compose up` commands on a clean system
- **SC-009**: All user data is completely removed within 24 hours of confirmed account deletion request
- **SC-010**: System maintains data isolation with zero incidents of cross-user data leakage
- **SC-011**: Application responds correctly on mobile devices (360px width) and desktop (1280px+ width) without horizontal scrolling or layout breakage
- **SC-012**: Users can export their complete fuel tracking history to CSV format in under 10 seconds
