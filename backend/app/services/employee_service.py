from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, select, asc, desc

from app.models import Employee
from app.schemas import EmployeeCreate, EmployeeUpdate
import uuid
from datetime import datetime


def create_employee(db: Session, data: EmployeeCreate) -> Employee:
    employee = Employee(
        id=str(uuid.uuid4()),
        **data.model_dump(),
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee


def get_employee(db: Session, employee_id: str) -> Optional[Employee]:
    return db.get(Employee, employee_id)


def get_employees(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    search: Optional[str] = None,
    country: Optional[str] = None,
    department: Optional[str] = None,
    job_title: Optional[str] = None,
    sort_by: str = "full_name",
    sort_dir: str = "asc",
) -> tuple[int, list[Employee]]:
    stmt = select(Employee)

    if search:
        stmt = stmt.where(
            Employee.full_name.ilike(f"%{search}%") |
            Employee.email.ilike(f"%{search}%")
        )
    if country:
        stmt = stmt.where(Employee.country == country)
    if department:
        stmt = stmt.where(Employee.department == department)
    if job_title:
        stmt = stmt.where(Employee.job_title == job_title)

    total = db.scalar(select(func.count()).select_from(stmt.subquery()))

    sort_col = getattr(Employee, sort_by, Employee.full_name)
    if sort_dir == "desc":
        stmt = stmt.order_by(desc(sort_col))
    else:
        stmt = stmt.order_by(asc(sort_col))

    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    employees = db.scalars(stmt).all()

    return total, list(employees)


def update_employee(db: Session, employee_id: str, data: EmployeeUpdate) -> Optional[Employee]:
    employee = db.get(Employee, employee_id)
    if not employee:
        return None
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(employee, field, value)
    employee.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(employee)
    return employee


def delete_employee(db: Session, employee_id: str) -> bool:
    employee = db.get(Employee, employee_id)
    if not employee:
        return False
    db.delete(employee)
    db.commit()
    return True


def get_distinct_countries(db: Session) -> list[str]:
    rows = db.scalars(select(Employee.country).distinct().order_by(Employee.country)).all()
    return list(rows)


def get_distinct_departments(db: Session) -> list[str]:
    rows = db.scalars(select(Employee.department).distinct().order_by(Employee.department)).all()
    return list(rows)


def get_distinct_job_titles(db: Session) -> list[str]:
    rows = db.scalars(select(Employee.job_title).distinct().order_by(Employee.job_title)).all()
    return list(rows)
