from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator

from app.models import EmploymentType


class EmployeeBase(BaseModel):
    full_name: str
    email: str
    job_title: str
    department: str
    country: str
    salary: float
    currency: str = "USD"
    employment_type: EmploymentType = EmploymentType.FULL_TIME
    hire_date: date

    @field_validator("salary")
    @classmethod
    def salary_must_be_positive(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Salary must be a positive number")
        return v

    @field_validator("full_name")
    @classmethod
    def full_name_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Full name cannot be empty")
        return v.strip()


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    job_title: Optional[str] = None
    department: Optional[str] = None
    country: Optional[str] = None
    salary: Optional[float] = None
    currency: Optional[str] = None
    employment_type: Optional[EmploymentType] = None
    hire_date: Optional[date] = None

    @field_validator("salary")
    @classmethod
    def salary_must_be_positive(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v < 0:
            raise ValueError("Salary must be a positive number")
        return v


class EmployeeResponse(EmployeeBase):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PaginatedEmployees(BaseModel):
    total: int
    page: int
    page_size: int
    employees: list[EmployeeResponse]


# --- Insight schemas ---

class CountryInsight(BaseModel):
    country: str
    total_employees: int
    min_salary: float
    max_salary: float
    avg_salary: float
    median_salary: Optional[float] = None


class JobTitleInsight(BaseModel):
    job_title: str
    country: str
    total_employees: int
    avg_salary: float
    min_salary: float
    max_salary: float


class DepartmentInsight(BaseModel):
    department: str
    total_employees: int
    avg_salary: float
    min_salary: float
    max_salary: float


class SalaryBand(BaseModel):
    band: str
    count: int
    percentage: float


class OrgSummary(BaseModel):
    total_employees: int
    avg_salary: float
    min_salary: float
    max_salary: float
    total_payroll: float
    countries_count: int
    departments_count: int
    job_titles_count: int


class TopEarner(BaseModel):
    id: str
    full_name: str
    job_title: str
    department: str
    country: str
    salary: float
