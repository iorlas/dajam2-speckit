# Tasks: Fuel Tracker MVP

**Input**: Design documents from `/specs/001-fuel-tracker-mvp/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/openapi.yaml ✅

**Tests**: Test-first approach is REQUIRED per Constitution Principle II (NON-NEGOTIABLE). All calculation logic MUST have tests written FIRST.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, Setup, Foundation)
- Include exact file paths in descriptions

## Path Conventions (Web Application)
- Backend: `backend/src/`, `backend/tests/`
- Frontend: `frontend/src/`
- Docker: `docker-compose.yml`, `Dockerfile.backend`, `Dockerfile.frontend`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 [P] [Setup] Create backend project structure: `backend/src/{models,schemas,services,api,db,auth}`, `backend/tests/{unit,integration,contract}`
- [X] T002 [P] [Setup] Create frontend project structure: `frontend/src/{components/{forms,charts,cards,layout},pages,services,utils}`
- [X] T003 [P] [Setup] Initialize backend Python project with FastAPI, SQLAlchemy, Alembic, pytest, ruff in `backend/requirements.txt`
- [X] T004 [P] [Setup] Initialize frontend Node project with ViteJS, React, TailwindCSS, Recharts in `frontend/package.json`
- [X] T005 [P] [Setup] Configure ruff and black for Python linting in `backend/pyproject.toml`
- [X] T006 [P] [Setup] Configure ESLint and Prettier for frontend in `frontend/.eslintrc.js`
- [X] T007 [P] [Setup] Create `docker-compose.yml` with backend, frontend, database (PostgreSQL) services
- [X] T008 [P] [Setup] Create `Dockerfile.backend` with Python 3.11+ base image and entrypoint for migrations
- [X] T009 [P] [Setup] Create `Dockerfile.frontend` with Node base image and Vite build configuration
- [X] T010 [P] [Setup] Configure TailwindCSS with purge settings and responsive breakpoints (360px, 1280px) in `frontend/tailwind.config.js`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T011 [Foundation] Setup Alembic migrations framework in `backend/alembic/` with env.py and script.py.mako
- [ ] T012 [P] [Foundation] Create database connection module in `backend/src/db/session.py` with SQLAlchemy engine and session factory
- [ ] T013 [P] [Foundation] Create base SQLAlchemy model in `backend/src/models/__init__.py` with declarative_base
- [ ] T014 [Foundation] Create initial Alembic migration for User, Vehicle, FillUp tables with constraints (foreign keys, CHECK constraints, indexes) in `backend/alembic/versions/001_initial_schema.py`
- [ ] T015 [P] [Foundation] Implement password hashing utilities (bcrypt) in `backend/src/auth/password.py`
- [ ] T016 [P] [Foundation] Implement session management middleware in `backend/src/auth/session.py` with HTTP-only cookie configuration
- [ ] T017 [P] [Foundation] Create authentication dependency injection helpers in `backend/src/auth/dependencies.py` for get_current_user
- [X] T018 [Foundation] Setup FastAPI app initialization in `backend/src/main.py` with CORS, middleware, and health endpoint
- [ ] T019 [P] [Foundation] Create error handling middleware in `backend/src/api/errors.py` for consistent error responses
- [ ] T020 [P] [Foundation] Setup logging configuration in `backend/src/utils/logging.py` with correlation IDs
- [ ] T021 [P] [Foundation] Create environment configuration module in `backend/src/config.py` for DATABASE_URL, SESSION_SECRET, etc.
- [ ] T022 [P] [Foundation] Create API router initialization in `backend/src/api/__init__.py` with versioned routes (/api/v1)
- [ ] T023 [P] [Foundation] Setup frontend API client wrapper in `frontend/src/services/api.js` with Axios and error handling
- [ ] T024 [P] [Foundation] Create React Router configuration in `frontend/src/App.jsx` with route structure for 8 screens
- [ ] T025 [P] [Foundation] Create authentication context provider in `frontend/src/contexts/AuthContext.jsx` for user session state
- [ ] T026 [P] [Foundation] Create preferences context provider in `frontend/src/contexts/PreferencesContext.jsx` for unit settings
- [ ] T027 [P] [Foundation] Create base layout component in `frontend/src/components/layout/Layout.jsx` with header and navigation

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Account Creation and First Vehicle Setup (Priority: P1) 🎯 MVP

**Goal**: Enable drivers to create an account, sign in, and add their first vehicle to begin tracking

**Independent Test**: Complete sign-up flow, log in, add a vehicle, verify dashboard shows vehicle

### Unit Tests for User Story 1 (REQUIRED - Test First!)

**NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T028 [P] [US1] Unit test for password hashing and verification in `backend/tests/unit/test_auth.py`
- [ ] T029 [P] [US1] Unit test for email validation in `backend/tests/unit/test_validators.py`
- [ ] T030 [P] [US1] Unit test for password policy validation (8+ chars, 1 letter, 1 number) in `backend/tests/unit/test_validators.py`

### Integration Tests for User Story 1 (REQUIRED - Test First!)

- [ ] T031 [P] [US1] Integration test for sign-up flow (create account, auto sign-in) in `backend/tests/integration/test_auth_flow.py`
- [ ] T032 [P] [US1] Integration test for sign-in with valid credentials in `backend/tests/integration/test_auth_flow.py`
- [ ] T033 [P] [US1] Integration test for sign-out (session invalidation) in `backend/tests/integration/test_auth_flow.py`
- [ ] T034 [P] [US1] Integration test for vehicle creation in `backend/tests/integration/test_vehicle_crud.py`
- [ ] T035 [P] [US1] Integration test for listing user's vehicles in `backend/tests/integration/test_vehicle_crud.py`
- [ ] T036 [P] [US1] Integration test for tenant isolation (user can only see their own vehicles) in `backend/tests/integration/test_vehicle_crud.py`

### Backend Implementation for User Story 1

- [ ] T037 [P] [US1] Create User model in `backend/src/models/user.py` with email, password_hash, display_name, preferences, timestamps
- [ ] T038 [P] [US1] Create Vehicle model in `backend/src/models/vehicle.py` with user_id FK, name, make, model, year, fuel_type
- [ ] T039 [P] [US1] Create Pydantic schemas for auth in `backend/src/schemas/auth.py` (SignUpRequest, SignInRequest, UserResponse)
- [ ] T040 [P] [US1] Create Pydantic schemas for vehicles in `backend/src/schemas/vehicle.py` (CreateVehicleRequest, VehicleResponse, UpdateVehicleRequest)
- [ ] T041 [US1] Implement auth service in `backend/src/services/auth.py` with sign_up, sign_in, sign_out methods (depends on T037)
- [ ] T042 [US1] Implement vehicle service in `backend/src/services/vehicle.py` with create, list, get, update, delete methods (depends on T038)
- [ ] T043 [US1] Implement auth endpoints in `backend/src/api/auth.py` (POST /auth/signup, POST /auth/signin, POST /auth/signout, GET /auth/session)
- [ ] T044 [US1] Implement vehicle endpoints in `backend/src/api/vehicles.py` (GET /vehicles, POST /vehicles, GET /vehicles/{id}, PATCH /vehicles/{id}, DELETE /vehicles/{id})
- [ ] T045 [US1] Add validation for email uniqueness and password policy in auth service (depends on T041)
- [ ] T046 [US1] Add validation for vehicle name required and user ownership in vehicle service (depends on T042)

### Frontend Implementation for User Story 1

- [ ] T047 [P] [US1] Create SignUp page in `frontend/src/pages/SignUp.jsx` with email/password form and validation
- [ ] T048 [P] [US1] Create SignIn page in `frontend/src/pages/SignIn.jsx` with email/password form
- [ ] T049 [P] [US1] Create Vehicles page in `frontend/src/pages/Vehicles.jsx` with vehicle list and add vehicle button
- [ ] T050 [P] [US1] Create Dashboard page skeleton in `frontend/src/pages/Dashboard.jsx` (empty state for now)
- [ ] T051 [P] [US1] Create VehicleForm component in `frontend/src/components/forms/VehicleForm.jsx` with name, make, model, year, fuel type fields
- [ ] T052 [P] [US1] Create auth service functions in `frontend/src/services/auth.js` (signUp, signIn, signOut, getSession API calls)
- [ ] T053 [P] [US1] Create vehicle service functions in `frontend/src/services/vehicles.js` (listVehicles, createVehicle, updateVehicle, deleteVehicle API calls)
- [ ] T054 [US1] Implement protected route wrapper in `frontend/src/components/ProtectedRoute.jsx` using AuthContext
- [ ] T055 [US1] Wire up sign-up form to API with inline validation in SignUp page (depends on T047, T052)
- [ ] T056 [US1] Wire up sign-in form to API with error handling in SignIn page (depends on T048, T052)
- [ ] T057 [US1] Wire up vehicle list to API in Vehicles page (depends on T049, T053)
- [ ] T058 [US1] Add mobile-responsive styling (360px breakpoint) to auth and vehicle pages using TailwindCSS

**Checkpoint**: User Story 1 complete - users can sign up, sign in, add vehicles. Test independently before proceeding.

---

## Phase 4: User Story 2 - Recording First Fill-Up (Priority: P1) 🎯 MVP

**Goal**: Enable drivers to record their first fuel fill-up with all receipt details

**Independent Test**: Add a fill-up entry with all required fields, verify it appears in history

### Unit Tests for User Story 2 (REQUIRED - Test First!)

- [ ] T059 [P] [US2] Unit test for odometer validation (non-negative, integer) in `backend/tests/unit/test_validators.py`
- [ ] T060 [P] [US2] Unit test for positive volume validation (liters > 0) in `backend/tests/unit/test_validators.py`
- [ ] T061 [P] [US2] Unit test for positive amount validation (USD > 0) in `backend/tests/unit/test_validators.py`
- [ ] T062 [P] [US2] Unit test for date validation (not in future) in `backend/tests/unit/test_validators.py`
- [ ] T063 [P] [US2] Unit test for notes length validation (max 500 chars) in `backend/tests/unit/test_validators.py`

### Integration Tests for User Story 2 (REQUIRED - Test First!)

- [ ] T064 [P] [US2] Integration test for creating first fill-up (baseline entry, no metrics) in `backend/tests/integration/test_fillup_crud.py`
- [ ] T065 [P] [US2] Integration test for fill-up with missing required fields (validation errors) in `backend/tests/integration/test_fillup_crud.py`
- [ ] T066 [P] [US2] Integration test for listing fill-ups with pagination in `backend/tests/integration/test_fillup_crud.py`
- [ ] T067 [P] [US2] Integration test for fill-up tenant isolation (user can only see their own fill-ups) in `backend/tests/integration/test_fillup_crud.py`

### Backend Implementation for User Story 2

- [ ] T068 [US2] Create FillUp model in `backend/src/models/fillup.py` with vehicle_id FK, date, odometer_reading, station, brand, grade, quantity_liters, total_amount_usd, notes
- [ ] T069 [P] [US2] Create Pydantic schemas for fill-ups in `backend/src/schemas/fillup.py` (CreateFillUpRequest, FillUpResponse, UpdateFillUpRequest, FillUpListResponse)
- [ ] T070 [US2] Implement fill-up service in `backend/src/services/fillup.py` with create, list, get methods and tenant isolation (depends on T068)
- [ ] T071 [US2] Add validation logic for fill-up fields in fill-up service (odometer >= 0, liters > 0, amount > 0, date <= today) (depends on T070)
- [ ] T072 [US2] Implement fill-up endpoints in `backend/src/api/fillups.py` (GET /fillups with filters and pagination, POST /fillups, GET /fillups/{id})

### Frontend Implementation for User Story 2

- [ ] T073 [P] [US2] Create History page in `frontend/src/pages/History.jsx` with fill-up list, filters, and pagination
- [ ] T074 [P] [US2] Create AddFillUp page in `frontend/src/pages/AddFillUp.jsx` with form for all required fields
- [ ] T075 [P] [US2] Create FillUpForm component in `frontend/src/components/forms/FillUpForm.jsx` with vehicle selector, date, odometer, station, brand, grade, liters, amount, notes fields
- [ ] T076 [P] [US2] Create fillup service functions in `frontend/src/services/fillups.js` (listFillUps, createFillUp, getFillUp API calls)
- [ ] T077 [US2] Wire up add fill-up form to API with inline validation in AddFillUp page (depends on T074, T076)
- [ ] T078 [US2] Wire up history list to API with filtering and pagination in History page (depends on T073, T076)
- [ ] T079 [US2] Add persistent "Add Fill-Up" button to layout header (depends on T027)
- [ ] T080 [US2] Add mobile-responsive styling to fill-up forms and history using TailwindCSS

**Checkpoint**: User Story 2 complete - users can record their first fill-up. Baseline data captured.

---

## Phase 5: User Story 3 - Recording Subsequent Fill-Ups and Viewing Metrics (Priority: P1) 🎯 MVP

**Goal**: Enable drivers to record additional fill-ups and see calculated consumption metrics

**Independent Test**: Add a second fill-up with higher odometer, verify calculated metrics appear correctly

### Unit Tests for User Story 3 (REQUIRED - Test First!)

**NOTE: These are CRITICAL calculation tests - MUST be written FIRST per Constitution**

- [ ] T081 [P] [US3] Unit test for distance_since_last calculation (current - previous odometer) in `backend/tests/unit/test_calculations.py`
- [ ] T082 [P] [US3] Unit test for unit_price calculation (amount / liters) in `backend/tests/unit/test_calculations.py`
- [ ] T083 [P] [US3] Unit test for consumption_metric calculation (liters / distance * 100) for L/100km in `backend/tests/unit/test_calculations.py`
- [ ] T084 [P] [US3] Unit test for cost_per_km calculation (amount / distance) in `backend/tests/unit/test_calculations.py`
- [ ] T085 [P] [US3] Unit test for handling first fill-up (no previous entry, metrics = null) in `backend/tests/unit/test_calculations.py`
- [ ] T086 [P] [US3] Unit test for handling zero distance (division by zero, metrics = null) in `backend/tests/unit/test_calculations.py`
- [ ] T087 [P] [US3] Unit test for odometer monotonicity validation (new > previous) in `backend/tests/unit/test_validators.py`

### Integration Tests for User Story 3 (REQUIRED - Test First!)

- [ ] T088 [P] [US3] Integration test for creating second fill-up with calculated metrics in `backend/tests/integration/test_fillup_crud.py`
- [ ] T089 [P] [US3] Integration test for rejecting fill-up with odometer <= previous reading in `backend/tests/integration/test_fillup_crud.py`
- [ ] T090 [P] [US3] Integration test for history showing calculated metrics for all entries after first in `backend/tests/integration/test_fillup_crud.py`

### Backend Implementation for User Story 3

- [ ] T091 [US3] Implement calculation utilities in `backend/src/services/calculations.py` with functions for distance, unit_price, consumption_metric, cost_per_km (depends on T081-T086)
- [ ] T092 [US3] Add method to get previous fill-up for a vehicle in fill-up service in `backend/src/services/fillup.py` (depends on T070)
- [ ] T093 [US3] Add odometer monotonicity validation in fill-up service (compare with previous fill-up) (depends on T092)
- [ ] T094 [US3] Add calculated metrics computation to fill-up responses using calculation utilities (depends on T091, T092)
- [ ] T095 [US3] Update FillUpResponse schema to include CalculatedMetrics (distance_since_last, unit_price, consumption_metric, cost_per_km) in `backend/src/schemas/fillup.py`

### Frontend Implementation for User Story 3

- [ ] T096 [P] [US3] Create calculated metrics display component in `frontend/src/components/cards/MetricsCard.jsx` for showing distance, consumption, cost per km
- [ ] T097 [US3] Update history list to display calculated metrics for each entry in History page (depends on T073, T096)
- [ ] T098 [US3] Add real-time metric preview to add fill-up form (compute as user types) in FillUpForm component (depends on T075)
- [ ] T099 [US3] Add tooltips explaining metrics (e.g., "L/100km: lower is better") using TailwindCSS in MetricsCard

**Checkpoint**: User Story 3 complete - users can track consumption patterns. Core MVP value delivered.

---

## Phase 6: User Story 4 - Viewing Dashboard and Statistics (Priority: P2)

**Goal**: Enable drivers to view rolling averages, trends, and aggregated statistics

**Independent Test**: View dashboard with 2+ fill-ups, verify summary cards and charts display correctly

### Unit Tests for User Story 4 (REQUIRED - Test First!)

- [ ] T100 [P] [US4] Unit test for rolling average consumption calculation (30/90 day window) in `backend/tests/unit/test_calculations.py`
- [ ] T101 [P] [US4] Unit test for rolling average cost per liter calculation in `backend/tests/unit/test_calculations.py`
- [ ] T102 [P] [US4] Unit test for total spend aggregation in `backend/tests/unit/test_calculations.py`
- [ ] T103 [P] [US4] Unit test for total distance aggregation in `backend/tests/unit/test_calculations.py`
- [ ] T104 [P] [US4] Unit test for average distance per day calculation in `backend/tests/unit/test_calculations.py`
- [ ] T105 [P] [US4] Unit test for filtering by date range (last 30/90 days, year-to-date, custom) in `backend/tests/unit/test_calculations.py`

### Integration Tests for User Story 4 (REQUIRED - Test First!)

- [ ] T106 [P] [US4] Integration test for dashboard statistics endpoint with multiple fill-ups in `backend/tests/integration/test_statistics.py`
- [ ] T107 [P] [US4] Integration test for dashboard with empty period (no fill-ups) returning null summary in `backend/tests/integration/test_statistics.py`
- [ ] T108 [P] [US4] Integration test for period selector (last 30/90 days, year-to-date) in `backend/tests/integration/test_statistics.py`
- [ ] T109 [P] [US4] Integration test for cost chart time series endpoint in `backend/tests/integration/test_statistics.py`
- [ ] T110 [P] [US4] Integration test for consumption chart time series endpoint in `backend/tests/integration/test_statistics.py`

### Backend Implementation for User Story 4

- [ ] T111 [US4] Implement statistics service in `backend/src/services/statistics.py` with methods for dashboard summary, rolling averages, aggregations
- [ ] T112 [P] [US4] Create Pydantic schemas for statistics in `backend/src/schemas/statistics.py` (DashboardStatisticsResponse, DashboardSummary, ChartDataResponse, ChartDataPoint)
- [ ] T113 [US4] Implement statistics endpoints in `backend/src/api/stats.py` (GET /statistics/dashboard, GET /statistics/charts/cost, GET /statistics/charts/consumption)
- [ ] T114 [US4] Add period filtering logic (last 30/90 days, year-to-date, custom range) to statistics service (depends on T111)
- [ ] T115 [US4] Add empty state handling (return null summary when no data) in statistics service (depends on T111)

### Frontend Implementation for User Story 4

- [ ] T116 [P] [US4] Create Dashboard summary cards component in `frontend/src/components/cards/SummaryCards.jsx` for avg consumption, avg cost/L, total spend, total distance
- [ ] T117 [P] [US4] Create cost chart component in `frontend/src/components/charts/CostChart.jsx` using Recharts for cost per liter over time
- [ ] T118 [P] [US4] Create consumption chart component in `frontend/src/components/charts/ConsumptionChart.jsx` using Recharts for L/100km over time
- [ ] T119 [P] [US4] Create period selector component in `frontend/src/components/PeriodSelector.jsx` with last 30/90 days, year-to-date, custom range options
- [ ] T120 [P] [US4] Create vehicle filter component in `frontend/src/components/VehicleFilter.jsx` with all vehicles or specific vehicle dropdown
- [ ] T121 [US4] Wire up Dashboard page to statistics API with period and vehicle filtering (depends on T050, T116-T120)
- [ ] T122 [US4] Add empty state component in `frontend/src/components/EmptyState.jsx` for no data periods
- [ ] T123 [US4] Update Dashboard page to show summary cards and charts (depends on T121)

**Checkpoint**: User Story 4 complete - users can analyze their fuel consumption patterns and trends.

---

## Phase 7: User Story 5 - Comparing Fuel Brands and Grades (Priority: P2)

**Goal**: Enable drivers to compare average costs and consumption by brand and grade

**Independent Test**: View brand comparison table with fill-ups from 2+ brands/grades, verify averages display correctly

### Unit Tests for User Story 5 (REQUIRED - Test First!)

- [ ] T124 [P] [US5] Unit test for brand/grade aggregation (group by brand and grade) in `backend/tests/unit/test_calculations.py`
- [ ] T125 [P] [US5] Unit test for average cost per liter by brand in `backend/tests/unit/test_calculations.py`
- [ ] T126 [P] [US5] Unit test for average consumption by brand (only fill-ups with distance > 0) in `backend/tests/unit/test_calculations.py`
- [ ] T127 [P] [US5] Unit test for fill-up count by brand/grade in `backend/tests/unit/test_calculations.py`

### Integration Tests for User Story 5 (REQUIRED - Test First!)

- [ ] T128 [P] [US5] Integration test for brand comparison endpoint with multiple brands in `backend/tests/integration/test_statistics.py`
- [ ] T129 [P] [US5] Integration test for brand comparison filtering by vehicle in `backend/tests/integration/test_statistics.py`

### Backend Implementation for User Story 5

- [ ] T130 [US5] Add brand comparison method to statistics service in `backend/src/services/statistics.py` (depends on T111)
- [ ] T131 [P] [US5] Create Pydantic schema for brand comparison in `backend/src/schemas/statistics.py` (BrandComparisonResponse, BrandStatistics)
- [ ] T132 [US5] Implement brand comparison endpoint in `backend/src/api/stats.py` (GET /statistics/brands) (depends on T130)

### Frontend Implementation for User Story 5

- [ ] T133 [P] [US5] Create BrandComparison page in `frontend/src/pages/BrandComparison.jsx` with table for brand/grade statistics
- [ ] T134 [P] [US5] Create brand comparison table component in `frontend/src/components/tables/BrandTable.jsx` with sortable columns
- [ ] T135 [US5] Wire up BrandComparison page to API with vehicle filtering (depends on T133, T134)
- [ ] T136 [US5] Add mobile-responsive table styling using TailwindCSS in BrandTable component

**Checkpoint**: User Story 5 complete - users can compare fuel brands and grades for cost optimization.

---

## Phase 8: User Story 6 - Managing Multiple Vehicles (Priority: P2)

**Goal**: Enable drivers to track multiple vehicles and switch between them

**Independent Test**: Add a second vehicle, record fill-ups for both vehicles, verify filtering works correctly

### Integration Tests for User Story 6 (REQUIRED - Test First!)

- [ ] T137 [P] [US6] Integration test for vehicle update (edit name, make, model) in `backend/tests/integration/test_vehicle_crud.py`
- [ ] T138 [P] [US6] Integration test for vehicle deletion with confirmation (cascade delete fill-ups) in `backend/tests/integration/test_vehicle_crud.py`
- [ ] T139 [P] [US6] Integration test for vehicle deletion warning when fill-ups exist in `backend/tests/integration/test_vehicle_crud.py`
- [ ] T140 [P] [US6] Integration test for filtering dashboard by specific vehicle in `backend/tests/integration/test_statistics.py`
- [ ] T141 [P] [US6] Integration test for filtering history by specific vehicle in `backend/tests/integration/test_fillup_crud.py`

### Backend Implementation for User Story 6

- [ ] T142 [US6] Add vehicle deletion with confirmation logic to vehicle service (check for fill-ups, require confirm=true) in `backend/src/services/vehicle.py` (depends on T042)
- [ ] T143 [US6] Add vehicle filtering to statistics service methods (dashboard, charts) in `backend/src/services/statistics.py` (depends on T111)
- [ ] T144 [US6] Add vehicle filtering to fill-up service methods (list, history) in `backend/src/services/fillup.py` (depends on T070)

### Frontend Implementation for User Story 6

- [ ] T145 [P] [US6] Create EditVehicle page in `frontend/src/pages/EditVehicle.jsx` with pre-filled form for vehicle updates
- [ ] T146 [P] [US6] Add delete vehicle functionality with confirmation dialog to Vehicles page (depends on T049)
- [ ] T147 [US6] Add vehicle selector to Dashboard, History, and BrandComparison pages (depends on T120)
- [ ] T148 [US6] Add vehicle selector to AddFillUp form for multi-vehicle support (depends on T075)
- [ ] T149 [US6] Wire up EditVehicle page to update vehicle API (depends on T145, T053)

**Checkpoint**: User Story 6 complete - users can track multiple vehicles independently.

---

## Phase 9: User Story 7 - Adjusting Preferences and Units (Priority: P3)

**Goal**: Enable drivers to switch between metric and imperial units

**Independent Test**: Change unit preferences (km/mi, L/gal), verify all displayed metrics convert correctly

### Unit Tests for User Story 7 (REQUIRED - Test First!)

- [ ] T150 [P] [US7] Unit test for km to miles conversion (1 mile = 1.60934 km) in `backend/tests/unit/test_conversions.py`
- [ ] T151 [P] [US7] Unit test for liters to gallons conversion (1 gallon = 3.78541 L) in `backend/tests/unit/test_conversions.py`
- [ ] T152 [P] [US7] Unit test for L/100km to MPG conversion in `backend/tests/unit/test_conversions.py`
- [ ] T153 [P] [US7] Unit test for cost per km to cost per mile conversion in `backend/tests/unit/test_conversions.py`
- [ ] T154 [P] [US7] Unit test for conversion precision (2 decimals for distances, 1 for efficiency) in `backend/tests/unit/test_conversions.py`

### Integration Tests for User Story 7 (REQUIRED - Test First!)

- [ ] T155 [P] [US7] Integration test for updating user preferences (distance unit, volume unit) in `backend/tests/integration/test_auth_flow.py`
- [ ] T156 [P] [US7] Integration test for fill-up response with imperial conversions when user prefers imperial in `backend/tests/integration/test_fillup_crud.py`

### Backend Implementation for User Story 7

- [ ] T157 [P] [US7] Implement unit conversion utilities in `backend/src/utils/conversions.py` with km_to_miles, liters_to_gallons, liters_per_100km_to_mpg functions
- [ ] T158 [US7] Add user preferences endpoint in `backend/src/api/users.py` (GET /users/me, PATCH /users/me)
- [ ] T159 [US7] Update fill-up and statistics response serialization to include imperial conversions based on user preferences (depends on T157)

### Frontend Implementation for User Story 7

- [ ] T160 [P] [US7] Create Settings page in `frontend/src/pages/Settings.jsx` with preferences form (distance unit, volume unit, timezone, display name)
- [ ] T161 [P] [US7] Create user service functions in `frontend/src/services/users.js` (getUserProfile, updateUserProfile API calls)
- [ ] T162 [P] [US7] Create unit conversion utilities in `frontend/src/utils/conversions.js` for client-side display formatting
- [ ] T163 [US7] Wire up Settings page to user preferences API (depends on T160, T161)
- [ ] T164 [US7] Update all metric displays to respect user preferences from PreferencesContext (Dashboard, History, charts) (depends on T162)
- [ ] T165 [US7] Add unit labels to all numeric displays (km vs mi, L vs gal, L/100km vs MPG) based on preferences

**Checkpoint**: User Story 7 complete - users can view data in their preferred units.

---

## Phase 10: User Story 8 - Editing and Deleting Fill-Ups (Priority: P3)

**Goal**: Enable drivers to correct errors in previous fill-up entries

**Independent Test**: Edit a fill-up's odometer or volume, verify metrics recalculate for that entry and subsequent entries

### Integration Tests for User Story 8 (REQUIRED - Test First!)

- [ ] T166 [P] [US8] Integration test for updating fill-up with recalculation of metrics in `backend/tests/integration/test_fillup_crud.py`
- [ ] T167 [P] [US8] Integration test for deleting fill-up and recalculating metrics for next entry in `backend/tests/integration/test_fillup_crud.py`
- [ ] T168 [P] [US8] Integration test for editing fill-up date and maintaining chronological order in `backend/tests/integration/test_fillup_crud.py`
- [ ] T169 [P] [US8] Integration test for rejecting edit that creates odometer sequence violation in `backend/tests/integration/test_fillup_crud.py`

### Backend Implementation for User Story 8

- [ ] T170 [US8] Add fill-up update method to fill-up service with validation and recalculation in `backend/src/services/fillup.py` (depends on T070)
- [ ] T171 [US8] Add fill-up deletion method to fill-up service with recalculation of subsequent entries in `backend/src/services/fillup.py` (depends on T070)
- [ ] T172 [US8] Implement PATCH /fillups/{id} endpoint in `backend/src/api/fillups.py` (depends on T170)
- [ ] T173 [US8] Implement DELETE /fillups/{id} endpoint in `backend/src/api/fillups.py` (depends on T171)
- [ ] T174 [US8] Add chronological order validation when fill-up date is edited (depends on T170)

### Frontend Implementation for User Story 8

- [ ] T175 [P] [US8] Create EditFillUp page in `frontend/src/pages/EditFillUp.jsx` with pre-filled form for fill-up updates
- [ ] T176 [P] [US8] Add update and delete functions to fillup service in `frontend/src/services/fillups.js`
- [ ] T177 [US8] Add edit and delete buttons to history list in History page (depends on T073)
- [ ] T178 [US8] Wire up EditFillUp page to update fill-up API with validation (depends on T175, T176)
- [ ] T179 [US8] Add delete confirmation dialog for fill-ups in History page (depends on T177)

**Checkpoint**: User Story 8 complete - users can correct data entry errors.

---

## Phase 11: User Story 9 - Data Export and Account Deletion (Priority: P3)

**Goal**: Enable users to download their data or permanently delete their account

**Independent Test**: Request data export and receive CSV file; delete account and verify all data removed

### Integration Tests for User Story 9 (REQUIRED - Test First!)

- [ ] T180 [P] [US9] Integration test for data export CSV format (headers, all fill-ups and vehicles) in `backend/tests/integration/test_users.py`
- [ ] T181 [P] [US9] Integration test for account deletion (cascade delete user, vehicles, fill-ups) in `backend/tests/integration/test_users.py`
- [ ] T182 [P] [US9] Integration test for deleted account authentication failure in `backend/tests/integration/test_auth_flow.py`
- [ ] T183 [P] [US9] Integration test for data export completion within 10 seconds for 5,000 entries (SC-012) in `backend/tests/integration/test_users.py`

### Backend Implementation for User Story 9

- [ ] T184 [US9] Implement data export service in `backend/src/services/export.py` with CSV generation for fill-ups and vehicles
- [ ] T185 [US9] Implement account deletion service in `backend/src/services/user.py` with cascade delete for all user data
- [ ] T186 [US9] Implement GET /users/me/export endpoint in `backend/src/api/users.py` (depends on T184)
- [ ] T187 [US9] Implement DELETE /users/me endpoint in `backend/src/api/users.py` (depends on T185)

### Frontend Implementation for User Story 9

- [ ] T188 [US9] Add data export button to Settings page with download functionality (depends on T160)
- [ ] T189 [US9] Add account deletion button to Settings page with confirmation dialog (depends on T160)
- [ ] T190 [US9] Wire up data export to API in Settings page (depends on T188, T161)
- [ ] T191 [US9] Wire up account deletion to API with post-deletion redirect in Settings page (depends on T189, T161)

**Checkpoint**: User Story 9 complete - users have full control over their data.

---

## Phase 12: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T192 [P] [Polish] Add authentication event logging (sign-in, sign-out, failed attempts) to auth service in `backend/src/services/auth.py`
- [ ] T193 [P] [Polish] Add server error logging with correlation IDs throughout backend services
- [ ] T194 [P] [Polish] Add loading skeletons to all pages while data fetches in frontend
- [ ] T195 [P] [Polish] Add error boundary component in `frontend/src/components/ErrorBoundary.jsx` for uncaught errors
- [ ] T196 [P] [Polish] Optimize database queries with proper indexes (verify Alembic migration includes all indexes)
- [ ] T197 [P] [Polish] Add Terms of Service page in `frontend/src/pages/Terms.jsx`
- [ ] T198 [P] [Polish] Add Privacy Policy page in `frontend/src/pages/Privacy.jsx`
- [ ] T199 [P] [Polish] Update README.md to point to `specs/001-fuel-tracker-mvp/quickstart.md`
- [ ] T200 [Polish] Run quickstart.md validation: `git clone` → `docker compose up` → verify app accessible at localhost:3000 within 5 minutes (SC-008)
- [ ] T201 [Polish] Verify dashboard loads within 2 seconds for 5,000 entries (SC-003) using performance testing
- [ ] T202 [Polish] Verify query p95 latency < 500ms server-side (SC-004) using performance testing
- [ ] T203 [Polish] Final security audit: verify tenant isolation, session security, input validation across all endpoints
- [ ] T204 [P] [Polish] Code cleanup and refactoring for maintainability
- [ ] T205 [P] [Polish] Final documentation updates in specs/ directory

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-11)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (US1 → US2 → US3 → US4 → US5 → US6 → US7 → US8 → US9)
- **Polish (Phase 12)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Depends on User Story 1 (needs vehicles to exist) - Should build on US1
- **User Story 3 (P1)**: Depends on User Story 2 (needs fill-ups to exist) - Extends US2
- **User Story 4 (P2)**: Depends on User Story 3 (needs calculated metrics) - Can start after US3 complete
- **User Story 5 (P2)**: Depends on User Story 3 (needs fill-ups with metrics) - Can start after US3 complete, can run parallel to US4
- **User Story 6 (P2)**: Builds on User Story 1, 2, 3 - Can start after US3 complete, can run parallel to US4/US5
- **User Story 7 (P3)**: Depends on User Story 4 (needs statistics to display) - Can start after US4 complete
- **User Story 8 (P3)**: Depends on User Story 3 (needs fill-ups with metrics) - Can start after US3 complete
- **User Story 9 (P3)**: Depends on User Story 1, 2, 3 (needs user data) - Can start after US3 complete

### Within Each User Story

- Tests MUST be written and FAIL before implementation (TDD discipline)
- Models before services
- Services before endpoints
- Backend before frontend (API-first approach)
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (different files)
- All Foundational tasks marked [P] can run in parallel within Phase 2
- Once Foundational phase completes:
  - Multiple user stories can be worked on in parallel by different team members
  - Within each story, tasks marked [P] can run in parallel (different files)
- All unit tests for a story can be written in parallel
- Backend and frontend for same story can be worked on in parallel (once API contract is defined)

---

## Parallel Example: User Story 1 Tests

```bash
# Launch all unit tests for User Story 1 together (write tests first!):
Task: "Unit test for password hashing and verification in backend/tests/unit/test_auth.py"
Task: "Unit test for email validation in backend/tests/unit/test_validators.py"
Task: "Unit test for password policy validation in backend/tests/unit/test_validators.py"

# Launch all integration tests for User Story 1 together:
Task: "Integration test for sign-up flow in backend/tests/integration/test_auth_flow.py"
Task: "Integration test for sign-in with valid credentials in backend/tests/integration/test_auth_flow.py"
Task: "Integration test for vehicle creation in backend/tests/integration/test_vehicle_crud.py"
```

## Parallel Example: User Story 1 Backend Models

```bash
# Launch all models for User Story 1 together (after tests written):
Task: "Create User model in backend/src/models/user.py"
Task: "Create Vehicle model in backend/src/models/vehicle.py"

# Launch all Pydantic schemas for User Story 1 together:
Task: "Create Pydantic schemas for auth in backend/src/schemas/auth.py"
Task: "Create Pydantic schemas for vehicles in backend/src/schemas/vehicle.py"
```

## Parallel Example: User Story 1 Frontend Pages

```bash
# Launch all frontend pages for User Story 1 together (after backend API ready):
Task: "Create SignUp page in frontend/src/pages/SignUp.jsx"
Task: "Create SignIn page in frontend/src/pages/SignIn.jsx"
Task: "Create Vehicles page in frontend/src/pages/Vehicles.jsx"
Task: "Create Dashboard page skeleton in frontend/src/pages/Dashboard.jsx"
```

---

## Implementation Strategy

### MVP First (User Stories 1, 2, 3 Only)

This is the **recommended approach** for fastest value delivery.

1. **Complete Phase 1: Setup** (T001-T010)
2. **Complete Phase 2: Foundational** (T011-T027) - CRITICAL blocking phase
3. **Complete Phase 3: User Story 1** (T028-T058) - Account creation and vehicle setup
4. **Complete Phase 4: User Story 2** (T059-T080) - Recording first fill-up
5. **Complete Phase 5: User Story 3** (T081-T099) - Subsequent fill-ups with metrics
6. **STOP and VALIDATE**: Test MVP independently (sign up → add vehicle → record 2 fill-ups → see metrics)
7. **Deploy/demo MVP** if ready

**MVP delivers**: User can sign up, add vehicle, track fuel consumption with calculated metrics (L/100km, cost/km). This is the core value proposition.

### Incremental Delivery (All User Stories)

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo (MVP milestone! 🎯)
5. Add User Story 4 → Test independently → Deploy/Demo (Dashboard analytics)
6. Add User Story 5 → Test independently → Deploy/Demo (Brand comparison)
7. Add User Story 6 → Test independently → Deploy/Demo (Multi-vehicle support)
8. Add User Story 7 → Test independently → Deploy/Demo (Unit preferences)
9. Add User Story 8 → Test independently → Deploy/Demo (Data editing)
10. Add User Story 9 → Test independently → Deploy/Demo (Data export/deletion)
11. Complete Phase 12: Polish → Final validation

Each story adds value without breaking previous stories.

### Parallel Team Strategy

With multiple developers:

1. **Team completes Setup + Foundational together** (critical path)
2. **Once Foundational is done:**
   - Developer A: User Story 1 + 2 + 3 (sequential, core MVP)
   - Developer B: User Story 4 + 5 (analytics features, parallel to MVP)
   - Developer C: User Story 6 + 7 + 8 (enhancements, parallel to MVP)
   - Developer D: User Story 9 + Polish (compliance, parallel to MVP)
3. Stories complete and integrate independently

Note: User Stories 1, 2, 3 should be completed sequentially by one developer since they build on each other for the core flow.

---

## Total Task Count

- **Setup**: 10 tasks
- **Foundational**: 17 tasks (CRITICAL PATH)
- **User Story 1**: 31 tasks (13 tests + 18 implementation)
- **User Story 2**: 21 tasks (9 tests + 12 implementation)
- **User Story 3**: 19 tasks (10 tests + 9 implementation)
- **User Story 4**: 28 tasks (11 tests + 17 implementation)
- **User Story 5**: 14 tasks (6 tests + 8 implementation)
- **User Story 6**: 13 tasks (5 tests + 8 implementation)
- **User Story 7**: 16 tasks (7 tests + 9 implementation)
- **User Story 8**: 15 tasks (4 tests + 11 implementation)
- **User Story 9**: 12 tasks (4 tests + 8 implementation)
- **Polish**: 14 tasks

**Total**: 205 tasks

### Task Breakdown by Type

- **Tests (REQUIRED)**: 69 tasks (33.7% - ensures correctness per Constitution)
- **Backend Implementation**: 74 tasks (36.1%)
- **Frontend Implementation**: 48 tasks (23.4%)
- **Infrastructure/Setup/Polish**: 14 tasks (6.8%)

### MVP Task Count (User Stories 1, 2, 3 only)

- **Setup + Foundational**: 27 tasks
- **User Stories 1, 2, 3**: 71 tasks (31 + 21 + 19)
- **MVP Total**: 98 tasks (47.8% of full feature)

---

## Notes

- **[P] tasks** = different files, no dependencies, can run in parallel
- **[Story] label** maps task to specific user story for traceability
- **Test-first discipline**: All calculation tests MUST be written FIRST and FAIL before implementation (Constitution Principle II)
- **Each user story** should be independently completable and testable
- **Verify tests fail** before implementing to ensure tests are actually testing the code
- **Commit** after each task or logical group
- **Stop at any checkpoint** to validate story independently before proceeding
- **Avoid**: vague tasks, same file conflicts, cross-story dependencies that break independence
- **Performance targets**: Dashboard <2s (SC-003), queries <500ms p95 (SC-004), quickstart <5min (SC-008), export <10s (SC-012)
- **Security**: Tenant isolation, session security, input validation at all layers (FR-063, FR-061, FR-062)

---

## Success Criteria Checklist

After completing all tasks, verify these measurable outcomes (from spec.md):

- [ ] **SC-001**: Account creation + add first vehicle < 3 minutes
- [ ] **SC-002**: Record fill-up entry < 2 minutes
- [ ] **SC-003**: Dashboard loads < 2 seconds for 5,000 entries
- [ ] **SC-004**: Query p95 latency < 500ms server-side for 5,000 entries
- [ ] **SC-005**: Fuel consumption calculations match manual calculation accuracy
- [ ] **SC-006**: Unit conversions accurate to 2 decimal places using documented formulas
- [ ] **SC-007**: 90% first-time fill-up success rate without errors
- [ ] **SC-008**: `git clone` → `docker compose up` → app accessible < 5 minutes
- [ ] **SC-009**: Account deletion removes all data within 24 hours
- [ ] **SC-010**: Zero cross-user data leakage incidents
- [ ] **SC-011**: Responsive layout 360px-1280px+ without horizontal scrolling
- [ ] **SC-012**: Data export to CSV < 10 seconds

---

**🎯 Recommended MVP Scope**: User Stories 1, 2, 3 (98 tasks) - Delivers core fuel tracking with consumption metrics

**📊 Full Feature Scope**: All 9 User Stories (205 tasks) - Delivers complete analytics, multi-vehicle, preferences, data management

**⚡ Parallel Opportunities**: 62 tasks marked [P] can run in parallel (30.2% of total tasks)

**✅ Test Coverage**: 69 test tasks ensure correctness of all calculations and business logic (TDD approach)
