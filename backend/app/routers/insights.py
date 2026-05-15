from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    CountryInsight,
    JobTitleInsight,
    DepartmentInsight,
    SalaryBand,
    OrgSummary,
    TopEarner,
)
from app.services import insight_service

router = APIRouter(prefix="/api/insights", tags=["insights"])


@router.get("/summary", response_model=OrgSummary)
def org_summary(db: Session = Depends(get_db)):
    return insight_service.get_org_summary(db)


@router.get("/countries", response_model=list[CountryInsight])
def all_country_insights(db: Session = Depends(get_db)):
    return insight_service.get_all_country_insights(db)


@router.get("/countries/{country}", response_model=CountryInsight)
def country_insight(country: str, db: Session = Depends(get_db)):
    result = insight_service.get_country_insight(db, country)
    if not result:
        raise HTTPException(status_code=404, detail=f"No employees found for country: {country}")
    return result


@router.get("/job-titles", response_model=list[JobTitleInsight])
def job_title_insights(
    country: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    return insight_service.get_job_title_insights(db, country=country)


@router.get("/departments", response_model=list[DepartmentInsight])
def department_insights(db: Session = Depends(get_db)):
    return insight_service.get_department_insights(db)


@router.get("/salary-distribution", response_model=list[SalaryBand])
def salary_distribution(db: Session = Depends(get_db)):
    return insight_service.get_salary_distribution(db)


@router.get("/top-earners", response_model=list[TopEarner])
def top_earners(limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    return insight_service.get_top_earners(db, limit=limit)
