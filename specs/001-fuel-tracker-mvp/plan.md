# Implementation Plan: Fuel Tracker MVP

**Branch**: `001-fuel-tracker-mvp` | **Date**: 2025-10-11 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-fuel-tracker-mvp/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a local-first fuel tracking application that allows drivers to record fuel fill-ups, track consumption metrics (L/100km or MPG), view aggregated statistics, and compare costs across fuel brands and grades. The MVP targets single-user local deployment with optional multi-user support via PostgreSQL, using ViteJS frontend and FastAPI backend, with all features functional offline without external services.

## Technical Context

**Language/Version**: Python 3.11+ (backend), ES2020+ (frontend)
**Primary Dependencies**: FastAPI (backend API framework), ViteJS (frontend build tool), TailwindCSS (utility-first styling)
**Storage**: SQLite (single-user local dev), PostgreSQL (multi-user scenarios with Alembic migrations)
**Testing**: pytest (backend unit/integration), Vitest (frontend if needed)
**Target Platform**: Local Docker environment (Linux containers), accessed via browser at localhost
**Project Type**: Web application (frontend + backend)
**Performance Goals**: Dashboard load <2s for 5,000 entries, query p95 <500ms server-side
**Constraints**: Offline-capable, no external services, responsive 360px-1280px+, Docker one-command run
**Scale/Scope**: Single user (primary), up to 5,000 fill-up entries, 8 main screens (dashboard, history, add/edit fill-up, vehicles, settings, brand comparison, auth)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### I. Precision & Clarity (NON-NEGOTIABLE)
✅ **PASS** - Feature spec includes 73 concrete functional requirements with measurable success criteria, well-defined entities, explicit validation rules, and documented edge cases. No vague requirements detected.

### II. Test-First for Calculations (NON-NEGOTIABLE)
⚠️ **PENDING VERIFICATION** - All calculation logic (FR-035 through FR-048) must have tests written FIRST before implementation:
- Distance calculations (odometer deltas)
- Unit price calculations (amount / liters)
- Consumption metrics (L/100km, MPG)
- Cost per distance (cost/km, cost/mile)
- Unit conversions (metric ↔ imperial)
- Rolling window averages
- Brand/grade aggregations

**Action Required**: Phase 1 must include test cases for each calculation before any implementation begins.

### III. Local-First Architecture (NON-NEGOTIABLE)
✅ **PASS** - Architecture confirmed local-first:
- No email service (password reset out of scope for MVP)
- No external auth providers (email/password only)
- SQLite for single-user, PostgreSQL for multi-user (both local)
- No internet dependency for functionality
- Docker compose for local runtime

### IV. User Experience Priority
✅ **PASS** - UX requirements explicitly defined:
- Responsive design (FR-071: 360px mobile, 1280px desktop)
- Inline validation (FR-067, FR-068)
- Tooltips/glossary (FR-070)
- Performance targets (SC-003: <2s dashboard, SC-004: <500ms queries)
- Empty states (FR-054)
- Persistent action buttons (FR-069)

### V. Simplicity & Maintainability
✅ **PASS** - Stack follows YAGNI principles:
- Standard web app structure (frontend + backend)
- No unnecessary abstractions specified
- Clear handoff requirement implies maintainability focus
- Constitution explicitly enforces simplicity principle

### VI. Data Integrity & Security
✅ **PASS** - Security requirements documented:
- Tenant isolation (FR-007, FR-063)
- Odometer validation (FR-030)
- Input validation (FR-031, FR-032)
- Password hashing (FR-061)
- Secure session cookies (FR-062)
- Auth event logging (FR-064)

### VII. Technology Stack Constraints
✅ **PASS** - Stack matches constitution exactly:
- Frontend: ViteJS + TailwindCSS
- Backend: Python 3.11+ + FastAPI
- Database: SQLite/PostgreSQL
- Testing: pytest, Vitest
- Runtime: Docker + docker-compose

**Gate Status**: ✅ **PASS** - All non-negotiable principles satisfied. Proceed to Phase 0 research.

## Project Structure

### Documentation (this feature)

```
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```
backend/
├── src/
│   ├── models/          # SQLAlchemy ORM models (User, Vehicle, FillUp)
│   ├── schemas/         # Pydantic request/response schemas
│   ├── services/        # Business logic (calculations, aggregations)
│   ├── api/             # FastAPI route handlers
│   │   ├── auth.py      # Sign-up, sign-in, sign-out endpoints
│   │   ├── vehicles.py  # Vehicle CRUD endpoints
│   │   ├── fillups.py   # Fill-up CRUD + history endpoints
│   │   ├── stats.py     # Dashboard statistics, brand comparison
│   │   └── users.py     # User profile, preferences, data export
│   ├── db/              # Database connection, migrations (Alembic)
│   ├── auth/            # Password hashing, session management
│   └── main.py          # FastAPI app initialization
└── tests/
    ├── unit/            # Pure calculation logic tests (MUST run first for TDD)
    │   ├── test_calculations.py
    │   ├── test_conversions.py
    │   └── test_validators.py
    ├── integration/     # API endpoint tests with test DB
    │   ├── test_auth_flow.py
    │   ├── test_fillup_crud.py
    │   └── test_statistics.py
    └── contract/        # OpenAPI schema validation tests

frontend/
├── src/
│   ├── components/      # Reusable UI components
│   │   ├── forms/       # FillUpForm, VehicleForm, validation
│   │   ├── charts/      # Line charts for cost/consumption over time
│   │   ├── cards/       # Dashboard summary cards
│   │   └── layout/      # Header, navigation, mobile menu
│   ├── pages/           # Route-level components
│   │   ├── Dashboard.jsx
│   │   ├── History.jsx
│   │   ├── AddFillUp.jsx
│   │   ├── EditFillUp.jsx
│   │   ├── Vehicles.jsx
│   │   ├── Settings.jsx
│   │   ├── BrandComparison.jsx
│   │   ├── SignIn.jsx
│   │   └── SignUp.jsx
│   ├── services/        # API client functions
│   │   ├── api.js       # Axios/fetch wrapper
│   │   ├── auth.js      # Auth API calls
│   │   ├── fillups.js   # Fill-up API calls
│   │   └── vehicles.js  # Vehicle API calls
│   ├── utils/           # Unit conversion, formatting helpers
│   ├── App.jsx          # Root component with routing
│   └── main.jsx         # Vite entry point
└── tests/               # Vitest tests (if frontend logic warrants)

docker-compose.yml       # Orchestrates backend, frontend, database containers
Dockerfile.backend       # Python + FastAPI image
Dockerfile.frontend      # Node + Vite image (production build)
README.md                # Points to specs/001-fuel-tracker-mvp/quickstart.md
```

**Structure Decision**: Web application structure (Option 2) selected. Backend and frontend are separated for clear responsibility boundaries. Backend handles data persistence, calculations, and API. Frontend handles presentation, user interaction, and API consumption. Both are containerized for reproducible local development. Test structure follows test-first discipline with unit tests as the foundation for calculation correctness.

## Complexity Tracking

*Fill ONLY if Constitution Check has violations that must be justified*

No violations. All constitution principles satisfied by design.

---

## Post-Design Constitution Re-Check

*Re-evaluation after Phase 1 design artifacts generated*

### Constitution Principle Compliance (Final)

✅ **I. Precision & Clarity**: All design artifacts (data-model.md, contracts/openapi.yaml, quickstart.md) provide concrete, unambiguous specifications with measurable constraints.

✅ **II. Test-First for Calculations**: research.md explicitly documents all calculation formulas with TDD requirements. Implementation plan mandates unit tests BEFORE calculation logic.

✅ **III. Local-First Architecture**: Architecture confirmed local-first with Docker compose runtime, SQLite/PostgreSQL local databases, no external services.

✅ **IV. User Experience Priority**: API contracts include all UX requirements (inline validation, responsive design support, performance targets documented in research.md).

✅ **V. Simplicity & Maintainability**: Standard web application structure with clear separation (backend/frontend), minimal abstractions, documented patterns in research.md.

✅ **VI. Data Integrity & Security**: Data model includes all integrity constraints (foreign keys, CHECK constraints, tenant isolation at query layer), security measures documented in research.md (password hashing, session cookies, validation).

✅ **VII. Technology Stack Constraints**: All design artifacts use mandated stack: FastAPI, ViteJS, TailwindCSS, SQLite/PostgreSQL, pytest, Docker.

**Final Gate Status**: ✅ **PASS** - All principles remain satisfied post-design. No violations introduced. Proceed to Phase 2 (tasks.md generation via `/speckit.tasks`).
