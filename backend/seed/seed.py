"""
Seed script: Insert 10,000 employees into the database.

Performance approach:
  - Reads names from flat files once at startup
  - Generates all 10k records in memory
  - Uses SQLAlchemy Core bulk insert (single transaction) — avoids ORM overhead
  - Deduplicates emails deterministically using a counter suffix

Usage:
    cd backend
    python -m seed.seed
"""
import os
import sys
import random
import uuid
import time
from datetime import date, timedelta
from pathlib import Path

# Allow running from the backend/ directory
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import insert
from app.database import engine, SessionLocal
from app.models import Base, Employee, EmploymentType

# ── Configuration ───────────────────────────────────────────────────────────
TOTAL_EMPLOYEES = 10_000
BATCH_SIZE = 500
SEED_DIR = Path(__file__).parent

DEPARTMENTS = [
    "Engineering", "Product", "Design", "Marketing", "Sales",
    "HR", "Finance", "Legal", "Operations", "Customer Success",
]

JOB_TITLES = [
    "Software Engineer", "Senior Software Engineer", "Staff Engineer",
    "Engineering Manager", "Product Manager", "Senior Product Manager",
    "UX Designer", "UI Designer", "Product Designer",
    "Marketing Manager", "Content Strategist", "Growth Analyst",
    "Account Executive", "Sales Manager", "Business Development Rep",
    "HR Business Partner", "Recruiter", "HR Manager",
    "Financial Analyst", "Controller", "CFO",
    "Legal Counsel", "Compliance Officer",
    "Operations Analyst", "Operations Manager",
    "Customer Success Manager", "Support Specialist",
    "Data Analyst", "Data Scientist", "ML Engineer",
    "DevOps Engineer", "Security Engineer", "QA Engineer",
]

COUNTRIES = [
    "United States", "India", "United Kingdom", "Canada",
    "Germany", "Australia", "Brazil", "France",
    "Netherlands", "Singapore",
]

COUNTRY_SALARY_BASE = {
    "United States":   (60_000, 200_000),
    "India":           (15_000,  80_000),
    "United Kingdom":  (45_000, 160_000),
    "Canada":          (55_000, 160_000),
    "Germany":         (50_000, 150_000),
    "Australia":       (55_000, 160_000),
    "Brazil":          (15_000,  70_000),
    "France":          (45_000, 140_000),
    "Netherlands":     (50_000, 155_000),
    "Singapore":       (50_000, 170_000),
}

EMPLOYMENT_TYPES = ["full_time", "full_time", "full_time", "part_time", "contract"]
CURRENCIES = ["USD"]

START_DATE = date(2015, 1, 1)
END_DATE = date(2024, 12, 31)
DATE_RANGE_DAYS = (END_DATE - START_DATE).days


def load_names(filepath: Path) -> list[str]:
    with open(filepath, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def random_date() -> date:
    return START_DATE + timedelta(days=random.randint(0, DATE_RANGE_DAYS))


def generate_records(first_names: list[str], last_names: list[str]) -> list[dict]:
    records = []
    seen_emails: set[str] = set()

    for i in range(TOTAL_EMPLOYEES):
        first = random.choice(first_names)
        last = random.choice(last_names)
        full_name = f"{first} {last}"

        base_email = f"{first.lower()}.{last.lower()}@company.com"
        email = base_email
        suffix = 1
        while email in seen_emails:
            email = f"{first.lower()}.{last.lower()}{suffix}@company.com"
            suffix += 1
        seen_emails.add(email)

        country = random.choice(COUNTRIES)
        lo, hi = COUNTRY_SALARY_BASE[country]
        salary = round(random.uniform(lo, hi), 2)

        records.append({
            "id": str(uuid.uuid4()),
            "full_name": full_name,
            "email": email,
            "job_title": random.choice(JOB_TITLES),
            "department": random.choice(DEPARTMENTS),
            "country": country,
            "salary": salary,
            "currency": "USD",
            "employment_type": random.choice(EMPLOYMENT_TYPES),
            "hire_date": random_date(),
        })

    return records


def seed():
    print("[*] Starting seed...")
    t0 = time.perf_counter()

    first_names = load_names(SEED_DIR / "first_names.txt")
    last_names = load_names(SEED_DIR / "last_names.txt")
    print(f"   Loaded {len(first_names)} first names, {len(last_names)} last names")

    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    # Clear existing data
    with engine.begin() as conn:
        conn.execute(Employee.__table__.delete())
    print("   Cleared existing employees")

    records = generate_records(first_names, last_names)
    print(f"   Generated {len(records):,} records in memory")

    # Bulk insert in batches
    with engine.begin() as conn:
        for start in range(0, len(records), BATCH_SIZE):
            batch = records[start: start + BATCH_SIZE]
            conn.execute(insert(Employee), batch)

    elapsed = time.perf_counter() - t0
    print(f"[OK] Seeded {len(records):,} employees in {elapsed:.2f}s")


if __name__ == "__main__":
    seed()
