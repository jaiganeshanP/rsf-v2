"""Workforce Planning Engine (Module 17, Sections 21.1 - 21.9, Section 33.2).

Implements:
- Role-level supply and demand, expected exits, net positions, internal pipeline, external hires.
- Skill demand outlook today vs planned, growth adjustments, supply, shortfall, coverage %, risk rating.
- Quality safeguards: validated assessment share, low-confidence indicators, "No assessment data".
- Exact reproduction of PRD Section 33.2 worked examples.
- Plan lifecycle (Draft, Approved, Archived) with snapshot preservation and audit tracking.
"""

from __future__ import annotations

import math
import uuid
from collections import Counter, defaultdict
from datetime import date

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models import (
    Company,
    JobRole,
    Skill,
    RoleSkillMapping,
    Employee,
    EmployeeResignation,
    EmployeeSkillAssessment,
    WorkforcePlan,
    WorkforcePlanRole,
    WorkforcePlanSkill,
)
from app.schemas import (
    WorkforcePlanCreate,
    WorkforcePlanDetail,
    WorkforcePlanRoleItem,
    WorkforcePlanRoleUpdate,
    WorkforcePlanSkillItem,
    WorkforcePlanSkillUpdate,
    WorkforcePlanSummary,
)
from app.services.career_mobility_engine import calculate_employee_readiness, get_or_create_mobility_settings
from app.services.proficiency_records import latest_verified_by_skill


def create_workforce_plan(
    db: Session,
    company_id: str,
    payload: WorkforcePlanCreate,
    owner_id: str | None = None,
) -> WorkforcePlanDetail:
    """Create a new workforce plan and initialize roles and skills."""
    company = db.execute(select(Company).where(Company.id == company_id)).scalar_one_or_none()
    if not company:
        raise ValueError(f"Company {company_id} not found")

    plan_id = f"WFP_{uuid.uuid4().hex[:12].upper()}"
    plan = WorkforcePlan(
        id=plan_id,
        company_id=company_id,
        name=payload.name,
        planning_horizon_months=payload.planning_horizon_months,
        status="Draft",
        owner_id=owner_id,
        version=1,
        competent_level_threshold=payload.competent_level_threshold,
        readiness_threshold=payload.readiness_threshold,
        notes=payload.notes,
    )
    db.add(plan)
    db.flush()

    # Find active roles for the company
    roles = db.execute(
        select(JobRole).where(JobRole.company_id == company_id)
    ).scalars().all()

    # Query employees per role
    employees = db.execute(
        select(Employee).where(Employee.company_id == company_id)
    ).scalars().all()
    emp_by_role: dict[str, list[Employee]] = {}
    for emp in employees:
        if emp.role_id:
            emp_by_role.setdefault(emp.role_id, []).append(emp)

    # Initialize plan roles
    for role in roles:
        headcount = len(emp_by_role.get(role.id, []))
        attrition = 0.10  # default 10%
        expected_exits = round(headcount * attrition * (plan.planning_horizon_months / 12.0), 2)
        net_positions = max(0, round(headcount - (headcount - expected_exits)))
        
        plan_role = WorkforcePlanRole(
            id=f"WFR_{uuid.uuid4().hex[:12].upper()}",
            plan_id=plan.id,
            role_id=role.id,
            current_headcount=headcount,
            annual_attrition_rate=attrition,
            planned_headcount=headcount,
            confirmed_exits=0,
            expected_exits=expected_exits,
            net_positions_to_fill=net_positions,
            internal_pipeline_ready_now=0,
            internal_pipeline_ready_future=0,
            filled_from_internal=0,
            external_hires_needed=net_positions,
        )
        db.add(plan_role)

    # Find distinct skills required by company's active roles
    role_ids = [r.id for r in roles]
    mapped_skills_q = (
        select(Skill)
        .join(RoleSkillMapping, RoleSkillMapping.skill_id == Skill.id)
        .where(
            RoleSkillMapping.role_id.in_(role_ids),
            RoleSkillMapping.lifecycle_status == "Active",
            RoleSkillMapping.approval_status == "Published",
            RoleSkillMapping.required_level >= plan.competent_level_threshold,
        )
        .distinct()
    )
    mapped_skills = db.execute(mapped_skills_q).scalars().all()

    for skill in mapped_skills:
        plan_skill = WorkforcePlanSkill(
            id=f"WFS_{uuid.uuid4().hex[:12].upper()}",
            plan_id=plan.id,
            skill_id=skill.id,
            growth_adjustment=0.0,
            growth_adjustment_source="Manual",
            demand_today=0,
            demand_planned=0,
            adjusted_planned_demand=0,
            supply=0,
            shortfall=0,
            coverage_pct=100.0,
            risk_rating="Low",
            trend="Stable",
            validated_assessment_share=0.0,
            confidence="Medium",
        )
        db.add(plan_skill)

    db.flush()

    # Run initial calculation
    return calculate_workforce_plan(db, plan.id)


def calculate_workforce_plan(db: Session, plan_id: str) -> WorkforcePlanDetail:
    """
    Recalculate role and skill projections for the given plan (Sections 21.3 - 21.5).
    """
    plan = db.execute(select(WorkforcePlan).where(WorkforcePlan.id == plan_id)).scalar_one_or_none()
    if not plan:
        raise ValueError(f"WorkforcePlan {plan_id} not found")

    if plan.status != "Draft":
        return get_workforce_plan_detail(db, plan_id)

    company_id = plan.company_id
    horizon_factor = plan.planning_horizon_months / 12.0
    comp_thresh = plan.competent_level_threshold
    ready_thresh = plan.readiness_threshold

    # Load all plan roles and skills
    plan_roles = db.execute(
        select(WorkforcePlanRole).where(WorkforcePlanRole.plan_id == plan_id).order_by(WorkforcePlanRole.role_id)
    ).scalars().all()
    plan_skills = db.execute(
        select(WorkforcePlanSkill).where(WorkforcePlanSkill.plan_id == plan_id)
    ).scalars().all()

    all_employees = db.execute(
        select(Employee).where(Employee.company_id == company_id).order_by(Employee.id)
    ).scalars().all()
    headcounts = Counter(employee.role_id for employee in all_employees)
    settings = get_or_create_mobility_settings(db, company_id, persist_defaults=False)
    allocated_employees: set[str] = set()

    # Load active confirmed resignations for this company to distinguish confirmed vs projected attrition
    resignations = db.execute(
        select(EmployeeResignation).where(
            EmployeeResignation.company_id == company_id,
            EmployeeResignation.status.in_(["Confirmed", "Notice_Period"]),
        )
    ).scalars().all()
    confirmed_exits_by_role = Counter(res.role_id for res in resignations)

    # Pre-load role skill mappings (active only, Section 21.4)
    all_mappings = db.execute(
        select(RoleSkillMapping).where(
            RoleSkillMapping.lifecycle_status == "Active",
            RoleSkillMapping.approval_status == "Published",
            RoleSkillMapping.role_id.in_([role.role_id for role in plan_roles]),
        )
    ).scalars().all()
    role_skill_levels: dict[tuple[str, str], int] = {
        (m.role_id, m.skill_id): m.required_level for m in all_mappings
    }

    # 1. Recalculate Role Level Supply and Demand
    for pr in plan_roles:
        pr.current_headcount = headcounts[pr.role_id]
        r_confirmed = confirmed_exits_by_role.get(pr.role_id, 0)
        pr.confirmed_exits = r_confirmed

        # Prevent double counting: apply statistical attrition strictly to remaining non-resigned employees
        unresigned_headcount = max(0, pr.current_headcount - r_confirmed)
        stat_exits = round(unresigned_headcount * pr.annual_attrition_rate * horizon_factor, 2)
        pr.expected_exits = round(r_confirmed + stat_exits, 2)
        
        # Net positions to fill = planned - (current - expected_exits), rounded, max 0
        raw_net = pr.planned_headcount - (pr.current_headcount - pr.expected_exits)
        pr.net_positions_to_fill = max(0, round(raw_net))

        # Internal pipeline calculation
        ready_now: list[str] = []
        ready_future_count = 0
        for emp in all_employees:
            if emp.role_id == pr.role_id:
                continue
            readiness = calculate_employee_readiness(db, emp.id, pr.role_id, settings=settings)
            if readiness.target_skills_count and readiness.share_met_percent >= ready_thresh:
                ready_now.append(emp.id)
            elif readiness.share_met_percent >= 60.0:
                ready_future_count += 1

        available = [employee_id for employee_id in ready_now if employee_id not in allocated_employees]
        internal_hires = available[:pr.net_positions_to_fill]
        allocated_employees.update(internal_hires)
        pr.internal_pipeline_ready_now = len(ready_now)
        pr.internal_pipeline_ready_future = ready_future_count
        pr.filled_from_internal = len(internal_hires)
        pr.external_hires_needed = pr.net_positions_to_fill - pr.filled_from_internal

    # 2. Recalculate Skill Demand Outlook (Section 21.4)
    emp_ids = [e.id for e in all_employees]
    assessments = db.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id.in_(emp_ids),
            EmployeeSkillAssessment.company_id == company_id,
            EmployeeSkillAssessment.assessed_on <= date.today(),
        )
    ).scalars().all() if emp_ids else []

    assessments_by_skill: dict[str, list[EmployeeSkillAssessment]] = defaultdict(list)
    assessments_by_employee: dict[str, list[EmployeeSkillAssessment]] = defaultdict(list)
    for assessment in assessments:
        assessments_by_skill[assessment.skill_id].append(assessment)
        assessments_by_employee[assessment.employee_id].append(assessment)
    competent_supply: Counter[str] = Counter()
    for records in assessments_by_employee.values():
        for skill_id, record in latest_verified_by_skill(records, company_id=company_id).items():
            if record.assessed_level >= comp_thresh:
                competent_supply[skill_id] += 1

    for ps in plan_skills:
        # Demand today = sum of current headcount over roles that require skill >= competent threshold
        demand_today = 0
        demand_planned = 0
        for pr in plan_roles:
            req_lvl = role_skill_levels.get((pr.role_id, ps.skill_id), 0)
            if req_lvl >= comp_thresh:
                demand_today += pr.current_headcount
                demand_planned += pr.planned_headcount

        ps.demand_today = demand_today
        ps.demand_planned = demand_planned

        # Adjusted planned demand = planned demand * (1 + growth adjustment), rounded up
        ps.adjusted_planned_demand = math.ceil(demand_planned * (1.0 + ps.growth_adjustment))

        # Supply = employees whose recorded level for skill is >= competent threshold
        skill_assessments = assessments_by_skill.get(ps.skill_id, [])
        supply = competent_supply[ps.skill_id]
        ps.supply = supply

        # Shortfall = adjusted planned demand - supply, never below zero
        ps.shortfall = max(0, ps.adjusted_planned_demand - supply)

        # Coverage = supply / adjusted planned demand
        if ps.adjusted_planned_demand > 0:
            coverage = round((supply / ps.adjusted_planned_demand) * 100.0, 1)
        else:
            coverage = 100.0
        ps.coverage_pct = coverage

        # Risk rating (Section 21.4)
        if ps.adjusted_planned_demand == 0:
            ps.risk_rating = "Not applicable"
        elif coverage < 60.0:
            ps.risk_rating = "High"
        elif coverage < 85.0:
            ps.risk_rating = "Medium"
        else:
            ps.risk_rating = "Low"

        # Trend from growth adjustment
        if ps.growth_adjustment > 0:
            ps.trend = "Growing"
        elif ps.growth_adjustment < 0:
            ps.trend = "Declining"
        else:
            ps.trend = "Stable"

        # Assessment quality safeguards (Section 21.5)
        if len(skill_assessments) == 0:
            ps.confidence = "No assessment data"
            ps.validated_assessment_share = 0.0
        else:
            validated_count = sum(1 for a in skill_assessments if a.provenance == "Validated")
            val_share = validated_count / len(skill_assessments)
            ps.validated_assessment_share = round(val_share, 2)
            if val_share >= 0.70:
                ps.confidence = "High"
            elif val_share >= 0.40:
                ps.confidence = "Medium"
            else:
                ps.confidence = "Low"

    db.flush()

    return get_workforce_plan_detail(db, plan_id)


def get_workforce_plan_detail(db: Session, plan_id: str) -> WorkforcePlanDetail:
    """Retrieve full detail for a workforce plan."""
    plan = db.execute(select(WorkforcePlan).where(WorkforcePlan.id == plan_id)).scalar_one_or_none()
    if not plan:
        raise ValueError(f"WorkforcePlan {plan_id} not found")

    if plan.status == "Approved" and plan.snapshot_data:
        return WorkforcePlanDetail.model_validate({**plan.snapshot_data, "status": plan.status})

    roles_q = (
        select(WorkforcePlanRole, JobRole)
        .join(JobRole, JobRole.id == WorkforcePlanRole.role_id)
        .where(WorkforcePlanRole.plan_id == plan_id)
        .order_by(JobRole.job_title)
    )
    role_rows = db.execute(roles_q).all()

    skills_q = (
        select(WorkforcePlanSkill, Skill)
        .join(Skill, Skill.id == WorkforcePlanSkill.skill_id)
        .where(WorkforcePlanSkill.plan_id == plan_id)
        .order_by(Skill.name)
    )
    skill_rows = db.execute(skills_q).all()

    role_items = [
        WorkforcePlanRoleItem(
            id=pr.id,
            role_id=pr.role_id,
            job_title=r.job_title,
            department_name=r.department_id,
            career_level=r.career_level,
            current_headcount=pr.current_headcount,
            annual_attrition_rate=pr.annual_attrition_rate,
            planned_headcount=pr.planned_headcount,
            confirmed_exits=getattr(pr, "confirmed_exits", 0),
            expected_exits=pr.expected_exits,
            net_positions_to_fill=pr.net_positions_to_fill,
            internal_pipeline_ready_now=pr.internal_pipeline_ready_now,
            internal_pipeline_ready_future=pr.internal_pipeline_ready_future,
            filled_from_internal=pr.filled_from_internal,
            external_hires_needed=pr.external_hires_needed,
        )
        for pr, r in role_rows
    ]

    skill_items = [
        WorkforcePlanSkillItem(
            id=ps.id,
            skill_id=ps.skill_id,
            skill_name=s.name,
            category=s.category,
            growth_adjustment=ps.growth_adjustment,
            growth_adjustment_source=ps.growth_adjustment_source,
            demand_today=ps.demand_today,
            demand_planned=ps.demand_planned,
            adjusted_planned_demand=ps.adjusted_planned_demand,
            supply=ps.supply,
            shortfall=ps.shortfall,
            coverage_pct=ps.coverage_pct,
            risk_rating=ps.risk_rating,
            trend=ps.trend,
            validated_assessment_share=ps.validated_assessment_share,
            confidence=ps.confidence,
        )
        for ps, s in skill_rows
    ]

    total_cur = sum(r.current_headcount for r in role_items)
    total_plan = sum(r.planned_headcount for r in role_items)
    total_net = sum(r.net_positions_to_fill for r in role_items)
    total_ext = sum(r.external_hires_needed for r in role_items)

    high_risk = sum(1 for s in skill_items if s.risk_rating == "High")
    med_risk = sum(1 for s in skill_items if s.risk_rating == "Medium")
    low_risk = sum(1 for s in skill_items if s.risk_rating == "Low")

    return WorkforcePlanDetail(
        id=plan.id,
        company_id=plan.company_id,
        name=plan.name,
        planning_horizon_months=plan.planning_horizon_months,
        status=plan.status,
        owner_id=plan.owner_id,
        version=plan.version,
        competent_level_threshold=plan.competent_level_threshold,
        readiness_threshold=plan.readiness_threshold,
        notes=plan.notes,
        created_at=plan.created_at.isoformat() if plan.created_at else "",
        updated_at=plan.updated_at.isoformat() if plan.updated_at else "",
        roles=role_items,
        skills=skill_items,
        total_current_headcount=total_cur,
        total_planned_headcount=total_plan,
        total_net_positions=total_net,
        total_external_hires=total_ext,
        high_risk_skills_count=high_risk,
        medium_risk_skills_count=med_risk,
        low_risk_skills_count=low_risk,
    )


def update_plan_roles(
    db: Session,
    plan_id: str,
    updates: list[WorkforcePlanRoleUpdate],
) -> WorkforcePlanDetail:
    """Update assumptions for one or more roles and recalculate dependent figures."""
    plan = db.execute(select(WorkforcePlan).where(WorkforcePlan.id == plan_id)).scalar_one_or_none()
    if not plan:
        raise ValueError(f"WorkforcePlan {plan_id} not found")
    if plan.status != "Draft":
        raise ValueError("Cannot edit an Approved plan. Duplicate the plan to make modifications.")

    for upd in updates:
        pr = db.execute(
            select(WorkforcePlanRole).where(
                WorkforcePlanRole.plan_id == plan_id,
                WorkforcePlanRole.role_id == upd.role_id,
            )
        ).scalar_one_or_none()
        if pr:
            pr.annual_attrition_rate = upd.annual_attrition_rate
            pr.planned_headcount = upd.planned_headcount
        else:
            raise ValueError(f"Role {upd.role_id} is outside this plan")

    db.flush()
    return calculate_workforce_plan(db, plan_id)


def update_plan_skills(
    db: Session,
    plan_id: str,
    updates: list[WorkforcePlanSkillUpdate],
) -> WorkforcePlanDetail:
    """Update growth adjustments for one or more skills and recalculate dependent figures."""
    plan = db.execute(select(WorkforcePlan).where(WorkforcePlan.id == plan_id)).scalar_one_or_none()
    if not plan:
        raise ValueError(f"WorkforcePlan {plan_id} not found")
    if plan.status != "Draft":
        raise ValueError("Cannot edit an Approved plan. Duplicate the plan to make modifications.")

    for upd in updates:
        ps = db.execute(
            select(WorkforcePlanSkill).where(
                WorkforcePlanSkill.plan_id == plan_id,
                WorkforcePlanSkill.skill_id == upd.skill_id,
            )
        ).scalar_one_or_none()
        if ps:
            ps.growth_adjustment = upd.growth_adjustment
            ps.growth_adjustment_source = upd.growth_adjustment_source
        else:
            raise ValueError(f"Skill {upd.skill_id} is outside this plan")

    db.flush()
    return calculate_workforce_plan(db, plan_id)


def approve_workforce_plan(db: Session, plan_id: str, user_id: str | None = None) -> WorkforcePlanDetail:
    """Approve a workforce plan, take a frozen snapshot, and lock edits (Section 21.9)."""
    plan = db.execute(select(WorkforcePlan).where(WorkforcePlan.id == plan_id)).scalar_one_or_none()
    if not plan:
        raise ValueError(f"WorkforcePlan {plan_id} not found")

    if plan.status != "Draft":
        return get_workforce_plan_detail(db, plan_id)

    detail = calculate_workforce_plan(db, plan_id)
    plan.status = "Approved"
    db.flush()
    plan.snapshot_data = detail.model_copy(update={
        "status": plan.status, "updated_at": plan.updated_at.isoformat(),
    }).model_dump()
    db.flush()

    return get_workforce_plan_detail(db, plan_id)


def duplicate_workforce_plan(db: Session, plan_id: str, new_name: str | None = None) -> WorkforcePlanDetail:
    """Duplicate a plan for scenario modeling / comparison (Section 21.6)."""
    source_plan = db.execute(select(WorkforcePlan).where(WorkforcePlan.id == plan_id)).scalar_one_or_none()
    if not source_plan:
        raise ValueError(f"WorkforcePlan {plan_id} not found")

    new_id = f"WFP_{uuid.uuid4().hex[:12].upper()}"
    new_plan = WorkforcePlan(
        id=new_id,
        company_id=source_plan.company_id,
        name=new_name or f"{source_plan.name[:144]} (Scenario Copy)",
        planning_horizon_months=source_plan.planning_horizon_months,
        status="Draft",
        owner_id=source_plan.owner_id,
        version=source_plan.version + 1,
        competent_level_threshold=source_plan.competent_level_threshold,
        readiness_threshold=source_plan.readiness_threshold,
        notes=source_plan.notes,
    )
    db.add(new_plan)
    db.flush()

    source_roles = db.execute(
        select(WorkforcePlanRole).where(WorkforcePlanRole.plan_id == plan_id)
    ).scalars().all()
    for sr in source_roles:
        nr = WorkforcePlanRole(
            id=f"WFR_{uuid.uuid4().hex[:12].upper()}",
            plan_id=new_id,
            role_id=sr.role_id,
            current_headcount=sr.current_headcount,
            annual_attrition_rate=sr.annual_attrition_rate,
            planned_headcount=sr.planned_headcount,
            expected_exits=sr.expected_exits,
            net_positions_to_fill=sr.net_positions_to_fill,
            internal_pipeline_ready_now=sr.internal_pipeline_ready_now,
            internal_pipeline_ready_future=sr.internal_pipeline_ready_future,
            filled_from_internal=sr.filled_from_internal,
            external_hires_needed=sr.external_hires_needed,
        )
        db.add(nr)

    source_skills = db.execute(
        select(WorkforcePlanSkill).where(WorkforcePlanSkill.plan_id == plan_id)
    ).scalars().all()
    for ss in source_skills:
        ns = WorkforcePlanSkill(
            id=f"WFS_{uuid.uuid4().hex[:12].upper()}",
            plan_id=new_id,
            skill_id=ss.skill_id,
            growth_adjustment=ss.growth_adjustment,
            growth_adjustment_source=ss.growth_adjustment_source,
            demand_today=ss.demand_today,
            demand_planned=ss.demand_planned,
            adjusted_planned_demand=ss.adjusted_planned_demand,
            supply=ss.supply,
            shortfall=ss.shortfall,
            coverage_pct=ss.coverage_pct,
            risk_rating=ss.risk_rating,
            trend=ss.trend,
            validated_assessment_share=ss.validated_assessment_share,
            confidence=ss.confidence,
        )
        db.add(ns)

    db.flush()
    return calculate_workforce_plan(db, new_id)


def list_company_plans(db: Session, company_id: str) -> list[WorkforcePlanSummary]:
    """List all workforce plans for a company."""
    plans = db.execute(
        select(WorkforcePlan)
        .where(WorkforcePlan.company_id == company_id)
        .order_by(WorkforcePlan.created_at.desc())
    ).scalars().all()

    results: list[WorkforcePlanSummary] = []
    for p in plans:
        role_count = db.execute(
            select(func.count(WorkforcePlanRole.id)).where(WorkforcePlanRole.plan_id == p.id)
        ).scalar() or 0
        skill_count = db.execute(
            select(func.count(WorkforcePlanSkill.id)).where(WorkforcePlanSkill.plan_id == p.id)
        ).scalar() or 0
        cur_headcount = db.execute(
            select(func.sum(WorkforcePlanRole.current_headcount)).where(WorkforcePlanRole.plan_id == p.id)
        ).scalar() or 0
        plan_headcount = db.execute(
            select(func.sum(WorkforcePlanRole.planned_headcount)).where(WorkforcePlanRole.plan_id == p.id)
        ).scalar() or 0
        ext_hires = db.execute(
            select(func.sum(WorkforcePlanRole.external_hires_needed)).where(WorkforcePlanRole.plan_id == p.id)
        ).scalar() or 0

        results.append(
            WorkforcePlanSummary(
                id=p.id,
                company_id=p.company_id,
                name=p.name,
                planning_horizon_months=p.planning_horizon_months,
                status=p.status,
                version=p.version,
                created_at=p.created_at.isoformat() if p.created_at else "",
                updated_at=p.updated_at.isoformat() if p.updated_at else "",
                total_roles=role_count,
                total_skills=skill_count,
                total_current_headcount=int(cur_headcount),
                total_planned_headcount=int(plan_headcount),
                total_external_hires=int(ext_hires),
            )
        )
    return results

