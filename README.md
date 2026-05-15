# Salary Management Tool

A full-stack HR salary management application for 10,000 employees, built with **FastAPI** (Python) + **Next.js** using Test-Driven Development.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI, Python 3.11 |
| Database | SQLite (via SQLAlchemy 2.x) |
| Frontend | Next.js 14, React, TypeScript |
| UI | Custom CSS + Recharts |
| Testing | pytest, httpx |

## Project Structure

```
salary-management/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app + CORS
│   │   ├── database.py       # SQLAlchemy engine & session
│   │   ├── models.py         # Employee ORM model
│   │   ├── schemas.py        # Pydantic request/response schemas
│   │   ├── routers/          # API route handlers
│   │   └── services/         # Business logic layer
│   ├── tests/
│   │   ├── conftest.py       # Shared fixtures (in-memory SQLite)
│   │   ├── test_employees.py # Employee CRUD tests (TDD red→green)
│   │   └── test_insights.py  # Salary insight tests (TDD red→green)
│   └── seed/
│       ├── seed.py           # Bulk-insert 10k employees (<1s)
│       ├── first_names.txt
│       └── last_names.txt
└── frontend/
    └── src/
        ├── app/              # Next.js App Router pages
        └── components/       # Reusable UI components
```

## Setup & Running

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt

# Seed 10,000 employees
python -m seed.seed

# Start API server
uvicorn app.main:app --reload --port 8000
```

API docs available at: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App available at: http://localhost:3000

### Running Tests

```bash
cd backend
pytest tests/ -v
```

**54 tests, all green, run in ~0.8s.**

## API Endpoints

### Employees
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/employees` | List with pagination, search, filters |
| POST | `/api/employees` | Create employee |
| GET | `/api/employees/{id}` | Get single employee |
| PUT | `/api/employees/{id}` | Update employee |
| DELETE | `/api/employees/{id}` | Delete employee |
| GET | `/api/employees/filters` | Filter option values |

### Insights
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/insights/summary` | Org-wide stats |
| GET | `/api/insights/countries` | All country breakdowns |
| GET | `/api/insights/countries/{country}` | Min/max/avg by country |
| GET | `/api/insights/job-titles` | Avg salary by job title (+ country filter) |
| GET | `/api/insights/departments` | Department salary breakdown |
| GET | `/api/insights/salary-distribution` | Salary band histogram |
| GET | `/api/insights/top-earners` | Top N earners |

## TDD Approach

Tests were written **before** the implementation following the Red → Green → Refactor cycle:

1. **Red** — Write failing tests that define expected behavior
2. **Green** — Implement the minimal code to make tests pass
3. **Refactor** — Clean up while keeping tests green

Key TDD choices:
- Tests use **in-memory SQLite + StaticPool** — fast (~0.8s for 54 tests), no file I/O
- Each test class is isolated — tables created/dropped per test via `autouse` fixture
- Tests cover happy paths, edge cases, validation errors, and 404s

## Seed Script Performance

The seed script inserts 10,000 employees in **~0.24 seconds** using:
- SQLAlchemy Core `bulk_insert_mappings` (bypasses ORM overhead)
- Single transaction with batches of 500 records
- All records generated in-memory before any DB write

## Data Model

Each employee has: `full_name`, `email`, `job_title`, `department`, `country`, `salary`, `currency`, `employment_type`, `hire_date`, `created_at`, `updated_at`

Countries seeded: United States, India, United Kingdom, Canada, Germany, Australia, Brazil, France, Netherlands, Singapore

## Artifacts

See `artifacts/` for:
- Architecture diagram
- Design decisions and trade-offs
- AI usage notes
