from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, select, desc

from app.models import Employee
from app.schemas import (
    CountryInsight,
    JobTitleInsight,
    DepartmentInsight,
    SalaryBand,
    OrgSummary,
    TopEarner,
)


def get_country_insight(db: Session, country: str) -> Optional[CountryInsight]:
    row = db.execute(
        select(
            func.count(Employee.id).label("total"),
            func.min(Employee.salary).label("min_salary"),
            func.max(Employee.salary).label("max_salary"),
            func.avg(Employee.salary).label("avg_salary"),
        ).where(Employee.country == country)
    ).one()

    if row.total == 0:
        return None

    return CountryInsight(
        country=country,
        total_employees=row.total,
        min_salary=row.min_salary,
        max_salary=row.max_salary,
        avg_salary=round(row.avg_salary, 2),
    )


def get_all_country_insights(db: Session) -> list[CountryInsight]:
    rows = db.execute(
        select(
            Employee.country,
            func.count(Employee.id).label("total"),
            func.min(Employee.salary).label("min_salary"),
            func.max(Employee.salary).label("max_salary"),
            func.avg(Employee.salary).label("avg_salary"),
        ).group_by(Employee.country).order_by(Employee.country)
    ).all()

    return [
        CountryInsight(
            country=r.country,
            total_employees=r.total,
            min_salary=r.min_salary,
            max_salary=r.max_salary,
            avg_salary=round(r.avg_salary, 2),
        )
        for r in rows
    ]


def get_job_title_insights(db: Session, country: Optional[str] = None) -> list[JobTitleInsight]:
    stmt = select(
        Employee.job_title,
        Employee.country,
        func.count(Employee.id).label("total"),
        func.avg(Employee.salary).label("avg_salary"),
        func.min(Employee.salary).label("min_salary"),
        func.max(Employee.salary).label("max_salary"),
    ).group_by(Employee.job_title, Employee.country)

    if country:
        stmt = stmt.where(Employee.country == country)

    stmt = stmt.order_by(Employee.country, Employee.job_title)
    rows = db.execute(stmt).all()

    return [
        JobTitleInsight(
            job_title=r.job_title,
            country=r.country,
            total_employees=r.total,
            avg_salary=round(r.avg_salary, 2),
            min_salary=r.min_salary,
            max_salary=r.max_salary,
        )
        for r in rows
    ]


def get_department_insights(db: Session) -> list[DepartmentInsight]:
    rows = db.execute(
        select(
            Employee.department,
            func.count(Employee.id).label("total"),
            func.avg(Employee.salary).label("avg_salary"),
            func.min(Employee.salary).label("min_salary"),
            func.max(Employee.salary).label("max_salary"),
        ).group_by(Employee.department).order_by(Employee.department)
    ).all()

    return [
        DepartmentInsight(
            department=r.department,
            total_employees=r.total,
            avg_salary=round(r.avg_salary, 2),
            min_salary=r.min_salary,
            max_salary=r.max_salary,
        )
        for r in rows
    ]


def get_salary_distribution(db: Session) -> list[SalaryBand]:
    total = db.scalar(select(func.count(Employee.id)))
    if not total:
        return []

    bands = [
        ("< $30K", 0, 30_000),
        ("$30K–$60K", 30_000, 60_000),
        ("$60K–$100K", 60_000, 100_000),
        ("$100K–$150K", 100_000, 150_000),
        ("$150K+", 150_000, float("inf")),
    ]

    result = []
    for label, lo, hi in bands:
        if hi == float("inf"):
            count = db.scalar(select(func.count(Employee.id)).where(Employee.salary >= lo))
        else:
            count = db.scalar(
                select(func.count(Employee.id)).where(
                    Employee.salary >= lo, Employee.salary < hi
                )
            )
        result.append(
            SalaryBand(
                band=label,
                count=count,
                percentage=round(count / total * 100, 2),
            )
        )
    return result


def get_org_summary(db: Session) -> OrgSummary:
    row = db.execute(
        select(
            func.count(Employee.id).label("total"),
            func.avg(Employee.salary).label("avg_salary"),
            func.min(Employee.salary).label("min_salary"),
            func.max(Employee.salary).label("max_salary"),
            func.sum(Employee.salary).label("total_payroll"),
        )
    ).one()

    countries_count = db.scalar(select(func.count(func.distinct(Employee.country))))
    departments_count = db.scalar(select(func.count(func.distinct(Employee.department))))
    job_titles_count = db.scalar(select(func.count(func.distinct(Employee.job_title))))

    return OrgSummary(
        total_employees=row.total or 0,
        avg_salary=round(row.avg_salary or 0, 2),
        min_salary=row.min_salary or 0,
        max_salary=row.max_salary or 0,
        total_payroll=round(row.total_payroll or 0, 2),
        countries_count=countries_count or 0,
        departments_count=departments_count or 0,
        job_titles_count=job_titles_count or 0,
    )


def get_top_earners(db: Session, limit: int = 10) -> list[TopEarner]:
    rows = db.scalars(
        select(Employee).order_by(desc(Employee.salary)).limit(limit)
    ).all()

    return [
        TopEarner(
            id=e.id,
            full_name=e.full_name,
            job_title=e.job_title,
            department=e.department,
            country=e.country,
            salary=e.salary,
        )
        for e in rows
    ]
