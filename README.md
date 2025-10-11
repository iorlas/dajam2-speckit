# Fuel Tracker MVP

A local-first web application that enables drivers to track fuel consumption, costs, and efficiency metrics across multiple vehicles.

## Quick Start

For complete setup and usage instructions, see:

**[Quick Start Guide](specs/001-fuel-tracker-mvp/quickstart.md)**

## Features

- 🚗 **Vehicle Management**: Track multiple vehicles with detailed information
- ⛽ **Fill-Up Tracking**: Record fuel purchases with receipt details
- 📊 **Consumption Metrics**: Automatic calculation of L/100km, MPG, cost per km
- 📈 **Dashboard Analytics**: View trends, rolling averages, and aggregated statistics
- 🔄 **Brand Comparison**: Compare fuel brands and grades for cost optimization
- 🌍 **Unit Preferences**: Switch between metric and imperial units
- 📤 **Data Export**: Download your data as CSV
- 🔒 **Privacy First**: Local-first architecture with full data control

## Architecture

- **Backend**: FastAPI + SQLAlchemy + PostgreSQL/SQLite
- **Frontend**: React + ViteJS + TailwindCSS + Recharts
- **Deployment**: Docker Compose for local development

## Project Structure

```
backend/          # Python FastAPI backend
  src/           # Application code (models, services, API endpoints)
  tests/         # Unit and integration tests
  alembic/       # Database migrations

frontend/         # React frontend
  src/           # UI components, pages, and services

specs/           # Feature specifications and documentation
  001-fuel-tracker-mvp/
    spec.md      # Feature requirements
    plan.md      # Implementation plan
    tasks.md     # Task breakdown
    quickstart.md # Setup instructions
```

## Getting Started

1. Clone the repository
2. Follow the **[Quick Start Guide](specs/001-fuel-tracker-mvp/quickstart.md)**
3. Start tracking your fuel consumption!

## Development

- **Language**: Python 3.11+ (backend), ES2020+ (frontend)
- **Framework**: FastAPI, React
- **Database**: PostgreSQL (production), SQLite (development)
- **Testing**: pytest (backend), Vitest (frontend)
- **Code Quality**: ruff, ESLint, Prettier

## Success Criteria

- ✅ Dashboard loads < 2 seconds for 5,000 entries
- ✅ Query p95 latency < 500ms server-side
- ✅ App accessible within 5 minutes of `docker compose up`
- ✅ Data export < 10 seconds for 5,000 entries
- ✅ Responsive layout (360px-1280px+)

## License

See project license for details.

## Contributing

This project follows test-driven development and maintains high code quality standards. See the specification documents in `specs/001-fuel-tracker-mvp/` for detailed requirements and implementation guidelines.
