"""
Role Skill Framework - Workforce Intelligence Router (Module 13)
API endpoints for company-level analytics, skill coverage heatmaps, and mobility pipeline.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app.models import Company, Employee, RoleSkillMapping, User
from app.schemas import (
    CompanyIntelligenceSummary,
    SkillCoverageHeatmapItem,
    MobilityPipelineRoleSummary,
)
from app.services.workforce_intelligence import (
    get_company_intelligence_summary,
    get_skill_coverage_heatmap,
    get_mobility_pipeline_overview,
)

router = APIRouter(prefix="/api/v1/intelligence", tags=["Workforce Intelligence"])


def _resolve_company_id(requested_company_id: Optional[str], current_user: User, db: Optional[Session] = None) -> str:
    if current_user.role not in ("super_admin", "platform_admin", "org_admin", "hr_admin", "dept_head", "executive", "analyst"):
        raise HTTPException(403, "HR or administrator permission required for company analytics")
    if current_user.role in ("super_admin", "platform_admin"):
        result = requested_company_id or current_user.company_id
        if not result and db:
            result = db.scalar(select(Company.id).limit(1))
        if not result:
            result = "C001"
        return result
    if not current_user.company_id or (requested_company_id and requested_company_id != current_user.company_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access workforce intelligence data for another company",
        )
    return current_user.company_id


def _department_scope(db: Session, user: User, department_id: str | None = None) -> str | None:
    if user.role != "dept_head":
        return department_id
    head = db.get(Employee, user.employee_id) if user.employee_id else None
    if not head or head.company_id != user.company_id:
        raise HTTPException(403, "An assigned department is required")
    if department_id and department_id != head.department_id:
        raise HTTPException(403, "Workforce intelligence is limited to the assigned department")
    return head.department_id


@router.get("/mapping-inventory")
def get_mapping_inventory(
    industry: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Count reference mappings independently of employee analytics."""
    companies = select(Company.id, Company.name, Company.industry)
    if current_user.role not in ("super_admin", "platform_admin"):
        companies = companies.where(Company.id == _resolve_company_id(None, current_user))
    scoped_companies = companies.subquery()
    department_id = _department_scope(db, current_user)
    mapping_scope = RoleSkillMapping.company_id == scoped_companies.c.id
    if department_id:
        mapping_scope = and_(mapping_scope, RoleSkillMapping.department_id == department_id)
    rows = db.execute(
        select(
            scoped_companies.c.id,
            scoped_companies.c.name,
            scoped_companies.c.industry,
            RoleSkillMapping.lifecycle_status,
            RoleSkillMapping.skill_trend,
            func.count(RoleSkillMapping.pixel_id),
        )
        .outerjoin(RoleSkillMapping, mapping_scope)
        .group_by(
            scoped_companies.c.id, scoped_companies.c.name, scoped_companies.c.industry,
            RoleSkillMapping.lifecycle_status, RoleSkillMapping.skill_trend,
        )
        .order_by(scoped_companies.c.name, scoped_companies.c.id)
    ).all()
    totals = {"active": 0, "archived": 0, "Current": 0, "Emerging": 0, "Declining": 0}
    breakdown: dict[str, dict] = {}
    for company_id, name, company_industry, lifecycle, trend, count in rows:
        if industry and company_industry != industry:
            continue
        company = breakdown.setdefault(company_id, {
            "company_id": company_id, "name": name, "active": 0, "archived": 0,
        })
        if lifecycle == "Active":
            company["active"] += count
            totals["active"] += count
            if trend in ("Current", "Emerging", "Declining"):
                totals[trend] += count
        elif lifecycle == "Archived":
            company["archived"] += count
            totals["archived"] += count
    return {
        "industries": sorted({row.industry for row in rows}),
        "totals": {**totals, "all": totals["active"] + totals["archived"]},
        "companies": list(breakdown.values()),
    }


@router.get("/summary", response_model=CompanyIntelligenceSummary)
def get_summary(
    company_id: Optional[str] = Query(None, description="Company ID (super-admin only or matching tenant)"),
    department_id: Optional[str] = Query(None, description="Filter by department"),
    job_family: Optional[str] = Query(None, description="Filter by job family"),
    min_group_size: int = Query(5, description="Privacy suppression threshold (Section 27)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_company = _resolve_company_id(company_id, current_user, db)
    department_id = _department_scope(db, current_user, department_id)
    min_group_size=max(5,min_group_size)
    summary = get_company_intelligence_summary(
        db=db,
        company_id=target_company,
        department_id=department_id,
        job_family=job_family,
        min_group_size=min_group_size,
        user_role="dashboard",
    )
    if 0 < summary.total_employees < min_group_size:
        return summary.model_copy(update={
            "metrics_suppressed": True,
            "total_employees": 0,
            "employees_assessed": 0,
            "assessment_coverage_pct": 0.0,
            "potential_mobility_count": 0,
            "roles_without_pipeline_count": 0,
            "gap_distribution": {},
            "critical_shortages": [],
        })
    return summary


@router.get("/heatmap", response_model=List[SkillCoverageHeatmapItem])
def get_heatmap(
    company_id: Optional[str] = Query(None, description="Company ID"),
    department_id: Optional[str] = Query(None, description="Filter by department"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_company = _resolve_company_id(company_id, current_user)
    department_id = _department_scope(db, current_user, department_id)
    return get_skill_coverage_heatmap(
        db=db,
        company_id=target_company,
        department_id=department_id,
    )


@router.get("/pipeline", response_model=List[MobilityPipelineRoleSummary])
def get_pipeline(
    company_id: Optional[str] = Query(None, description="Company ID"),
    department_id: Optional[str] = Query(None, description="Filter by department"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_company = _resolve_company_id(company_id, current_user)
    department_id = _department_scope(db, current_user, department_id)
    return get_mobility_pipeline_overview(
        db=db,
        company_id=target_company,
        department_id=department_id,
        candidate_department_id=department_id if current_user.role == "dept_head" else None,
        min_group_size=5,
    )

