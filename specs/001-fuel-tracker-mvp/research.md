# Phase 0: Research & Technology Decisions

**Feature**: Fuel Tracker MVP
**Branch**: 001-fuel-tracker-mvp
**Date**: 2025-10-11

## Technology Stack Decisions

### Backend Framework: FastAPI

**Decision**: Use FastAPI for backend API

**Rationale**:
- Native async support for handling concurrent requests efficiently
- Automatic OpenAPI/Swagger documentation generation (contract-first API design)
- Pydantic integration for request/response validation with type hints
- Fast performance comparable to Node.js and Go frameworks
- Excellent developer experience with automatic validation error messages
- Built-in dependency injection system for database sessions and auth
- Well-suited for local Docker deployment

**Alternatives Considered**:
- Flask: Simpler but lacks async support and automatic API docs
- Django REST Framework: More opinionated, heavier, includes features beyond MVP needs (admin panel, ORM migrations we'll use Alembic for)

**Best Practices**:
- Use Pydantic schemas for all request/response models (strict type validation)
- Implement middleware for authentication (JWT or session-based)
- Separate route handlers (api/), business logic (services/), and data models (models/)
- Use dependency injection for database sessions to ensure proper connection pooling
- Enable CORS for frontend-backend communication in development

### Frontend: ViteJS + TailwindCSS

**Decision**: Use ViteJS for frontend build tooling and TailwindCSS for styling

**Rationale**:
- ViteJS provides instant hot module replacement (HMR) for fast development cycles
- Minimal configuration required compared to Webpack
- Native ES modules support, tree-shaking for optimal bundle sizes
- TailwindCSS utility-first approach enables rapid responsive UI development
- TailwindCSS mobile-first breakpoints align with requirement for 360px-1280px+ support
- No runtime CSS-in-JS overhead (styles compiled at build time)

**Alternatives Considered**:
- Create React App: Slower build times, ejecting required for customization
- Next.js: Server-side rendering not needed for local-first app, adds complexity
- Bootstrap/Material UI: Component libraries are heavier and less customizable

**Best Practices**:
- Configure Tailwind's purge/content settings to remove unused styles in production
- Use Tailwind's responsive prefixes (sm:, md:, lg:) for mobile-first design
- Implement form validation with inline error messages using Tailwind's error states
- Use Vite's environment variables for API base URL configuration
- Implement code splitting for route-level components to optimize initial load

### Database: SQLite (Dev) / PostgreSQL (Production)

**Decision**: SQLite for single-user local development, PostgreSQL for multi-user scenarios

**Rationale**:
- SQLite requires zero configuration, embedded in application, perfect for local-first MVP
- PostgreSQL provides robust multi-user support with row-level locking and ACID guarantees
- Both supported by SQLAlchemy ORM for seamless switching
- Alembic migrations work with both databases for schema versioning

**Alternatives Considered**:
- MySQL: No significant advantage over PostgreSQL, less local-first friendly
- NoSQL (MongoDB): Relational data model (users → vehicles → fill-ups) fits SQL better

**Best Practices**:
- Use SQLAlchemy ORM with declarative base for models
- Implement Alembic migrations from the start (never hand-edit database schema)
- Use foreign key constraints to enforce referential integrity (user → vehicles, vehicles → fill-ups)
- Create indexes on frequently queried columns: user_id, vehicle_id, date, odometer_reading
- Use database transactions for multi-step operations (e.g., deleting vehicle + cascade fill-ups)
- Store all measurements in canonical metric units (km, L) at database level
- Use CHECK constraints for validation (e.g., liters > 0, odometer >= 0)

### Authentication Strategy

**Decision**: Session-based authentication with HTTP-only cookies

**Rationale**:
- Simpler than JWT for local-first application (no token refresh complexity)
- HTTP-only cookies prevent XSS attacks (JavaScript cannot access session tokens)
- Secure flag ensures cookies only sent over HTTPS in production
- FastAPI's session middleware handles cookie management
- No need for token storage or rotation logic

**Alternatives Considered**:
- JWT tokens: Adds complexity for refresh token rotation, no server-side session invalidation
- OAuth/SSO: Violates local-first principle (requires external providers)

**Best Practices**:
- Use bcrypt or argon2 for password hashing (never plain text or MD5)
- Set session timeout to 24 hours (as specified in requirements)
- Implement CSRF protection for state-changing operations
- Log all authentication events (sign-in, sign-out, failed attempts) with timestamps
- Return 401 Unauthorized (not 403 Forbidden) for unauthenticated requests
- Never expose password hashes in API responses

## Calculation & Metrics Logic

### Unit Conversions

**Decision**: Store all data in metric units, convert on display

**Rationale**:
- Single source of truth prevents data inconsistencies
- Conversion logic centralized in one place (easier to test and maintain)
- Database queries and calculations always operate on consistent units
- User preference changes don't require data migration

**Conversion Formulas** (as specified in FR-015):
- 1 US gallon = 3.78541 liters
- 1 mile = 1.60934 kilometers

**Best Practices**:
- Write unit tests for all conversion functions with known edge cases
- Handle rounding consistently: distances (integer), volumes (2 decimals), efficiency (1 decimal)
- Create utility functions: km_to_miles(), liters_to_gallons(), liters_per_100km_to_mpg()
- Never convert before storing in database (always metric canonical form)

### Fuel Efficiency Calculations

**Decision**: Calculate consumption metrics on-demand, not stored

**Rationale**:
- Derived values (distance since last, consumption, cost per km) can be recomputed from base data
- Editing or deleting fill-ups requires recalculation anyway
- Reduces data redundancy and storage requirements

**Calculation Logic**:

```
Metric view (L/100km):
  distance_since_last = current_odometer - previous_odometer (for same vehicle)
  consumption = (liters / distance_since_last) * 100

Imperial view (MPG):
  distance_miles = distance_since_last * 0.621371
  volume_gallons = liters / 3.78541
  mpg = distance_miles / volume_gallons

Cost calculations:
  unit_price = total_amount / liters
  cost_per_km = total_amount / distance_since_last (when distance > 0)
```

**Best Practices**:
- Write TDD tests for each calculation formula BEFORE implementation
- Test edge cases: first fill-up (no previous entry), zero distance, negative values
- Only include fill-ups with distance > 0 in consumption averages (FR-043)
- Handle division by zero gracefully (return None or skip calculation)

### Rolling Window Averages

**Decision**: Compute rolling averages with SQL window functions or application logic

**Rationale**:
- Database window functions (OVER, PARTITION BY) are efficient for time-based aggregations
- Allows flexible period selection (30/90 days, year-to-date, custom range)
- Backend controls calculation logic, ensuring consistency

**Best Practices**:
- Use SQL WHERE clauses for date range filtering (indexed for performance)
- Compute averages only over fill-ups with valid distance (distance > 0)
- Pre-compute aggregates if dashboard performance becomes an issue (caching)
- Return null/empty for periods with no data (display empty state on frontend)

## Frontend Architecture

### State Management

**Decision**: Use React Context API for global state (user session, preferences)

**Rationale**:
- Simple, built-in solution (no external dependencies)
- Sufficient for MVP scope (8 screens, limited cross-component state)
- Avoids Redux boilerplate for small-scale app

**Best Practices**:
- Create separate contexts for auth (user, session), preferences (units, timezone), vehicle selection
- Use useReducer for complex state transitions (e.g., form validation)
- Fetch data at route level, pass down via props (avoid prop drilling with context)

### Form Validation

**Decision**: Client-side validation with inline error messages, server-side validation as backup

**Rationale**:
- Immediate feedback improves UX (FR-067)
- Client-side validation reduces unnecessary API calls
- Server-side validation ensures data integrity (never trust client)

**Best Practices**:
- Validate on blur and on submit (not on every keystroke - too aggressive)
- Display field-level errors below inputs with clear, actionable messages
- Match validation rules between frontend and backend (DRY via shared OpenAPI schema)
- Show computed metrics (unit price, consumption) as user types in form (FR-068)

### Charts & Visualization

**Decision**: Use Chart.js or Recharts for line charts (cost over time, consumption over time)

**Rationale**:
- Lightweight, React-friendly charting libraries
- Support responsive design (mobile + desktop)
- Simple API for line charts (primary visualization need)

**Alternatives Considered**:
- D3.js: Too low-level, steep learning curve, overkill for MVP
- Victory: Similar to Recharts but larger bundle size

**Best Practices**:
- Use Recharts (React-native API) for easier integration
- Implement empty state when no data available for selected period (FR-054)
- Format chart axes with user's preferred units (km vs mi, L/100km vs MPG)

## Docker & Local Development

### Container Strategy

**Decision**: Three containers orchestrated via docker-compose: backend, frontend, database

**Rationale**:
- Separation of concerns (each service in its own container)
- Frontend container serves built Vite assets via Nginx or Vite preview
- Database container persists data via Docker volumes
- One-command startup: `docker compose up`

**Best Practices**:
- Use multi-stage Dockerfile for frontend (build stage + serve stage)
- Mount source code as volumes in development mode for hot reload
- Use environment variables for configuration (DB connection string, API URL)
- Implement health checks for each container (backend /health endpoint)
- Pin Docker base image versions (e.g., python:3.11-slim, node:20-alpine) for reproducibility
- Create .dockerignore to exclude node_modules, __pycache__, .git from build context

### Database Initialization

**Decision**: Run Alembic migrations automatically on backend container startup

**Rationale**:
- Ensures database schema is always up-to-date when app starts
- No manual migration step required for local setup
- Alembic tracks migration history for schema versioning

**Best Practices**:
- Add entrypoint script in backend container: run migrations → start FastAPI server
- Create initial migration for User, Vehicle, FillUp tables
- Use Alembic autogenerate (compare ORM models to DB schema) for future migrations
- Test migrations with both SQLite and PostgreSQL (connection string via env var)

## Testing Strategy

### Test-First Discipline

**Decision**: Write unit tests FIRST for all calculation logic before implementation

**Rationale**:
- Constitution principle II (NON-NEGOTIABLE): Test-first for calculations
- Ensures correctness of financial and fuel efficiency metrics (core value prop)
- Prevents regression when refactoring or extending logic

**Test Structure**:

```
backend/tests/unit/
├── test_calculations.py    # Distance, consumption, cost calculations
├── test_conversions.py     # Metric ↔ imperial conversions
├── test_validators.py      # Odometer validation, date validation

backend/tests/integration/
├── test_auth_flow.py       # Sign-up, sign-in, sign-out, session management
├── test_fillup_crud.py     # Create, read, update, delete fill-ups
├── test_vehicle_crud.py    # CRUD operations for vehicles
├── test_statistics.py      # Dashboard aggregations, brand comparison

backend/tests/contract/
├── test_openapi_schema.py  # Validate API responses match OpenAPI spec
```

**Best Practices**:
- Use pytest fixtures for test data (sample users, vehicles, fill-ups)
- Run unit tests first (fast, no DB dependency), then integration tests
- Use in-memory SQLite for integration tests (fast, isolated)
- Test edge cases: first fill-up (no previous), odometer rollback (invalid), future dates
- Assert floating-point calculations with tolerance (e.g., pytest.approx for rounding)

## Security Considerations

### Data Isolation

**Decision**: Enforce tenant isolation at query layer (WHERE user_id = current_user)

**Rationale**:
- Prevents cross-user data leakage (FR-007, FR-063)
- Critical for multi-user PostgreSQL scenarios
- Even in single-user SQLite, good practice for future-proofing

**Best Practices**:
- Use FastAPI dependency injection to inject current_user into route handlers
- All queries for vehicles/fill-ups MUST include user_id filter
- Write integration tests that attempt cross-user access (should return 404 or empty)
- Never expose internal IDs (database PKs) in URLs without user ownership check

### Input Validation

**Decision**: Validate all inputs at API layer using Pydantic schemas

**Rationale**:
- Pydantic provides automatic validation with type hints
- Catches malformed data before reaching business logic or database
- Generates clear error messages for clients (field-level errors)

**Best Practices**:
- Define Pydantic schemas for all request payloads (CreateFillUpRequest, UpdateVehicleRequest)
- Use Pydantic validators for custom logic (e.g., odometer > previous, date <= today)
- Return 422 Unprocessable Entity with detailed field errors (Pydantic default)
- Sanitize text inputs (trim whitespace, enforce max lengths for notes/station names)

## Performance Optimization

### Query Optimization

**Decision**: Use indexes and eager loading to minimize database queries

**Rationale**:
- Dashboard must load in <2s for 5,000 entries (SC-003)
- Query processing time must be <500ms p95 (SC-004)

**Best Practices**:
- Create indexes on: user_id, vehicle_id, date, odometer_reading
- Use SQLAlchemy joinedload() for eager loading related entities (vehicle → fill-ups)
- Paginate history list (25 entries per page as specified in FR-029)
- Use LIMIT and OFFSET for pagination (indexed on date DESC)
- Consider adding composite indexes: (user_id, vehicle_id, date) for common queries

### Frontend Performance

**Decision**: Implement code splitting and lazy loading for route components

**Rationale**:
- Reduces initial bundle size (faster first load)
- Dashboard is the primary landing page (prioritize loading)

**Best Practices**:
- Use React.lazy() and Suspense for route-level components
- Implement loading skeletons while data fetches (better perceived performance)
- Debounce form inputs that trigger calculations (prevent excessive re-renders)
- Use React.memo() for expensive chart components (re-render only when data changes)

## Summary

All technology decisions align with constitution principles:
- **Stack constraints met**: ViteJS, TailwindCSS, FastAPI, Python 3.11, SQLite/PostgreSQL, pytest
- **Local-first**: No external services, Docker-based local runtime
- **Test-first**: Unit tests MUST precede calculation implementation
- **Simplicity**: Standard web app structure, minimal abstractions
- **Security**: Session-based auth, password hashing, tenant isolation, input validation

No unresolved NEEDS CLARIFICATION items remain. Proceed to Phase 1 design.
