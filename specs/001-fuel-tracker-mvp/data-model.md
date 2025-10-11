# Data Model: Fuel Tracker MVP

**Feature**: 001-fuel-tracker-mvp
**Date**: 2025-10-11
**Source**: Extracted from spec.md Key Entities section and functional requirements

## Entity Relationship Diagram

```
┌─────────────────────────────────────┐
│ User                                │
├─────────────────────────────────────┤
│ id: INTEGER PK                      │
│ email: VARCHAR(255) UNIQUE NOT NULL │
│ password_hash: VARCHAR(255)         │
│ display_name: VARCHAR(100)          │
│ preferred_distance_unit: ENUM       │  Default: 'km'
│ preferred_volume_unit: ENUM         │  Default: 'liters'
│ timezone: VARCHAR(50)               │  Default: browser timezone
│ created_at: TIMESTAMP               │
│ updated_at: TIMESTAMP               │
└─────────────────────────────────────┘
           │
           │ 1:N
           ▼
┌─────────────────────────────────────┐
│ Vehicle                             │
├─────────────────────────────────────┤
│ id: INTEGER PK                      │
│ user_id: INTEGER FK → User.id       │
│ name: VARCHAR(100) NOT NULL         │  Required label
│ make: VARCHAR(50)                   │  Optional
│ model: VARCHAR(50)                  │  Optional
│ year: INTEGER                       │  Optional
│ fuel_type: VARCHAR(30)              │  Optional
│ created_at: TIMESTAMP               │
│ updated_at: TIMESTAMP               │
└─────────────────────────────────────┘
           │
           │ 1:N
           ▼
┌─────────────────────────────────────┐
│ FillUp                              │
├─────────────────────────────────────┤
│ id: INTEGER PK                      │
│ vehicle_id: INTEGER FK → Vehicle.id │
│ date: DATE NOT NULL                 │
│ odometer_reading: INTEGER NOT NULL  │  In kilometers (canonical)
│ station_name: VARCHAR(100)          │
│ fuel_brand: VARCHAR(50)             │  Free text
│ fuel_grade: VARCHAR(50)             │  Free text
│ quantity_liters: DECIMAL(10,2)      │  Canonical metric unit
│ total_amount_usd: DECIMAL(10,2)     │  USD only for MVP
│ notes: TEXT(500)                    │  Optional, max 500 chars
│ created_at: TIMESTAMP               │
│ updated_at: TIMESTAMP               │
└─────────────────────────────────────┘
```

## Entity Definitions

### User

Represents an individual driver account with authentication credentials and display preferences.

**Attributes**:
- `id` (INTEGER, PK, AUTO_INCREMENT): Unique identifier
- `email` (VARCHAR(255), UNIQUE, NOT NULL): Login identifier, validated email format
- `password_hash` (VARCHAR(255), NOT NULL): Bcrypt/Argon2 hashed password, never plain text
- `display_name` (VARCHAR(100), NULLABLE): User's preferred name for display
- `preferred_distance_unit` (ENUM('km', 'mi'), DEFAULT 'km'): Display preference for distances
- `preferred_volume_unit` (ENUM('liters', 'gallons'), DEFAULT 'liters'): Display preference for fuel volumes
- `timezone` (VARCHAR(50), DEFAULT 'UTC'): User's timezone for date/time display (IANA format, e.g., 'America/New_York')
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Account creation timestamp
- `updated_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP ON UPDATE): Last modification timestamp

**Constraints**:
- Email MUST be unique across all users
- Email MUST match standard email regex pattern
- Password MUST be hashed before storage (never store plain text)

**Relationships**:
- One User has many Vehicles (1:N)
- Cascade delete: When user deleted, delete all associated vehicles and fill-ups

**Validation Rules** (from FR-002, FR-003):
- Email format validation before insert
- Password policy enforced at application layer: minimum 8 characters, at least 1 letter and 1 number

**Indexes**:
- PRIMARY KEY on `id`
- UNIQUE INDEX on `email`

---

### Vehicle

Represents a car or vehicle being tracked by a user. Vehicles belong to exactly one user and can have multiple fill-up entries.

**Attributes**:
- `id` (INTEGER, PK, AUTO_INCREMENT): Unique identifier
- `user_id` (INTEGER, FK → User.id, NOT NULL): Owner of the vehicle
- `name` (VARCHAR(100), NOT NULL): User-provided label (e.g., "My Honda", "Work Truck")
- `make` (VARCHAR(50), NULLABLE): Manufacturer (e.g., "Honda", "Toyota")
- `model` (VARCHAR(50), NULLABLE): Model name (e.g., "Civic", "Camry")
- `year` (INTEGER, NULLABLE): Model year (e.g., 2020)
- `fuel_type` (VARCHAR(30), NULLABLE): Fuel type (e.g., "Gasoline", "Diesel", "Electric")
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Vehicle creation timestamp
- `updated_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP ON UPDATE): Last modification timestamp

**Constraints**:
- `name` is required (user must provide a label)
- `user_id` MUST reference existing User (foreign key constraint)
- CHECK: `year` >= 1900 AND `year` <= CURRENT_YEAR + 1 (if provided)

**Relationships**:
- Many Vehicles belong to one User (N:1)
- One Vehicle has many FillUps (1:N)
- Cascade delete: When vehicle deleted, delete all associated fill-ups (with user confirmation per FR-019a)

**Validation Rules** (from FR-016, FR-019a):
- Name cannot be empty string (trim whitespace)
- Deletion requires explicit user confirmation when fill-ups exist

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `user_id` (frequent queries: fetch all vehicles for a user)
- COMPOSITE INDEX on `(user_id, created_at)` for vehicle list ordering

---

### FillUp

Represents a single fuel purchase and refueling event. Fill-ups are linked to a vehicle and used to calculate consumption metrics.

**Attributes**:
- `id` (INTEGER, PK, AUTO_INCREMENT): Unique identifier
- `vehicle_id` (INTEGER, FK → Vehicle.id, NOT NULL): Associated vehicle
- `date` (DATE, NOT NULL): Date of fill-up (cannot be in the future)
- `odometer_reading` (INTEGER, NOT NULL): Odometer value in kilometers (canonical metric unit)
- `station_name` (VARCHAR(100), NOT NULL): Gas station name/location
- `fuel_brand` (VARCHAR(50), NOT NULL): Fuel brand name (free text, user-entered)
- `fuel_grade` (VARCHAR(50), NOT NULL): Fuel grade (free text, user-entered, e.g., "Regular", "Premium")
- `quantity_liters` (DECIMAL(10,2), NOT NULL): Fuel volume in liters (canonical metric unit, 2 decimal precision)
- `total_amount_usd` (DECIMAL(10,2), NOT NULL): Total cost in USD (MVP currency, 2 decimal precision)
- `notes` (TEXT(500), NULLABLE): Optional user notes (max 500 characters)
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Entry creation timestamp
- `updated_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP ON UPDATE): Last modification timestamp

**Constraints**:
- `vehicle_id` MUST reference existing Vehicle (foreign key constraint)
- CHECK: `date` <= CURRENT_DATE (no future dates per FR-032)
- CHECK: `odometer_reading` >= 0 (non-negative)
- CHECK: `quantity_liters` > 0 (strictly positive per FR-031)
- CHECK: `total_amount_usd` > 0 (strictly positive per FR-031)
- CHECK: LENGTH(`notes`) <= 500 (if provided, per FR-024)

**Relationships**:
- Many FillUps belong to one Vehicle (N:1)
- Each FillUp implicitly references the previous FillUp for the same vehicle (ordered by date, then odometer) for metric calculations

**Validation Rules** (from FR-030, FR-031, FR-032, FR-034):
- Odometer reading MUST be greater than previous reading for same vehicle (validated at application layer before insert/update)
- Date cannot be beyond current date (validated at database CHECK and application layer)
- Quantity and amount must be positive (non-zero)
- Chronological order maintained when dates edited (application recalculates metrics)

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `vehicle_id` (frequent queries: fetch all fill-ups for a vehicle)
- INDEX on `date` DESC (history sorted by date, newest first per FR-027)
- COMPOSITE INDEX on `(vehicle_id, date DESC, odometer_reading)` for chronological ordering and previous fill-up lookup
- INDEX on `fuel_brand` (filtering for brand comparison per FR-055)
- INDEX on `fuel_grade` (filtering for grade comparison)

---

## Derived Entities (Not Stored)

These are calculated on-demand from base entities, not persisted in the database.

### Calculated Metrics (Per Fill-Up)

Computed for each FillUp entry (except the first for a vehicle, which has no previous entry).

**Attributes**:
- `distance_since_last` (INTEGER): current_odometer - previous_odometer (in km)
- `unit_price` (DECIMAL(10,2)): total_amount_usd / quantity_liters (USD per liter)
- `consumption_metric` (DECIMAL(10,1)): (quantity_liters / distance_since_last) × 100 (L/100km)
- `consumption_imperial` (DECIMAL(10,1)): (distance_since_last × 0.621371) / (quantity_liters / 3.78541) (MPG)
- `cost_per_km` (DECIMAL(10,2)): total_amount_usd / distance_since_last (when distance > 0)
- `cost_per_mile` (DECIMAL(10,2)): total_amount_usd / (distance_since_last × 0.621371) (when distance > 0)

**Calculation Logic**:
- Requires identifying the previous fill-up for the same vehicle (ORDER BY date ASC, odometer_reading ASC)
- If no previous fill-up exists (first entry), metrics are null/not calculated
- Only include in averages if distance_since_last > 0 (per FR-043)

**Implementation Notes** (from research.md):
- Calculate in backend service layer, not in database triggers
- TDD: Write tests for each calculation formula BEFORE implementation
- Handle edge cases: division by zero, first entry, negative distances (validation failure)

---

### Aggregate Statistics

Computed across multiple FillUps for dashboard and brand comparison views.

**Rolling Window Averages** (per FR-041, FR-056):
- `avg_consumption` (DECIMAL(10,1)): Average L/100km or MPG over selected period
- `avg_cost_per_liter` (DECIMAL(10,2)): Average unit price over selected period
- `avg_cost_per_km` (DECIMAL(10,2)): Average cost per distance over selected period
- `avg_distance_per_day` (DECIMAL(10,0)): Total distance / number of days in period
- `total_spend` (DECIMAL(10,2)): Sum of total_amount_usd over period
- `total_distance` (INTEGER): Sum of distance_since_last over period

**Period Options** (per FR-052):
- Last 30 days (default)
- Last 90 days
- Year-to-date (Jan 1 to today)
- Custom date range (user-specified start and end dates)

**Brand/Grade Comparison** (per FR-055, FR-042):
- Group by `fuel_brand` and `fuel_grade`
- Compute: avg_consumption, avg_cost_per_liter, avg_cost_per_km, fillup_count
- Only include fill-ups with distance_since_last > 0 for consumption averages

**Vehicle Filtering** (per FR-022):
- Aggregate statistics can be filtered by individual vehicle or "All Vehicles"
- When "All Vehicles" selected, aggregate across all user's vehicles

---

## Data Storage Decisions

### Canonical Units (from FR-013, FR-014)

All measurements stored in **metric units** at database level:
- Distances: kilometers (INTEGER)
- Volumes: liters (DECIMAL with 2 decimal places)
- Currency: USD (DECIMAL with 2 decimal places)

**Rationale**: Single source of truth prevents data inconsistencies. User preferences (km vs mi, L vs gal) applied only at display layer via conversion functions.

### Display Formatting (from FR-044 through FR-048)

When rendering to frontend:
- Currency: 2 decimal places, locale-aware (e.g., "$12.34")
- Volumes: 2 decimal places (e.g., "45.50 L")
- Unit prices: 2 decimal places (e.g., "$1.25/L")
- Efficiency: 1 decimal place (e.g., "8.5 L/100km" or "27.6 MPG")
- Distances: integer, no decimals (e.g., "450 km")

### Migrations Strategy (from research.md)

Use **Alembic** for schema versioning:
1. Initial migration creates User, Vehicle, FillUp tables with constraints
2. Auto-generate migrations when models change (`alembic revision --autogenerate`)
3. Run migrations on container startup (entrypoint script)
4. Test migrations against both SQLite and PostgreSQL

---

## Data Integrity Rules

### Referential Integrity
- Foreign key constraints enforced at database level
- ON DELETE CASCADE for User → Vehicle → FillUp relationships (with application-level confirmation)

### Tenant Isolation (from FR-007, FR-063)
- All queries for Vehicles MUST filter by `user_id = current_user.id`
- All queries for FillUps MUST join Vehicle and filter by `vehicle.user_id = current_user.id`
- Integration tests MUST verify cross-user data access returns empty results

### Monotonic Odometer Validation (from FR-030)
- Before inserting/updating FillUp, query previous fill-up for same vehicle
- Assert: `new_odometer > previous_odometer`
- Reject with validation error if constraint violated

### Chronological Consistency (from FR-034)
- When fill-up date is edited, recalculate metrics for affected entries
- Maintain chronological order by date, then odometer for previous-entry lookups

---

## Sample Data

### Example User
```json
{
  "id": 1,
  "email": "driver@example.com",
  "password_hash": "$2b$12$...",
  "display_name": "Alex Driver",
  "preferred_distance_unit": "km",
  "preferred_volume_unit": "liters",
  "timezone": "America/New_York",
  "created_at": "2025-01-15T10:00:00Z",
  "updated_at": "2025-01-15T10:00:00Z"
}
```

### Example Vehicle
```json
{
  "id": 1,
  "user_id": 1,
  "name": "My Honda Civic",
  "make": "Honda",
  "model": "Civic",
  "year": 2020,
  "fuel_type": "Gasoline",
  "created_at": "2025-01-15T10:05:00Z",
  "updated_at": "2025-01-15T10:05:00Z"
}
```

### Example FillUps (Chronological Sequence)
```json
[
  {
    "id": 1,
    "vehicle_id": 1,
    "date": "2025-01-16",
    "odometer_reading": 45000,
    "station_name": "Shell Downtown",
    "fuel_brand": "Shell",
    "fuel_grade": "Regular",
    "quantity_liters": 40.00,
    "total_amount_usd": 50.00,
    "notes": "First fill-up for tracking",
    "created_at": "2025-01-16T08:30:00Z"
  },
  {
    "id": 2,
    "vehicle_id": 1,
    "date": "2025-01-23",
    "odometer_reading": 45450,
    "station_name": "BP Highway",
    "fuel_brand": "BP",
    "fuel_grade": "Premium",
    "quantity_liters": 38.50,
    "total_amount_usd": 55.00,
    "notes": null,
    "created_at": "2025-01-23T07:15:00Z"
  }
]
```

**Calculated Metrics for FillUp ID 2**:
- distance_since_last: 450 km
- unit_price: $1.43/L
- consumption_metric: 8.6 L/100km
- consumption_imperial: 27.4 MPG
- cost_per_km: $0.12
- cost_per_mile: $0.20

---

## Performance Considerations

### Expected Data Volumes (from SC-004)
- Up to 5,000 FillUp entries per user
- Dashboard queries must complete in <500ms p95
- History pagination: 25 entries per page

### Query Optimization Strategies
1. **Indexes**: All foreign keys and frequently filtered columns indexed
2. **Composite indexes**: (vehicle_id, date DESC) for chronological queries
3. **Pagination**: Use LIMIT/OFFSET with indexed date column
4. **Eager loading**: Use SQLAlchemy joinedload() to prevent N+1 queries
5. **Aggregation**: Compute rolling averages with SQL window functions or in-memory (benchmark both)

### Caching Considerations (Future Enhancement)
- Dashboard summary statistics could be cached with 5-minute TTL
- Invalidate cache on fill-up create/update/delete
- Not required for MVP (performance targets met with indexes alone)

---

## Summary

This data model supports all functional requirements (FR-001 through FR-073) with:
- **3 core entities**: User, Vehicle, FillUp
- **2 derived entity types**: Calculated Metrics (per fill-up), Aggregate Statistics (dashboard)
- **Canonical metric storage**: All measurements in km/L, converted on display
- **Strong constraints**: Foreign keys, CHECK constraints, application-level validation
- **Tenant isolation**: user_id filtering on all queries
- **Test-first discipline**: TDD for all calculation logic before implementation

Proceed to API contract generation (Phase 1 next step).
