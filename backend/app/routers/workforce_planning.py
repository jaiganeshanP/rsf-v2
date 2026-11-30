"""
Role Skill Framework - Workforce Planning Router (Module 17, Sections 21.1 - 21.9, Section 33.2)
API endpoints for workforce plan creation, calculation, scenario adjustments, approval, and lifecycle.
"""

import csv
import io
import uuid
from datetime import date, datetime, timedelta
from typing import Any, List, Literal, Optional
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app.models import DataChangeHistory, UserNotification, User, WorkforcePlan, WorkforcePlanRole, RoleSkillMapping, Employee, EmployeeResignation, JobRole, Department
from app.schemas import (
    WorkforcePlanCreate,
    WorkforcePlanDetail,
    WorkforcePlanRoleUpdate,
    WorkforcePlanSkillUpdate,
    WorkforcePlanSummary,
    WorkforceScenarioComparisonOut,
    WorkforcePlanRoleDeltaItem,
    WorkforcePlanSkillDeltaItem,
    EmployeeResignationCreate,
    EmployeeResignationOut,
    SuccessionEvaluationRequest,
    SuccessionEvaluationOut,
)
from app.services.workforce_planning_engine import (
    create_workforce_plan,
    calculate_workforce_plan,
    get_workforce_plan_detail,
    update_plan_roles,
    update_plan_skills,
    approve_workforce_plan,
    duplicate_workforce_plan,
    list_company_plans,
)
from app.services.succession_decision_engine import evaluate_role_succession
from app.services.career_mobility_engine import (
    calculate_employee_readiness, create_career_move_proposal, create_learning_plan_from_readiness_gaps,
)
from app.services.learning_engine import generate_daily_tasks
from app.services.workforce_allocation_engine import (
    IntelligentAllocationRequest,
    IntelligentAllocationResult,
    compute_intelligent_allocation,
)

router = APIRouter(prefix="/api/v1/planning", tags=["Workforce Planning"])


def _resolve_company_id(requested_company_id: Optional[str], current_user: User) -> str:
    if current_user.role not in ("super_admin", "platform_admin", "org_admin", "hr_admin", "manager", "executive", "analyst"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="HR or administrator permission required for workforce planning",
        )
    if current_user.role in ("super_admin", "platform_admin"):
        company_id = requested_company_id or current_user.company_id or "C001"
        return company_id
    if not current_user.company_id or (requested_company_id and requested_company_id != current_user.company_id):
        raise HTTPException(status_code=403, detail="Cannot access workforce planning for this company")
    return current_user.company_id


def _check_plan_access(db: Session, plan_id: str, user: User, *, lock: bool = False) -> None:
    query = select(WorkforcePlan).where(WorkforcePlan.id == plan_id)
    if lock:
        query = query.with_for_update()
    plan = db.scalar(query)
    if plan is None:
        raise HTTPException(status_code=404, detail="Workforce plan not found")
    _resolve_company_id(plan.company_id, user)


@router.get("/plans", response_model=List[WorkforcePlanSummary])
def get_plans(
    company_id: Optional[str] = Query(None, description="Company ID (scoped or super-admin)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the plans already saved for the target company."""
    return list_company_plans(db, _resolve_company_id(company_id, current_user))


@router.get("/scenarios", response_model=List[WorkforcePlanSummary])
def get_scenarios(
    company_id: Optional[str] = Query(None, description="Company ID (scoped or super-admin)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the workforce scenarios/plans already saved for the target company."""
    return get_plans(company_id=company_id, db=db, current_user=current_user)


@router.post("/plans", response_model=WorkforcePlanDetail, status_code=status.HTTP_201_CREATED)
def create_plan(
    payload: WorkforcePlanCreate,
    company_id: Optional[str] = Query(None, description="Company ID (scoped or super-admin)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new workforce plan and pre-populate roles and skills."""
    target_company = _resolve_company_id(company_id, current_user)
    try:
        owner_id = current_user.employee_id if current_user.company_id == target_company else None
        calculated = create_workforce_plan(db, target_company, payload, owner_id=owner_id)
        db.commit()
        return calculated
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/plans/{plan_id}/calculate", response_model=WorkforcePlanDetail)
def recalculate_plan(
    plan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Trigger recalculation of supply, demand, net positions, and skill deficits."""
    _check_plan_access(db, plan_id, current_user, lock=True)
    try:
        calculated = calculate_workforce_plan(db, plan_id)
        db.commit()
        return calculated
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=404, detail=str(e))


class PlanRoleUpdatesPayload(BaseModel):
    roles: List[WorkforcePlanRoleUpdate]


@router.put("/plans/{plan_id}/roles", response_model=WorkforcePlanDetail)
def update_roles(
    plan_id: str,
    payload: PlanRoleUpdatesPayload,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update role-level planning parameters (e.g. planned headcount, attrition rate)."""
    _check_plan_access(db, plan_id, current_user, lock=True)
    try:
        plan = update_plan_roles(db, plan_id, payload.roles)
        db.commit()
        return plan
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


class PlanSkillUpdatesPayload(BaseModel):
    skills: List[WorkforcePlanSkillUpdate]


@router.put("/plans/{plan_id}/skills", response_model=WorkforcePlanDetail)
def update_skills(
    plan_id: str,
    payload: PlanSkillUpdatesPayload,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update skill-level planned growth adjustments."""
    _check_plan_access(db, plan_id, current_user, lock=True)
    try:
        plan = update_plan_skills(db, plan_id, payload.skills)
        db.commit()
        return plan
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/plans/{plan_id}/approve", response_model=WorkforcePlanDetail)
def approve_plan(
    plan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Approve a workforce plan, locking its parameters and setting snapshot timestamp."""
    if current_user.role not in ("super_admin", "platform_admin", "org_admin", "hr_admin"):
        raise HTTPException(status_code=403, detail="HR or administrator permission required to approve plan")
    _check_plan_access(db, plan_id, current_user, lock=True)
    try:
        approved = approve_workforce_plan(db, plan_id, user_id=current_user.id)
        db.commit()
        return approved
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


class DuplicatePlanPayload(BaseModel):
    new_name: Optional[str] = Field(None, min_length=1, max_length=160)


class PlanExecutionRequest(BaseModel):
    employee_id: str
    action: Literal["reskill", "redeploy"]


@router.post("/plans/{plan_id}/roles/{role_id}/actions")
def execute_workforce_plan_action(
    plan_id: str,
    role_id: str,
    payload: PlanExecutionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, str]:
    """Start an authorized development plan or governed move from an approved workforce scenario."""
    if current_user.role not in ("super_admin", "platform_admin", "org_admin", "hr_admin"):
        raise HTTPException(403, "HR or administrator permission required to execute plan actions")
    _check_plan_access(db, plan_id, current_user, lock=True)
    plan = db.get(WorkforcePlan, plan_id)
    if plan.status != "Approved":
        raise HTTPException(409, "Approve the plan before starting workforce actions")
    line = db.scalar(select(WorkforcePlanRole).where(
        WorkforcePlanRole.plan_id == plan_id, WorkforcePlanRole.role_id == role_id,
    ))
    employee = db.scalar(select(Employee).where(
        Employee.id == payload.employee_id, Employee.company_id == plan.company_id,
    ).with_for_update())
    role = db.get(JobRole, role_id)
    if not line or not employee or not role or role.company_id != plan.company_id:
        raise HTTPException(404, "Employee or role not found in the approved plan organisation")

    event_type = f"workforce_{payload.action}"
    evidence = DataChangeHistory.after_json
    prior = db.scalar(select(DataChangeHistory).where(
        DataChangeHistory.entity_table == "workforce_plans", DataChangeHistory.entity_id == plan_id,
        DataChangeHistory.change_type == event_type,
        evidence["employee_id"].as_string() == employee.id,
        evidence["role_id"].as_string() == role.id,
    ).order_by(DataChangeHistory.id.desc()))
    if prior is not None and prior.after_json:
        return {"action": payload.action, "record_id": prior.after_json["record_id"]}

    readiness = calculate_employee_readiness(db, employee.id, role.id)
    if not readiness.target_skills_count:
        raise HTTPException(409, "Publish role competencies before starting a workforce action")
    if payload.action == "reskill":
        if all(skill.is_met for skill in readiness.skills):
            raise HTTPException(409, "No competency gaps remain for this role")
        development = create_learning_plan_from_readiness_gaps(
            db, employee.id, role.id, current_user.id, "SECONDARY", readiness=readiness,
            commit=False, plan_type="workforce_reskilling",
        )
        generate_daily_tasks(db, development.id, days_ahead=7)
        record_id = development.plan_uid
        title = "Workforce reskilling plan assigned"
        route = "/me/learning"
    else:
        if line.net_positions_to_fill <= 0 or employee.role_id == role.id:
            raise HTTPException(409, "Redeployment requires an open position and a different current role")
        decision = create_career_move_proposal(
            db, employee, role, current_user.id, notes=f"Redeployment from approved workforce plan {plan.name}",
            readiness=readiness, reuse_active=True,
        )
        record_id = decision.id
        title = "Workforce redeployment proposed"
        route = "/me/career"
    db.add(DataChangeHistory(
        entity_table="workforce_plans", entity_id=plan_id, change_type=event_type,
        actor_user_id=current_user.id, after_json={
            "company_id": plan.company_id, "employee_id": employee.id,
            "role_id": role.id, "record_id": record_id, "plan_version": plan.version,
        },
    ))
    for user_id in db.scalars(select(User.id).where(
        User.employee_id == employee.id, User.company_id == plan.company_id, User.is_active.is_(True),
    )):
        db.add(UserNotification(
            user_id=user_id, tenant_id=plan.company_id, category="WORKFORCE_PLAN",
            title=title, message=f"{title} for {role.job_title}.", action_url=route,
        ))
    db.commit()
    return {"action": payload.action, "record_id": record_id}


@router.post("/plans/{plan_id}/duplicate", response_model=WorkforcePlanDetail)
def duplicate_plan(
    plan_id: str,
    payload: DuplicatePlanPayload = DuplicatePlanPayload(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Duplicate an existing plan into a new Draft plan for scenario modeling."""
    _check_plan_access(db, plan_id, current_user, lock=True)
    try:
        duplicated = duplicate_workforce_plan(db, plan_id, new_name=payload.new_name)
        db.commit()
        return duplicated
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/plans/compare", response_model=WorkforceScenarioComparisonOut)
def compare_plans(
    plan_id_1: str = Query(..., description="First plan ID for baseline scenario"),
    plan_id_2: str = Query(..., description="Second plan ID for comparison scenario"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Compare two versioned workforce scenarios side-by-side (M17, Section 21.8)."""
    _check_plan_access(db, plan_id_1, current_user)
    _check_plan_access(db, plan_id_2, current_user)

    plan1 = get_workforce_plan_detail(db, plan_id_1)
    plan2 = get_workforce_plan_detail(db, plan_id_2)

    # Role deltas
    p1_roles = {r.role_id: r for r in plan1.roles}
    p2_roles = {r.role_id: r for r in plan2.roles}
    all_role_ids = sorted(set(p1_roles.keys()) | set(p2_roles.keys()))

    role_deltas = []
    for rid in all_role_ids:
        r1 = p1_roles.get(rid)
        r2 = p2_roles.get(rid)
        title = (r1.job_title if r1 else None) or (r2.job_title if r2 else rid)
        p1_plan = r1.planned_headcount if r1 else 0
        p2_plan = r2.planned_headcount if r2 else 0
        p1_exits = r1.expected_exits if r1 else 0
        p2_exits = r2.expected_exits if r2 else 0
        p1_hires = r1.external_hires_needed if r1 else 0
        p2_hires = r2.external_hires_needed if r2 else 0

        role_deltas.append(WorkforcePlanRoleDeltaItem(
            role_id=rid,
            job_title=title,
            plan_1_planned=p1_plan,
            plan_2_planned=p2_plan,
            planned_delta=p2_plan - p1_plan,
            plan_1_exits=p1_exits,
            plan_2_exits=p2_exits,
            plan_1_hires=p1_hires,
            plan_2_hires=p2_hires,
            hires_delta=p2_hires - p1_hires,
        ))

    # Skill deltas
    p1_skills = {s.skill_id: s for s in plan1.skills}
    p2_skills = {s.skill_id: s for s in plan2.skills}
    all_skill_ids = sorted(set(p1_skills.keys()) | set(p2_skills.keys()))

    skill_deltas = []
    for sid in all_skill_ids:
        s1 = p1_skills.get(sid)
        s2 = p2_skills.get(sid)
        name = (s1.skill_name if s1 else None) or (s2.skill_name if s2 else sid)
        p1_dem = s1.adjusted_planned_demand if s1 else 0
        p2_dem = s2.adjusted_planned_demand if s2 else 0
        p1_sup = s1.supply if s1 else 0
        p2_sup = s2.supply if s2 else 0
        p1_short = s1.shortfall if s1 else 0
        p2_short = s2.shortfall if s2 else 0
        p1_risk = s1.risk_rating if s1 else "None"
        p2_risk = s2.risk_rating if s2 else "None"

        skill_deltas.append(WorkforcePlanSkillDeltaItem(
            skill_id=sid,
            skill_name=name,
            plan_1_demand=p1_dem,
            plan_2_demand=p2_dem,
            demand_delta=p2_dem - p1_dem,
            plan_1_supply=p1_sup,
            plan_2_supply=p2_sup,
            plan_1_shortfall=p1_short,
            plan_2_shortfall=p2_short,
            shortfall_delta=p2_short - p1_short,
            plan_1_risk=p1_risk,
            plan_2_risk=p2_risk,
        ))

    p1_sum = WorkforcePlanSummary(
        id=plan1.id, company_id=plan1.company_id, name=plan1.name,
        planning_horizon_months=plan1.planning_horizon_months,
        status=plan1.status, version=plan1.version,
        created_at=plan1.created_at, updated_at=plan1.updated_at,
        total_roles=len(plan1.roles), total_skills=len(plan1.skills),
        total_current_headcount=plan1.total_current_headcount,
        total_planned_headcount=plan1.total_planned_headcount,
        total_external_hires=plan1.total_external_hires,
    )
    p2_sum = WorkforcePlanSummary(
        id=plan2.id, company_id=plan2.company_id, name=plan2.name,
        planning_horizon_months=plan2.planning_horizon_months,
        status=plan2.status, version=plan2.version,
        created_at=plan2.created_at, updated_at=plan2.updated_at,
        total_roles=len(plan2.roles), total_skills=len(plan2.skills),
        total_current_headcount=plan2.total_current_headcount,
        total_planned_headcount=plan2.total_planned_headcount,
        total_external_hires=plan2.total_external_hires,
    )

    return WorkforceScenarioComparisonOut(
        plan_1=p1_sum,
        plan_2=p2_sum,
        current_headcount=plan1.total_current_headcount,
        headcount_delta=plan2.total_planned_headcount - plan1.total_planned_headcount,
        external_hires_delta=plan2.total_external_hires - plan1.total_external_hires,
        role_deltas=role_deltas,
        skill_deltas=skill_deltas,
    )


@router.get("/plans/{plan_id}", response_model=WorkforcePlanDetail)
def get_plan(
    plan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get full details of a workforce plan including role demand and skill shortfall."""
    _check_plan_access(db, plan_id, current_user)
    try:
        return get_workforce_plan_detail(db, plan_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/plans/{plan_id}/export/csv")
def export_plan_csv(
    plan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export workforce planning scenario details in CSV format."""
    _check_plan_access(db, plan_id, current_user)
    plan = get_workforce_plan_detail(db, plan_id)

    output = io.StringIO()
    writer = csv.writer(output)

    # Header section
    writer.writerow(["Workforce Plan Export", plan.name])
    writer.writerow(["Plan ID", plan.id, "Status", plan.status, "Version", plan.version])
    writer.writerow(["Planning Horizon (Months)", plan.planning_horizon_months])
    writer.writerow(["Current Headcount", plan.total_current_headcount, "Planned Headcount", plan.total_planned_headcount, "External Hires", plan.total_external_hires])
    writer.writerow([])

    # Roles section
    writer.writerow(["ROLE DEMAND FORECAST"])
    writer.writerow(["Role ID", "Job Title", "Current Headcount", "Planned Headcount", "Attrition Rate (%)", "Expected Exits", "External Hires Needed"])
    for r in plan.roles:
        writer.writerow([r.role_id, r.job_title, r.current_headcount, r.planned_headcount, round(r.annual_attrition_rate * 100, 2), r.expected_exits, r.external_hires_needed])
    writer.writerow([])

    # Skills section
    writer.writerow(["SKILL OUTLOOK & DEFICITS"])
    writer.writerow(["Skill ID", "Skill Name", "Growth Adjustment (%)", "Planned Demand", "Supply", "Shortfall", "Risk Rating", "Confidence"])
    for s in plan.skills:
        writer.writerow([s.skill_id, s.skill_name, round(s.growth_adjustment * 100, 2), s.adjusted_planned_demand, s.supply, s.shortfall, s.risk_rating, s.confidence])

    csv_data = output.getvalue()
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="workforce_plan_{plan.id}.csv"'},
    )


def _plan_skill_trends(db: Session, plan: WorkforcePlanDetail) -> dict[str, str]:
    mappings = db.execute(select(RoleSkillMapping.skill_id, RoleSkillMapping.skill_trend).where(
        RoleSkillMapping.company_id == plan.company_id,
        RoleSkillMapping.role_id.in_([role.role_id for role in plan.roles]),
        RoleSkillMapping.lifecycle_status == "Active",
        RoleSkillMapping.approval_status == "Published",
    ).order_by(RoleSkillMapping.pixel_id))
    trends: dict[str, str] = {}
    for skill_id, trend in mappings:
        trends.setdefault(skill_id, trend)
    return trends


@router.post("/plans/{plan_id}/suggest")
def suggest_plan_growth_adjustments(
    plan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Suggest deterministic growth adjustments using the plan's published requirements."""
    _check_plan_access(db, plan_id, current_user)
    plan = get_workforce_plan_detail(db, plan_id)

    trends = _plan_skill_trends(db, plan)
    adjustments = []
    for s in plan.skills:
        trend = trends.get(s.skill_id, "Unknown")

        if trend == "Emerging":
            suggested = 0.20
            exp = f"{s.skill_name} is an Emerging skill showing strong market hiring demand. Recommend +20% demand growth."
        elif trend == "Declining":
            suggested = -0.15
            exp = f"{s.skill_name} is classified as Declining. Recommend -15% demand reduction."
        elif trend == "Current":
            suggested = 0.05
            exp = f"{s.skill_name} is an actively utilized core skill. Recommend steady baseline +5% growth."
        else:
            suggested = s.growth_adjustment
            exp = f"No applicable published trend was found for {s.skill_name}. Keep the current adjustment."

        adjustments.append({
            "skill_id": s.skill_id,
            "skill_name": s.skill_name,
            "current_growth_adjustment": s.growth_adjustment,
            "suggested_growth_adjustment": suggested,
            "trend": trend,
            "confidence": None,
            "explanation": exp,
        })

    return {
        "plan_id": plan_id,
        "planning_horizon_months": plan.planning_horizon_months,
        "suggested_adjustments": adjustments,
        "ai_narrative": f"Reviewed {len(adjustments)} plan skills using published role trends for the {plan.planning_horizon_months}-month scenario.",
        "model_version": "workforce-growth-rules-v1",
    }


@router.post("/plans/{plan_id}/apply-trends")
def apply_trends_to_plan(
    plan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Apply market trend growth factors to plan skills and recalculate supply/demand (RE-17)."""
    _check_plan_access(db, plan_id, current_user, lock=True)
    plan = get_workforce_plan_detail(db, plan_id)

    adjustments = {"Emerging": 0.20, "Declining": -0.15}
    trends = _plan_skill_trends(db, plan)
    updates = []
    for skill in plan.skills:
        trend = trends.get(skill.skill_id)
        if trend in adjustments:
            updates.append(WorkforcePlanSkillUpdate(
                skill_id=skill.skill_id,
                growth_adjustment=adjustments[trend],
                growth_adjustment_source="Published framework trend",
            ))
    try:
        update_plan_skills(db, plan_id, updates)
        db.commit()
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "status": "success",
        "plan_id": plan_id,
        "updated_skills_count": len(updates),
        "message": f"Applied trend adjustments to {len(updates)} skills and recalculated workforce plan deficits.",
    }


@router.get("/company-employees")
def list_company_employees(
    company_id: Optional[str] = Query(None, description="Company ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List employees in the organization for resignation recording and succession simulation."""
    target_company = _resolve_company_id(company_id, current_user)
    if current_user.role in ("executive", "analyst"):
        raise HTTPException(403, "Individual employee records require workforce administration or management access")
    query = (
        select(Employee, JobRole, Department)
        .outerjoin(JobRole, JobRole.id == Employee.role_id)
        .outerjoin(Department, Department.id == Employee.department_id)
        .where(Employee.company_id == target_company)
        .order_by(Employee.full_name)
    )
    if current_user.role == "manager":
        if not current_user.employee_id:
            raise HTTPException(403, "An assigned employee profile is required")
        query = query.where(Employee.manager_id == current_user.employee_id)
    employees = db.execute(query).all()
    return [
        {
            "id": emp.id,
            "full_name": emp.full_name,
            "email": emp.email,
            "role_id": emp.role_id,
            "role_title": role.job_title if role else emp.role_id,
            "department_id": emp.department_id,
            "department_name": dept.name if dept else emp.department_id,
            "availability_status": emp.availability_status,
        }
        for emp, role, dept in employees
    ]


# ---------------------------------------------------------------------------
# Employee Resignations & Confirmed Exits
# ---------------------------------------------------------------------------

@router.post("/resignations", response_model=EmployeeResignationOut, status_code=status.HTTP_201_CREATED)
def record_employee_resignation(
    payload: EmployeeResignationCreate,
    company_id: Optional[str] = Query(None, description="Company ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record a confirmed employee resignation with last working date and replacement deadline."""
    target_company = _resolve_company_id(company_id, current_user)
    if current_user.role not in ("super_admin", "platform_admin", "org_admin", "hr_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="HR or administrator permission required to record resignations",
        )

    employee = db.execute(
        select(Employee).where(Employee.id == payload.employee_id, Employee.company_id == target_company)
    ).scalar_one_or_none()
    if not employee:
        raise HTTPException(status_code=404, detail=f"Employee '{payload.employee_id}' not found in company '{target_company}'.")

    # Check for active resignation already submitted
    existing_res = db.execute(
        select(EmployeeResignation).where(
            EmployeeResignation.employee_id == employee.id,
            EmployeeResignation.company_id == target_company,
            EmployeeResignation.status.in_(["Confirmed", "Notice_Period"]),
        )
    ).scalar_one_or_none()
    if existing_res:
        raise HTTPException(
            status_code=409,
            detail=f"An active resignation is already recorded for {employee.full_name} (UID: {existing_res.resignation_uid}).",
        )

    res_date = payload.resignation_date or date.today()
    lwd = payload.last_working_date or (res_date + timedelta(days=30))
    deadline = payload.replacement_deadline or lwd

    res_uid = f"RES-{uuid.uuid4().hex[:8].upper()}"
    resignation = EmployeeResignation(
        resignation_uid=res_uid,
        company_id=target_company,
        employee_id=employee.id,
        role_id=employee.role_id,
        department_id=employee.department_id,
        resignation_date=res_date,
        last_working_date=lwd,
        replacement_deadline=deadline,
        status="Confirmed",
        reason=payload.reason or "Voluntary resignation with 30-day notice period",
        created_by_user_id=current_user.id,
    )
    db.add(resignation)

    # Update employee availability to indicate notice period
    employee.availability_status = "Notice Period - Resigned"

    db.commit()
    db.refresh(resignation)

    # Recalculate any draft workforce plans for this company so demand updates automatically
    draft_plans = db.execute(
        select(WorkforcePlan).where(WorkforcePlan.company_id == target_company, WorkforcePlan.status == "Draft")
    ).scalars().all()
    for dp in draft_plans:
        try:
            calculate_workforce_plan(db, dp.id)
        except Exception:
            pass
    db.commit()

    # Load details for response
    role = db.execute(select(JobRole).where(JobRole.id == resignation.role_id)).scalar_one_or_none()
    dept = db.execute(select(Department).where(Department.id == resignation.department_id)).scalar_one_or_none()

    return EmployeeResignationOut(
        id=resignation.id,
        resignation_uid=resignation.resignation_uid,
        company_id=resignation.company_id,
        employee_id=resignation.employee_id,
        employee_name=employee.full_name,
        role_id=resignation.role_id,
        role_title=role.job_title if role else resignation.role_id,
        department_id=resignation.department_id,
        department_name=dept.name if dept else resignation.department_id,
        resignation_date=str(resignation.resignation_date),
        last_working_date=str(resignation.last_working_date),
        replacement_deadline=str(resignation.replacement_deadline),
        status=resignation.status,
        reason=resignation.reason,
        created_at=str(resignation.created_at),
    )


@router.get("/resignations", response_model=List[EmployeeResignationOut])
def list_employee_resignations(
    company_id: Optional[str] = Query(None, description="Company ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List active and historical employee resignations for the organization."""
    target_company = _resolve_company_id(company_id, current_user)
    resignations = db.execute(
        select(EmployeeResignation, Employee, JobRole, Department)
        .join(Employee, Employee.id == EmployeeResignation.employee_id)
        .join(JobRole, JobRole.id == EmployeeResignation.role_id)
        .join(Department, Department.id == EmployeeResignation.department_id)
        .where(EmployeeResignation.company_id == target_company)
        .order_by(EmployeeResignation.created_at.desc())
    ).all()

    return [
        EmployeeResignationOut(
            id=res.id,
            resignation_uid=res.resignation_uid,
            company_id=res.company_id,
            employee_id=res.employee_id,
            employee_name=emp.full_name,
            role_id=res.role_id,
            role_title=role.job_title,
            department_id=res.department_id,
            department_name=dept.name,
            resignation_date=str(res.resignation_date),
            last_working_date=str(res.last_working_date),
            replacement_deadline=str(res.replacement_deadline),
            status=res.status,
            reason=res.reason,
            created_at=str(res.created_at),
        )
        for res, emp, role, dept in resignations
    ]


# ---------------------------------------------------------------------------
# Succession Decision Engine
# ---------------------------------------------------------------------------

@router.post("/succession/evaluate", response_model=SuccessionEvaluationOut)
def evaluate_succession(
    payload: SuccessionEvaluationRequest,
    company_id: Optional[str] = Query(None, description="Company ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Evaluate internal candidate viability, feasible upskilling timelines, and succession recommendations."""
    target_company = _resolve_company_id(company_id, current_user)
    try:
        result = evaluate_role_succession(
            db=db,
            company_id=target_company,
            role_id=payload.role_id,
            resigning_employee_id=payload.resigning_employee_id,
            replacement_deadline_days=payload.replacement_deadline_days,
            readiness_threshold=payload.readiness_threshold,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ---------------------------------------------------------------------------
# Intelligent Workforce Allocation Studio
# ---------------------------------------------------------------------------

class AcceptAllocationRequest(BaseModel):
    plan_id: str
    role_headcounts: dict[str, int]
    notes: Optional[str] = None


@router.post("/allocation/recommend", response_model=IntelligentAllocationResult)
def recommend_workforce_allocation(
    payload: IntelligentAllocationRequest,
    company_id: Optional[str] = Query(None, description="Company ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Intelligently determines recommended department-wise and role-wise workforce allocation
    based on high-level target headcount, business objectives, department growth priorities,
    project workloads, budget limits, confirmed resignations, and talent matching.
    """
    target_company = _resolve_company_id(company_id, current_user)
    try:
        result = compute_intelligent_allocation(
            db=db,
            company_id=target_company,
            request=payload,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/allocation/accept", response_model=WorkforcePlanDetail)
def accept_workforce_allocation(
    payload: AcceptAllocationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    HR reviews and accepts recommended or modified role headcounts.
    Populates active draft WorkforcePlanRole rows and recalculates the plan.
    """
    _check_plan_access(db, payload.plan_id, current_user, lock=True)
    plan = db.scalar(select(WorkforcePlan).where(WorkforcePlan.id == payload.plan_id))
    if not plan:
        raise HTTPException(status_code=404, detail="Workforce plan not found")
    if plan.status != "Draft":
        raise HTTPException(status_code=400, detail="Cannot apply allocation to an Approved or Archived plan")

    existing_roles = {
        pr.role_id: pr.annual_attrition_rate
        for pr in db.scalars(
            select(WorkforcePlanRole).where(WorkforcePlanRole.plan_id == payload.plan_id)
        ).all()
    }

    updates = [
        WorkforcePlanRoleUpdate(
            role_id=role_id,
            annual_attrition_rate=existing_roles.get(role_id, 0.10),
            planned_headcount=count,
        )
        for role_id, count in payload.role_headcounts.items()
    ]

    if payload.notes:
        plan.notes = (plan.notes + "\n" + payload.notes) if plan.notes else payload.notes

    try:
        updated_plan = update_plan_roles(db, payload.plan_id, updates)
        db.commit()
        return updated_plan
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))



