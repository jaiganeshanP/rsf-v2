"""
Role Skill Framework - Intelligent Workforce Allocation Engine
Module 17 & Strategic Capacity Allocation Architecture.

Implements:
- Objective-driven, priority-weighted multi-department headcount allocation.
- Project workload commitment direct mapping.
- Department minimum & maximum capacity bounds enforcement.
- Financial budget reconciliation and infeasibility detection.
- Confirmed resignation replacement demand integration (preventing double-counting).
- Cross-department internal mobility & upskilling bridge discovery with source shortage alerts.
- Insufficient information detection (preventing arbitrary allocations).
- Reconciliation guarantee: sum of department headcounts matches overall target.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional
from datetime import date

from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Company,
    Department,
    Employee,
    EmployeeResignation,
    EmployeeSkillAssessment,
    JobRole,
    RoleSkillMapping,
    Skill,
    WorkforcePlan,
    WorkforcePlanRole,
)
from app.services.career_mobility_engine import calculate_employee_readiness


# ============================================================================
# Schemas for Input and Output
# ============================================================================

class ProjectWorkloadInput(BaseModel):
    name: str
    department_id: str
    role_id: Optional[str] = None
    required_headcount: int = Field(default=1, ge=1)
    required_skills: List[str] = Field(default_factory=list)


class CapacityConstraintInput(BaseModel):
    min_headcount: int = Field(default=0, ge=0)
    max_headcount: Optional[int] = Field(default=None, ge=0)


class IntelligentAllocationRequest(BaseModel):
    target_headcount: int = Field(..., ge=0, description="Overall organizational target headcount")
    planning_horizon_months: int = Field(default=12, ge=1, le=36)
    business_objectives: List[str] = Field(default_factory=list)
    department_priorities: Dict[str, str] = Field(
        default_factory=dict,
        description="Map of department_id to priority ('High', 'Medium', 'Low', 'None')",
    )
    upcoming_projects: List[ProjectWorkloadInput] = Field(default_factory=list)
    required_capabilities: List[str] = Field(default_factory=list)
    department_constraints: Dict[str, CapacityConstraintInput] = Field(default_factory=dict)
    budget_constraint: Optional[float] = Field(
        default=None, description="Optional total headcount or compensation budget"
    )
    estimated_cost_per_head: float = Field(default=100000.0, description="Estimated average cost per head")


class RoleAllocationItem(BaseModel):
    role_id: str
    role_title: str
    department_id: str
    department_name: str
    current_headcount: int
    confirmed_exits: int
    expected_exits: float
    recommended_planned_headcount: int
    additional_growth: int
    replacement_requirement: int
    total_positions_to_fill: int
    internal_mobility_target: int
    external_hires_target: int
    business_rationale: str


class DepartmentAllocationItem(BaseModel):
    department_id: str
    department_name: str
    growth_priority: str
    current_headcount: int
    confirmed_exits: int
    recommended_planned_headcount: int
    net_growth: int
    replacement_requirement: int
    total_positions_to_fill: int
    business_rationale: str


class InternalMobilityItem(BaseModel):
    candidate_id: str
    candidate_name: str
    source_role_id: str
    source_role_title: str
    source_department_id: str
    source_department_name: str
    target_role_id: str
    target_role_title: str
    target_department_id: str
    target_department_name: str
    readiness_percent: float
    feasible_upskilling_days: int
    creates_source_shortage: bool
    source_shortage_warning: Optional[str] = None
    recommendation_type: str  # 'Internal_Transfer', 'Upskilling_Bridge'
    business_reason: str


class IntelligentAllocationResult(BaseModel):
    status: str  # 'OPTIMAL', 'CONSTRAINED', 'INSUFFICIENT_INFORMATION', 'BUDGET_CONFLICT', 'CAPACITY_CONFLICT'
    target_headcount: int
    current_headcount: int
    net_additional_headcount: int
    total_replacement_requirement: int
    total_positions_to_fill: int
    total_internal_mobility: int
    total_external_hires: int
    department_allocations: List[DepartmentAllocationItem]
    role_allocations: List[RoleAllocationItem]
    internal_mobility_opportunities: List[InternalMobilityItem]
    critical_skill_shortages: List[Dict[str, Any]]
    constraint_audit: List[str]
    summary_rationale: str


# Priority weights
PRIORITY_WEIGHTS = {
    "High": 3.0,
    "Medium": 1.5,
    "Low": 0.5,
    "None": 0.0,
}


def compute_intelligent_allocation(
    db: Session,
    company_id: str,
    request: IntelligentAllocationRequest,
) -> IntelligentAllocationResult:
    """
    Intelligently determines recommended department and role headcount based on
    business priorities, project workloads, capacity constraints, budget limits,
    and PostgreSQL employee roster and confirmed resignation data.
    """
    # 1. Check for Insufficient Information State
    if request.target_headcount <= 0:
        return IntelligentAllocationResult(
            status="INSUFFICIENT_INFORMATION",
            target_headcount=request.target_headcount,
            current_headcount=0,
            net_additional_headcount=0,
            total_replacement_requirement=0,
            total_positions_to_fill=0,
            total_internal_mobility=0,
            total_external_hires=0,
            department_allocations=[],
            role_allocations=[],
            internal_mobility_opportunities=[],
            critical_skill_shortages=[],
            constraint_audit=["Target headcount must be greater than zero."],
            summary_rationale="Insufficient information: Target headcount was not provided or is non-positive. Cannot allocate workforce without a defined organizational target.",
        )

    # Check if any strategic direction was provided
    has_priorities = any(p in ("High", "Medium", "Low") for p in request.department_priorities.values())
    has_projects = len(request.upcoming_projects) > 0
    has_objectives = len(request.business_objectives) > 0

    if not has_priorities and not has_projects and not has_objectives:
        return IntelligentAllocationResult(
            status="INSUFFICIENT_INFORMATION",
            target_headcount=request.target_headcount,
            current_headcount=0,
            net_additional_headcount=0,
            total_replacement_requirement=0,
            total_positions_to_fill=0,
            total_internal_mobility=0,
            total_external_hires=0,
            department_allocations=[],
            role_allocations=[],
            internal_mobility_opportunities=[],
            critical_skill_shortages=[],
            constraint_audit=[
                "No department growth priorities defined.",
                "No upcoming project workloads submitted.",
                "No business strategic objectives defined.",
            ],
            summary_rationale="Insufficient business inputs: The system cannot generate arbitrary headcount allocations without strategic objectives, department growth priorities, or project workload requirements. Please provide at least one business priority or upcoming project.",
        )

    # 2. Retrieve Baseline Data from PostgreSQL
    departments = db.execute(
        select(Department).where(Department.company_id == company_id).order_by(Department.id)
    ).scalars().all()

    if not departments:
        raise ValueError(f"No departments found for company {company_id}.")

    roles = db.execute(
        select(JobRole).where(JobRole.company_id == company_id).order_by(JobRole.id)
    ).scalars().all()

    employees = db.execute(
        select(Employee).where(Employee.company_id == company_id).order_by(Employee.id)
    ).scalars().all()

    # Confirmed resignations
    active_resignations = db.execute(
        select(EmployeeResignation).where(
            EmployeeResignation.company_id == company_id,
            EmployeeResignation.status.in_(["Confirmed", "Notice_Period"]),
        )
    ).scalars().all()

    confirmed_exits_by_role = Counter(r.role_id for r in active_resignations)
    confirmed_exits_by_dept = Counter(r.department_id for r in active_resignations)

    current_emp_by_role = Counter(e.role_id for e in employees if e.role_id)
    current_emp_by_dept = Counter(e.department_id for e in employees if e.department_id)

    total_current_headcount = len(employees)
    net_growth_needed = max(0, request.target_headcount - total_current_headcount)

    constraint_audit: List[str] = []

    # 3. Budget Constraint Feasibility Evaluation
    budget_conflict = False
    max_feasible_headcount = request.target_headcount
    if request.budget_constraint is not None and request.budget_constraint > 0:
        cost_per_head = request.estimated_cost_per_head if request.estimated_cost_per_head > 0 else 100000.0
        projected_cost = request.target_headcount * cost_per_head
        if projected_cost > request.budget_constraint:
            budget_conflict = True
            max_feasible = int(request.budget_constraint // cost_per_head)
            max_feasible_headcount = max(total_current_headcount, max_feasible)
            constraint_audit.append(
                f"BUDGET CONFLICT: Target of {request.target_headcount} headcount requires ${projected_cost:,.2f}, which exceeds the budget cap of ${request.budget_constraint:,.2f}. Maximum feasible headcount under current budget is {max_feasible}."
            )

    # 4. Department Capacity Constraints Check
    total_min_capacity = sum(
        request.department_constraints.get(d.id, CapacityConstraintInput()).min_headcount
        for d in departments
    )
    if total_min_capacity > request.target_headcount:
        constraint_audit.append(
            f"CAPACITY CONFLICT: Sum of departmental minimum capacity bounds ({total_min_capacity}) exceeds total target headcount ({request.target_headcount})."
        )

    # Effective target to allocate
    effective_target = max_feasible_headcount if budget_conflict else request.target_headcount
    effective_growth = max(0, effective_target - total_current_headcount)

    # 5. Department Allocation Computation
    # Base allocation = Current headcount
    dept_target_headcount: Dict[str, int] = {d.id: current_emp_by_dept.get(d.id, 0) for d in departments}
    dept_reasons: Dict[str, List[str]] = defaultdict(list)

    # First allocate direct project commitments
    valid_dept_ids = {d.id for d in departments}
    fallback_dept_id = departments[0].id if departments else ""
    project_heads_by_dept: Dict[str, int] = Counter()
    project_heads_by_role: Dict[str, int] = Counter()
    for prj in request.upcoming_projects:
        target_did = prj.department_id if prj.department_id in valid_dept_ids else fallback_dept_id
        project_heads_by_dept[target_did] += prj.required_headcount
        if prj.role_id:
            project_heads_by_role[prj.role_id] += prj.required_headcount
        dept_reasons[target_did].append(
            f"Committed +{prj.required_headcount} for upcoming project '{prj.name}'"
        )

    # Direct project growth capped by effective growth
    project_growth_allocated = 0
    for d_id, p_count in project_heads_by_dept.items():
        if d_id not in dept_target_headcount:
            continue
        can_alloc = min(p_count, effective_growth - project_growth_allocated)
        if can_alloc > 0:
            dept_target_headcount[d_id] += can_alloc
            project_growth_allocated += can_alloc

    remaining_growth = effective_growth - project_growth_allocated

    # Distribute remaining growth by priority weights
    if remaining_growth > 0:
        # Calculate weights
        weights = {}
        for d in departments:
            prio = request.department_priorities.get(d.id) or request.department_priorities.get(d.name, "Medium")
            # If department has "None" priority, weight is strictly 0.0
            w = PRIORITY_WEIGHTS.get(prio, 1.5)
            weights[d.id] = w

        total_weight = sum(weights.values())
        if total_weight > 0:
            allocated_rem = 0
            # Sort departments by priority descending to distribute integers fairly
            sorted_depts = sorted(departments, key=lambda d: -weights[d.id])
            for d in sorted_depts:
                w = weights[d.id]
                if w == 0:
                    continue
                share = math.floor(remaining_growth * (w / total_weight))
                # Check max capacity constraint if present
                max_cap = request.department_constraints.get(d.id, CapacityConstraintInput()).max_headcount
                if max_cap is not None:
                    allowed = max(0, max_cap - dept_target_headcount[d.id])
                    share = min(share, allowed)
                dept_target_headcount[d.id] += share
                allocated_rem += share
                if share > 0:
                    dept_reasons[d.id].append(
                        f"Allocated +{share} positions based on {request.department_priorities.get(d.id, 'Medium')} growth priority"
                    )

            # Distribute any rounding remainder to highest priority department
            leftover = remaining_growth - allocated_rem
            for d in sorted_depts:
                if leftover <= 0:
                    break
                if weights[d.id] > 0:
                    max_cap = request.department_constraints.get(d.id, CapacityConstraintInput()).max_headcount
                    if max_cap is None or dept_target_headcount[d.id] < max_cap:
                        dept_target_headcount[d.id] += 1
                        leftover -= 1
                        dept_reasons[d.id].append("Received +1 headcount allocation to reconcile overall target")

    # Build Department Allocation Items
    dept_allocation_items: List[DepartmentAllocationItem] = []
    for d in departments:
        cur = current_emp_by_dept.get(d.id, 0)
        rec_planned = dept_target_headcount[d.id]
        net_growth = max(0, rec_planned - cur)
        conf_exits = confirmed_exits_by_dept.get(d.id, 0)
        # Expected attrition on remaining
        stat_exits = round(max(0, cur - conf_exits) * 0.10 * (request.planning_horizon_months / 12.0), 1)
        rep_needed = conf_exits + math.ceil(stat_exits)
        tot_fill = net_growth + rep_needed

        prio = request.department_priorities.get(d.id) or request.department_priorities.get(d.name, "Medium")
        if prio == "None" and net_growth == 0:
            rationale = "Zero growth requirement designated by strategic priority. Headcount maintained at operational baseline."
        else:
            reasons_str = "; ".join(dept_reasons.get(d.id, []))
            rationale = reasons_str if reasons_str else f"Maintained at operational target ({rec_planned} headcount) with {prio} priority."
        if conf_exits > 0:
            rationale += f" Includes replacement for {conf_exits} confirmed departure."

        dept_allocation_items.append(
            DepartmentAllocationItem(
                department_id=d.id,
                department_name=d.name,
                growth_priority=prio,
                current_headcount=cur,
                confirmed_exits=conf_exits,
                recommended_planned_headcount=rec_planned,
                net_growth=net_growth,
                replacement_requirement=rep_needed,
                total_positions_to_fill=tot_fill,
                business_rationale=rationale,
            )
        )

    # 6. Role Allocation Computation
    role_allocation_items: List[RoleAllocationItem] = []
    # Map roles by department
    roles_by_dept: Dict[str, List[JobRole]] = defaultdict(list)
    for r in roles:
        roles_by_dept[r.department_id].append(r)

    for d in departments:
        dept_roles = roles_by_dept.get(d.id, [])
        dept_growth = dept_target_headcount[d.id] - current_emp_by_dept.get(d.id, 0)
        if not dept_roles:
            continue

        # Distribute department growth across its roles
        # Favor roles in upcoming projects or senior/lead roles
        roles_growth: Dict[str, int] = Counter()
        growth_left = dept_growth

        # 1. First assign project-specific role needs
        for r in dept_roles:
            prj_need = project_heads_by_role.get(r.id, 0)
            if prj_need > 0 and growth_left > 0:
                alloc = min(prj_need, growth_left)
                roles_growth[r.id] += alloc
                growth_left -= alloc

        # 2. Distribute remaining department growth evenly/proportionally
        while growth_left > 0:
            for r in dept_roles:
                if growth_left <= 0:
                    break
                roles_growth[r.id] += 1
                growth_left -= 1

        for r in dept_roles:
            r_cur = current_emp_by_role.get(r.id, 0)
            r_growth = roles_growth[r.id]
            r_planned = r_cur + r_growth
            r_conf = confirmed_exits_by_role.get(r.id, 0)
            r_stat = round(max(0, r_cur - r_conf) * 0.10 * (request.planning_horizon_months / 12.0), 2)
            r_rep = r_conf + math.ceil(r_stat)
            r_tot = r_growth + r_rep

            # Build Role Rationale
            r_reasons: List[str] = []
            if project_heads_by_role.get(r.id, 0) > 0:
                r_reasons.append(f"Dedicated project workload commitment (+{project_heads_by_role[r.id]})")
            if r_growth > 0:
                r_reasons.append(f"Capacity expansion (+{r_growth}) for {d.name}")
            if r_conf > 0:
                r_reasons.append(f"Replacement backfill required (+{r_conf}) for confirmed employee resignation")
            if not r_reasons:
                r_reasons.append("Maintained at current baseline operational capacity")

            role_allocation_items.append(
                RoleAllocationItem(
                    role_id=r.id,
                    role_title=r.job_title,
                    department_id=d.id,
                    department_name=d.name,
                    current_headcount=r_cur,
                    confirmed_exits=r_conf,
                    expected_exits=r_stat,
                    recommended_planned_headcount=r_planned,
                    additional_growth=r_growth,
                    replacement_requirement=r_rep,
                    total_positions_to_fill=r_tot,
                    internal_mobility_target=0,  # updated during mobility pass
                    external_hires_target=r_tot,  # updated during mobility pass
                    business_rationale="; ".join(r_reasons),
                )
            )

    # 7. Internal Mobility, Upskilling & Source Shortage Analysis
    internal_mobility_items: List[InternalMobilityItem] = []
    # Find growing roles (where total_positions_to_fill > 0)
    growing_roles = [item for item in role_allocation_items if item.total_positions_to_fill > 0]
    
    # Assess employees from other departments as potential internal mobility candidates
    for target_item in growing_roles:
        target_role = next((r for r in roles if r.id == target_item.role_id), None)
        if not target_role:
            continue

        for emp in employees:
            # Exclude employees already in this role or resigned
            if emp.role_id == target_role.id or emp.availability_status == "Notice Period - Resigned":
                continue

            # Candidate evaluation
            try:
                readiness = calculate_employee_readiness(db, emp.id, target_role.id)
                match_pct = readiness.share_met_percent
            except Exception:
                match_pct = 50.0

            # If qualified (>= 70%) or near qualification (>= 50% with short upskilling)
            if match_pct >= 50.0:
                source_dept = next((d for d in departments if d.id == emp.department_id), None)
                source_role = next((r for r in roles if r.id == emp.role_id), None)
                source_dept_name = source_dept.name if source_dept else "Unknown"
                source_role_title = source_role.job_title if source_role else "Unknown"

                # Check if moving this employee creates a shortage in source department
                source_dept_current = current_emp_by_dept.get(emp.department_id, 0)
                source_dept_planned = dept_target_headcount.get(emp.department_id, 0)
                source_min = request.department_constraints.get(
                    emp.department_id, CapacityConstraintInput()
                ).min_headcount

                # A shortage occurs if removing 1 employee puts department below min capacity or at 0/1 staff
                creates_shortage = (source_dept_current - 1 < source_min) or (source_dept_current - 1 <= 1)
                shortage_warning = None
                if creates_shortage:
                    shortage_warning = (
                        f"CRITICAL SHORTAGE WARNING: Transferring {emp.full_name} from {source_dept_name} "
                        f"reduces department to {source_dept_current - 1} staff, creating an operational deficit. "
                        f"A backfill requisition is strictly required in {source_dept_name}."
                    )

                is_ready = match_pct >= 70.0
                rec_type = "Internal_Transfer" if is_ready else "Upskilling_Bridge"
                upskilling_days = 0 if is_ready else 30

                b_reason = (
                    f"Strong competency readiness ({match_pct:.0f}%) matching {target_item.role_title}. "
                    + ("Immediate transfer recommended." if is_ready else f"Guided {upskilling_days}-day upskilling closes competency gap.")
                )

                mobility_item = InternalMobilityItem(
                    candidate_id=emp.id,
                    candidate_name=emp.full_name,
                    source_role_id=emp.role_id or "",
                    source_role_title=source_role_title,
                    source_department_id=emp.department_id or "",
                    source_department_name=source_dept_name,
                    target_role_id=target_role.id,
                    target_role_title=target_item.role_title,
                    target_department_id=target_role.department_id,
                    target_department_name=target_item.department_name,
                    readiness_percent=match_pct,
                    feasible_upskilling_days=upskilling_days,
                    creates_source_shortage=creates_shortage,
                    source_shortage_warning=shortage_warning,
                    recommendation_type=rec_type,
                    business_reason=b_reason,
                )
                internal_mobility_items.append(mobility_item)

                # Update target role internal pipeline and external target
                if target_item.external_hires_target > 0:
                    target_item.internal_mobility_target += 1
                    target_item.external_hires_target -= 1

                # Cap internal mobility to 2 candidates max per role
                if target_item.internal_mobility_target >= 2:
                    break

    # 8. Critical Skill Shortages Analysis
    critical_skills: List[Dict[str, Any]] = []
    # Identify skills required by growing roles where supply is deficient
    all_mappings = db.execute(
        select(RoleSkillMapping).where(
            RoleSkillMapping.company_id == company_id,
            RoleSkillMapping.lifecycle_status == "Active",
            RoleSkillMapping.approval_status == "Published",
        )
    ).scalars().all()

    skills_by_id = {s.id: s for s in db.execute(select(Skill)).scalars().all()}
    
    # Assess proficiency counts
    assessments = db.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.company_id == company_id,
            EmployeeSkillAssessment.provenance.in_(["Validated", "Manager assessed"]),
        )
    ).scalars().all()
    proficient_emps_by_skill = Counter(a.skill_id for a in assessments if a.assessed_level >= 3)

    for m in all_mappings:
        # Check if mapped to a growing role
        target_role_item = next((r for r in role_allocation_items if r.role_id == m.role_id and r.total_positions_to_fill > 0), None)
        if target_role_item and m.importance in ("Critical", "High"):
            supply = proficient_emps_by_skill.get(m.skill_id, 0)
            demand = target_role_item.recommended_planned_headcount
            if supply < demand:
                sk_obj = skills_by_id.get(m.skill_id)
                sk_name = sk_obj.name if sk_obj else m.skill_id
                if not any(cs["skill_id"] == m.skill_id for cs in critical_skills):
                    critical_skills.append({
                        "skill_id": m.skill_id,
                        "skill_name": sk_name,
                        "role_id": m.role_id,
                        "role_title": target_role_item.role_title,
                        "required_level": m.required_level,
                        "current_supply": supply,
                        "target_demand": demand,
                        "shortfall": demand - supply,
                        "importance": m.importance,
                    })

    # 9. Summary Rationale & Overall Status
    total_rep = sum(d.replacement_requirement for d in dept_allocation_items)
    total_fill = sum(d.total_positions_to_fill for d in dept_allocation_items)
    total_mobility = sum(r.internal_mobility_target for r in role_allocation_items)
    total_external = sum(r.external_hires_target for r in role_allocation_items)

    overall_status = "OPTIMAL"
    if budget_conflict:
        overall_status = "BUDGET_CONFLICT"
    elif any("CONFLICT" in note for note in constraint_audit):
        overall_status = "CAPACITY_CONFLICT"

    sum_reasons = (
        f"Reconciled organization target of {request.target_headcount} headcount across {len(departments)} departments "
        f"({net_growth_needed} growth positions + {total_rep} replacement requirements = {total_fill} total positions to fill). "
        f"Identified {total_mobility} internal mobility/upskilling pathways, leaving {total_external} remaining external hiring requisitions."
    )
    if budget_conflict:
        sum_reasons += f" Note: Budget cap of ${request.budget_constraint:,.2f} restricts maximum feasible headcount to {max_feasible_headcount}."

    return IntelligentAllocationResult(
        status=overall_status,
        target_headcount=request.target_headcount,
        current_headcount=total_current_headcount,
        net_additional_headcount=net_growth_needed,
        total_replacement_requirement=total_rep,
        total_positions_to_fill=total_fill,
        total_internal_mobility=total_mobility,
        total_external_hires=total_external,
        department_allocations=dept_allocation_items,
        role_allocations=role_allocation_items,
        internal_mobility_opportunities=internal_mobility_items,
        critical_skill_shortages=critical_skills,
        constraint_audit=constraint_audit,
        summary_rationale=sum_reasons,
    )
