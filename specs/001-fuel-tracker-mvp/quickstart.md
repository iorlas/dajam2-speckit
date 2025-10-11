# Quickstart Guide: Fuel Tracker MVP

**Feature**: 001-fuel-tracker-mvp
**Target**: Local development environment
**Estimated setup time**: 5 minutes (SC-008)

## Prerequisites

Before you begin, ensure you have these tools installed on your machine:

- **Docker** (version 20.10 or later)
- **Docker Compose** (version 2.0 or later)
- **Git** (version 2.30 or later)

### Verify Prerequisites

Run these commands to check your installation:

```bash
docker --version
# Expected: Docker version 20.10.x or higher

docker compose version
# Expected: Docker Compose version v2.x.x or higher

git --version
# Expected: git version 2.30.x or higher
```

If any tool is missing, install it from:
- Docker: https://docs.docker.com/get-docker/
- Git: https://git-scm.com/downloads

---

## Quick Start (1 Command)

Clone the repository and start the application:

```bash
# Clone the repository
git clone <repository-url>
cd fuel-tracker-mvp

# Start all services (backend, frontend, database)
docker compose up
```

**That's it!** The application will be available at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs (Swagger UI)

Wait for the logs to show:
```
backend_1   | INFO: Uvicorn running on http://0.0.0.0:8000
frontend_1  | Local: http://localhost:3000/
db_1        | database system is ready to accept connections
```

Open your browser to http://localhost:3000 and sign up to start tracking fuel!

---

## Project Structure

```
fuel-tracker-mvp/
├── backend/               # FastAPI backend
│   ├── src/               # Python source code
│   ├── tests/             # Backend tests (pytest)
│   ├── requirements.txt   # Python dependencies
│   └── Dockerfile         # Backend container image
├── frontend/              # ViteJS + React frontend
│   ├── src/               # Frontend source code
│   ├── tests/             # Frontend tests (Vitest)
│   ├── package.json       # Node dependencies
│   └── Dockerfile         # Frontend container image
├── docker-compose.yml     # Orchestrates all services
├── README.md              # Points here
└── specs/001-fuel-tracker-mvp/  # Feature documentation
    ├── spec.md            # Requirements
    ├── plan.md            # Implementation plan
    ├── data-model.md      # Database design
    ├── contracts/         # API contracts (OpenAPI)
    └── quickstart.md      # This file
```

---

## Development Workflow

### Running Tests

**Backend tests** (pytest):
```bash
# Run all backend tests
docker compose exec backend pytest

# Run specific test file
docker compose exec backend pytest tests/unit/test_calculations.py

# Run with coverage
docker compose exec backend pytest --cov=src --cov-report=term
```

**Frontend tests** (Vitest, if implemented):
```bash
# Run all frontend tests
docker compose exec frontend npm test

# Run in watch mode
docker compose exec frontend npm test -- --watch
```

### Database Migrations

**Create a new migration** (after modifying SQLAlchemy models):
```bash
# Generate migration automatically
docker compose exec backend alembic revision --autogenerate -m "Add new field"

# Review the generated migration file in backend/alembic/versions/

# Apply the migration
docker compose exec backend alembic upgrade head
```

**Check current migration status**:
```bash
docker compose exec backend alembic current
```

**Rollback a migration**:
```bash
docker compose exec backend alembic downgrade -1
```

### Code Quality Checks

**Backend linting and formatting**:
```bash
# Check code style (ruff)
docker compose exec backend ruff check .

# Auto-fix issues
docker compose exec backend ruff check --fix .

# Format code (black)
docker compose exec backend black .

# Type checking (mypy)
docker compose exec backend mypy src/
```

**Frontend linting and formatting**:
```bash
# Check code style (ESLint)
docker compose exec frontend npm run lint

# Auto-fix issues
docker compose exec frontend npm run lint -- --fix

# Format code (Prettier)
docker compose exec frontend npm run format
```

### Viewing Logs

**View logs for all services**:
```bash
docker compose logs -f
```

**View logs for specific service**:
```bash
# Backend logs
docker compose logs -f backend

# Frontend logs
docker compose logs -f frontend

# Database logs
docker compose logs -f db
```

### Stopping and Restarting

**Stop all services** (containers remain):
```bash
docker compose stop
```

**Start stopped services**:
```bash
docker compose start
```

**Stop and remove containers** (data persists in volumes):
```bash
docker compose down
```

**Stop and remove containers + volumes** (⚠️ deletes all data):
```bash
docker compose down -v
```

---

## Configuration

### Environment Variables

Create `.env` files for environment-specific configuration:

**Backend** (`backend/.env`):
```env
# Database connection
DATABASE_URL=postgresql://fueltracker:password@db:5432/fueltracker
# For SQLite: DATABASE_URL=sqlite:///./fueltracker.db

# Session configuration
SESSION_SECRET_KEY=your-secret-key-change-this-in-production
SESSION_TIMEOUT_HOURS=24

# CORS (allowed frontend origins)
CORS_ORIGINS=http://localhost:3000

# Logging
LOG_LEVEL=INFO
```

**Frontend** (`frontend/.env`):
```env
# API base URL
VITE_API_BASE_URL=http://localhost:8000/api/v1

# Feature flags (optional)
VITE_ENABLE_DEBUG=true
```

### Switching Between SQLite and PostgreSQL

**Use SQLite** (single-user, zero config):
1. Edit `backend/.env`: `DATABASE_URL=sqlite:///./fueltracker.db`
2. Comment out `db` service in `docker-compose.yml`
3. Restart backend: `docker compose restart backend`

**Use PostgreSQL** (multi-user, production-ready):
1. Edit `backend/.env`: `DATABASE_URL=postgresql://fueltracker:password@db:5432/fueltracker`
2. Ensure `db` service is uncommented in `docker-compose.yml`
3. Restart all services: `docker compose restart`

---

## Troubleshooting

### Issue: Port Already in Use

**Symptom**: Error like `bind: address already in use`

**Solution**: Another service is using port 3000, 8000, or 5432. Either:
1. Stop the conflicting service, or
2. Change ports in `docker-compose.yml`:
   ```yaml
   ports:
     - "3001:3000"  # Change 3000 -> 3001
   ```

### Issue: Database Connection Failed

**Symptom**: Backend logs show `could not connect to server`

**Solution**:
1. Check database is running: `docker compose ps db`
2. Wait 10 seconds for PostgreSQL to initialize (first startup)
3. Verify `DATABASE_URL` in `backend/.env` matches docker-compose service name (`db`)

### Issue: Frontend Not Loading

**Symptom**: Browser shows "Cannot GET /" or blank page

**Solution**:
1. Check frontend is running: `docker compose ps frontend`
2. View frontend logs: `docker compose logs frontend`
3. Ensure Vite dev server started (look for "Local: http://localhost:3000/")
4. Hard refresh browser: Ctrl+Shift+R (Windows/Linux) or Cmd+Shift+R (Mac)

### Issue: Hot Reload Not Working

**Symptom**: Code changes don't reflect in browser without full restart

**Solution**:
1. Verify source code is mounted as volume in `docker-compose.yml`:
   ```yaml
   volumes:
     - ./frontend/src:/app/src
   ```
2. Restart the service: `docker compose restart frontend`
3. Check file permissions (especially on Linux with SELinux)

### Issue: Tests Failing

**Symptom**: `pytest` or `npm test` commands fail

**Solution**:
1. Ensure test database is separate from dev database
2. Run migrations: `docker compose exec backend alembic upgrade head`
3. Check test fixtures are properly set up
4. View detailed test output: `docker compose exec backend pytest -v`

### Issue: Migration Conflicts

**Symptom**: Alembic shows "multiple heads" or migration conflicts

**Solution**:
```bash
# Check migration status
docker compose exec backend alembic heads

# Merge conflicting migrations
docker compose exec backend alembic merge heads -m "Merge migrations"

# Apply merged migration
docker compose exec backend alembic upgrade head
```

---

## Data Management

### Export Data

Export your fuel tracking data to CSV:

```bash
# Via API (requires authentication)
curl -X GET http://localhost:8000/api/v1/users/me/export \
  -H "Cookie: session=your-session-cookie" \
  -o fuel_data.csv
```

Or use the frontend: Settings → Export Data → Download CSV

### Backup Database

**PostgreSQL backup**:
```bash
# Backup to file
docker compose exec db pg_dump -U fueltracker fueltracker > backup.sql

# Restore from file
docker compose exec -T db psql -U fueltracker fueltracker < backup.sql
```

**SQLite backup**:
```bash
# Copy database file
docker compose exec backend cp /app/fueltracker.db /app/backup.db

# Or copy from container to host
docker compose cp backend:/app/fueltracker.db ./backup.db
```

### Reset Database

⚠️ **Warning**: This deletes all data permanently!

```bash
# Stop containers and remove volumes
docker compose down -v

# Start fresh
docker compose up
```

---

## Performance Tuning

### Database Indexes

Indexes are created automatically via Alembic migrations. To verify:

```bash
docker compose exec db psql -U fueltracker -d fueltracker -c "\\di"
```

Expected indexes:
- `users.email` (unique)
- `vehicles.user_id`
- `fillups.vehicle_id`
- `fillups.date`
- `fillups (vehicle_id, date DESC, odometer_reading)`

### Query Performance

Monitor slow queries in development:

```bash
# Enable slow query logging (PostgreSQL)
docker compose exec db psql -U fueltracker -d fueltracker -c \
  "ALTER DATABASE fueltracker SET log_min_duration_statement = 200;"
```

View slow queries in database logs:
```bash
docker compose logs db | grep "duration:"
```

### Frontend Bundle Size

Check frontend build size:

```bash
docker compose exec frontend npm run build

# View bundle analysis
docker compose exec frontend npm run build -- --report
```

---

## API Documentation

### Interactive API Docs (Swagger UI)

Visit http://localhost:8000/docs while the backend is running.

Features:
- Browse all endpoints with request/response schemas
- Test API calls directly from the browser
- View validation rules and constraints
- Download OpenAPI spec as JSON/YAML

### Alternative API Docs (ReDoc)

Visit http://localhost:8000/redoc for an alternative documentation view.

### OpenAPI Spec File

Download the OpenAPI specification:
```bash
curl http://localhost:8000/openapi.json > openapi.json
```

Or view the static spec in repository:
```
specs/001-fuel-tracker-mvp/contracts/openapi.yaml
```

---

## Next Steps

1. **Sign up**: Create your first account at http://localhost:3000/signup
2. **Add vehicle**: Click "Add Vehicle" to start tracking
3. **Record fill-up**: Add your first fuel purchase
4. **Explore dashboard**: View your consumption metrics and statistics
5. **Run tests**: Ensure everything works with `docker compose exec backend pytest`

For development:
- Read the feature spec: `specs/001-fuel-tracker-mvp/spec.md`
- Review data model: `specs/001-fuel-tracker-mvp/data-model.md`
- Study API contracts: `specs/001-fuel-tracker-mvp/contracts/openapi.yaml`
- Check implementation plan: `specs/001-fuel-tracker-mvp/plan.md`

---

## Support

If you encounter issues not covered here:
1. Check logs: `docker compose logs`
2. Verify prerequisites are met (Docker, Docker Compose versions)
3. Ensure no port conflicts (3000, 8000, 5432)
4. Review the full feature specification for expected behavior

**Success Criteria**: You should be able to run `git clone` → `docker compose up` → access the app at localhost within 5 minutes (SC-008).
