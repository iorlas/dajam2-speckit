<!--
Sync Impact Report:
Version: 1.0.0 → 1.0.1
Modified principles:
  - III. Local-First Architecture - clarified "no deployment" aspect
  - VII. Technology Stack Constraints - removed deployment references
Modified sections:
  - Technology Stack - clarified local development focus
  - Quality Gates - removed deployment validation
Removed sections: None
Templates status:
  ✅ plan-template.md - aligned (Constitution Check section ready)
  ✅ spec-template.md - aligned (requirements structure matches principles)
  ✅ tasks-template.md - aligned (test-first workflow, phase structure)
Follow-up TODOs: None
-->

# Fuel Tracker Constitution

## Core Principles

### I. Precision & Clarity (NON-NEGOTIABLE)

All specifications, code, and documentation MUST be precise and unambiguous. Avoid vague requirements or unclear acceptance criteria. Every feature MUST have concrete, measurable success criteria and well-defined boundaries. When in doubt, ask for clarification rather than assume.

**Rationale**: The application handles financial and measurement data where precision is critical. Ambiguity leads to calculation errors, data corruption, and user distrust. Clear requirements enable confident implementation and reduce rework.

### II. Test-First for Calculations (NON-NEGOTIABLE)

All calculation logic MUST follow TDD discipline:
- Write tests FIRST that encode the expected calculation behavior
- Ensure tests FAIL before implementation
- Implement calculation logic to pass tests
- Tests cover edge cases: zero values, negative deltas, division by zero, unit conversions, rounding

**Rationale**: Financial and fuel efficiency calculations are the core value proposition. Errors undermine user trust and product utility. Test-first ensures correctness from the start and prevents regression.

### III. Local-First Architecture (NON-NEGOTIABLE)

The application MUST be fully functional locally without internet connectivity or third-party services:
- No email sending (skip password reset flows requiring email)
- No user management requiring external services
- No OAuth, SSO, or external authentication providers
- Data stored locally (SQLite for local development, PostgreSQL for multi-user scenarios)
- All features work offline
- No deployment infrastructure required - application runs locally via `docker compose up`

**Rationale**: This is a local-first application designed to run on the user's machine without deployment. Users own their data and do not depend on external services or cloud infrastructure. Local-first ensures privacy, reliability, and independence from third-party availability.

### IV. User Experience Priority

Every feature MUST prioritize user experience:
- Responsive design (mobile ≥360px, desktop ≥1280px)
- Inline validation with helpful messages
- Clear tooltips and glossary for metrics
- Sticky action buttons for frequent operations
- Empty states with actionable guidance
- Fast feedback (<2 seconds for page render, <500ms p95 for queries)

**Rationale**: A fuel tracker is used frequently in real-world conditions (gas stations, mobile). Poor UX leads to data entry errors, frustration, and abandonment. Good UX drives adoption and accuracy.

### V. Simplicity & Maintainability

Keep architecture and code simple:
- Prefer straightforward solutions over clever abstractions
- Avoid premature optimization
- YAGNI (You Aren't Gonna Need It): implement only what's specified
- Consistent patterns across similar features
- Code must be readable and maintainable by a new team starting tomorrow

**Rationale**: The codebase will be handed off to a new team immediately post-launch. Complex architecture increases onboarding time, bug risk, and maintenance cost. Simple code is resilient code.

### VI. Data Integrity & Security

Production-ready data handling MUST enforce:
- Strict user/tenant isolation at query layer (users access only their data)
- Monotonic odometer validation per vehicle
- Prevent negative/zero quantities, future dates beyond today
- Password hashing (strong one-way), secure session cookies (HTTP-only, Secure)
- Database transaction integrity for all multi-step operations
- Logging of authentication events with correlation IDs

**Rationale**: Data leaks, corruption, or unauthorized access destroy user trust and violate privacy expectations. Even for local-first applications, security best practices prevent data corruption and maintain user trust.

### VII. Technology Stack Constraints

Stack decisions are locked for consistency:
- **Frontend**: ViteJS + TailwindCSS (responsive, utility-first)
- **Backend**: Python + FastAPI (async, type hints, fast)
- **Database**: SQLite for single-user local dev, PostgreSQL for multi-user scenarios (schema migrations via Alembic or similar)
- **Testing**: pytest (backend), Vitest (frontend if needed)
- **Local Runtime**: Dockerized, docker-compose for reproducible local environment

**Rationale**: Constraints prevent decision paralysis and tech debt. This stack balances modern best practices (fast dev cycles, strong typing) with simplicity (no complex build chains, minimal moving parts). Docker ensures consistent local development without deployment complexity.

## Technology Stack

| Layer | Technology | Justification |
|-------|------------|---------------|
| Frontend | ViteJS + TailwindCSS | Fast HMR, utility-first styling, small bundle size |
| Backend | Python 3.11+ + FastAPI | Type safety, async support, auto API docs, simple |
| Database | SQLite (single-user) / PostgreSQL (multi-user) | Zero config for local dev, robust for multi-user scenarios |
| Testing | pytest (backend), Vitest (frontend) | Industry standard, rich ecosystem, fast execution |
| Local Runtime | Docker + docker-compose | Reproducible environments, one-command local run |

**Constraints**:
- No third-party services integration (email, analytics, auth providers) unless explicitly approved
- No user management frameworks requiring external dependencies
- Local-first: all features work without internet
- No deployment infrastructure - application runs locally only

## Development Workflow

### Code Review Requirements

- Every PR MUST verify compliance with constitution principles
- Calculation logic MUST include tests (reject PRs without tests for calculations)
- Security checklist: data isolation, input validation, no exposed secrets
- UX checklist: responsive design, inline validation, empty states
- No complexity violations without documented justification

### Quality Gates

- All tests pass (unit, integration, contract)
- No type errors (mypy for backend, TypeScript strict mode for frontend)
- Linter passes (ruff/black for Python, ESLint/Prettier for frontend)
- Docker build succeeds
- Local run validation: `git clone` → `docker compose up` → application accessible at localhost

### Testing Discipline

- **Unit tests**: Pure functions, calculation logic, validators
- **Integration tests**: API endpoints, database queries, user journeys
- **Contract tests**: API schema validation, breaking change detection
- Coverage target: ≥80% for calculation and business logic

## Governance

This constitution supersedes all other practices and guides all feature development. Non-negotiable principles (marked NON-NEGOTIABLE) cannot be violated without amending this document.

### Amendment Procedure

1. Propose change with clear rationale and impact analysis
2. Review against existing features and templates
3. Update dependent templates (plan, spec, tasks) to maintain consistency
4. Increment version:
   - **MAJOR**: Backward-incompatible principle removal or redefinition
   - **MINOR**: New principle added or materially expanded guidance
   - **PATCH**: Clarifications, wording fixes, non-semantic refinements
5. Document amendment date and changes in sync impact report

### Compliance Review

- Constitution check MUST pass before Phase 0 research in plan.md
- Re-check after Phase 1 design
- Violations require documented justification in Complexity Tracking table

### Runtime Guidance

For agent-specific development guidance during feature implementation, refer to `.specify/templates/agent-file-template.md` (when present). This constitution defines governance and principles; agent guidance defines execution workflow.

**Version**: 1.0.1 | **Ratified**: 2025-10-11 | **Last Amended**: 2025-10-11
