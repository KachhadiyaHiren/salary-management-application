# Architecture & Design Notes

## Architecture Overview

```
┌─────────────────────────────────────────────────┐
│                  Browser (Next.js)               │
│  ┌─────────────┐  ┌──────────────────────────┐  │
│  │  Employees  │  │   Insights Dashboard     │  │
│  │  CRUD Table │  │   Charts + Metrics       │  │
│  └──────┬──────┘  └────────────┬─────────────┘  │
└─────────┼──────────────────────┼────────────────┘
          │   HTTP/JSON (Axios)  │
          ▼                      ▼
┌─────────────────────────────────────────────────┐
│              FastAPI Backend (:8000)             │
│  ┌──────────────┐    ┌───────────────────────┐  │
│  │  /employees  │    │  /insights            │  │
│  │  router      │    │  router               │  │
│  └──────┬───────┘    └───────────┬───────────┘  │
│         │                        │               │
│  ┌──────▼────────────────────────▼───────────┐  │
│  │         Service Layer                     │  │
│  │  employee_service | insight_service        │  │
│  └──────────────────┬────────────────────────┘  │
│                     │ SQLAlchemy ORM             │
│  ┌──────────────────▼────────────────────────┐  │
│  │           SQLite Database                  │  │
│  │  salary_management.db                     │  │
│  └───────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

## Key Design Decisions

### 1. SQLite over PostgreSQL
**Decision**: Use SQLite as specified in the assessment.
**Trade-off**: Not suitable for multi-instance deployment, but perfectly adequate for this use case. Migrations are trivial. For production scale, swap the `DATABASE_URL` to PostgreSQL — the SQLAlchemy abstraction means zero code changes needed.

### 2. Service Layer Pattern
**Decision**: Separate routers (HTTP concerns) from services (business logic).
**Rationale**: Makes unit testing trivial — services can be tested without HTTP context. Routers stay thin and readable.

### 3. Pydantic Validators for Business Rules
**Decision**: Validate salary > 0 and non-empty names at the schema layer.
**Rationale**: Fail fast before hitting the DB. Returns 422 with clear error messages automatically via FastAPI.

### 4. StaticPool for Test Isolation
**Decision**: Use SQLAlchemy `StaticPool` with in-memory SQLite for tests.
**Rationale**: All sessions share the same in-memory connection, so tables created in the fixture are visible to the request handler. Tests run in 0.8s (no disk I/O).

### 5. Seed Script — Core SQLAlchemy over ORM
**Decision**: Use `engine.execute(insert(Employee), batch)` instead of `db.add()`.
**Rationale**: ORM `add()` initializes Python objects for every row. Core bulk insert skips this — result: 10k rows in 0.24s vs ~5s with ORM.

### 6. UUID Primary Keys
**Decision**: String UUIDs instead of auto-increment integers.
**Rationale**: Safe for distributed environments, no info leakage about record count, works well with REST APIs.

## Insights Designed for HR Persona

Beyond the required metrics, the dashboard includes:

| Metric | Why it matters to an HR Manager |
|---|---|
| Total payroll | Budget planning and forecasting |
| Salary distribution bands | Identify compression and equity issues |
| Top 10 earners | Retention risk analysis |
| Department breakdown | Cross-department equity |
| Countries count | Global workforce visibility |

## AI Usage Notes

This solution was built with Antigravity (AI coding assistant). AI accelerated:
- Boilerplate generation (schema definitions, router structure)
- Test scaffolding (comprehensive test cases written before implementation)
- Debugging SQLite + StaticPool test isolation issue

Human decisions and verification:
- Architecture choices (service layer, StaticPool approach)
- TDD ordering (tests written genuinely before implementation)
- Business logic correctness (insight calculations, seed performance strategy)
- All code reviewed line-by-line before committing

## Performance Considerations

- **Seeding**: 10k rows in ~0.24s using Core bulk insert
- **Queries**: Country/department aggregations use GROUP BY on indexed columns
- **Pagination**: OFFSET/LIMIT on indexed `full_name` — consider keyset pagination for very large pages
- **Indices**: `full_name`, `email`, `job_title`, `department`, `country` all indexed for filter/search performance
