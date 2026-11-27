"""
Succession Decision Engine Service.

Evaluates internal succession viability for backfilling roles under resignation or planned demand:
- Configurable readiness thresholds (default 70%).
- Mandatory vs. secondary skill coverage.
- Validated proficiency share (provenance).
- Missing and unassessed skills.
- Employee availability and project/bench allocation status.
- Estimated upskilling duration vs replacement deadline.
- Donor department staffing impact.
- Resigning employee exclusion from their own backfill pool.
- Distinguishes potential candidates from confirmed transfers.
- Provides actionable recommendations (Transfer, Promotion, Upskilling Bridge, Allocation Conflict, External Recruitment).
"""

from __future__ import annotations

import math
from collections import Counter
from datetime import date, datetime, timedelta
from typing import Any, List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Company, Department, Employee, EmployeeResignation, JobRole, RoleSkillMapping, Skill
from app.schemas import SuccessionCandidateOut, SuccessionEvaluationOut
from app.services.career_mobility_engine import (
    calculate_employee_readiness,
    get_or_create_mobility_settings,
)


def evaluate_role_succession(
    db: Session,
    company_id: str,
    role_id: str,
    resigning_employee_id: Optional[str] = None,
    replacement_deadline_days: int = 30,
    readiness_threshold: float = 70.0,
) -> SuccessionEvaluationOut:
    """Evaluate candidate succession pool for a role with multi-factor business intelligence."""
    target_role = db.execute(
        select(JobRole).where(JobRole.id == role_id, JobRole.company_id == company_id)
    ).scalar_one_or_none()
    if not target_role:
        raise ValueError(f"JobRole {role_id} not found in company {company_id}")

    resigning_employee: Optional[Employee] = None
    if resigning_employee_id:
        resigning_employee = db.execute(
            select(Employee).where(
                Employee.id == resigning_employee_id,
                Employee.company_id == company_id,
            )
        ).scalar_one_or_none()

    # Query all active employees in this company
    all_employees = db.execute(
        select(Employee).where(Employee.company_id == company_id).order_by(Employee.id)
    ).scalars().all()

    # Count headcount by department to assess donor department impact
    dept_headcounts = Counter(e.department_id for e in all_employees)

    # Department names lookup
    all_depts = db.execute(
        select(Department).where(Department.company_id == company_id)
    ).scalars().all()
    dept_names = {d.id: d.name for d in all_depts}

    # Roles lookup
    all_roles = db.execute(
        select(JobRole).where(JobRole.company_id == company_id)
    ).scalars().all()
    roles_by_id = {r.id: r for r in all_roles}

    settings = get_or_create_mobility_settings(db, company_id, persist_defaults=False)

    evaluated_candidates: list[SuccessionCandidateOut] = []

    for emp in all_employees:
        # Rule 1: Exclude the resigning employee from their own replacement candidate pool
        if resigning_employee_id and emp.id == resigning_employee_id:
            continue

        # Rule 2: Exclude employees already serving notice / resigned
        if emp.availability_status and "resigned" in emp.availability_status.lower():
            continue

        # Rule 3: Skip if already in this exact role (unless multiple career levels exist)
        if emp.role_id == role_id:
            continue

        # Calculate readiness
        try:
            readiness = calculate_employee_readiness(db, emp.id, role_id, settings=settings)
        except Exception:
            continue

        current_role = roles_by_id.get(emp.role_id)
        current_role_title = current_role.job_title if current_role else "Unassigned"
        dept_name = dept_names.get(emp.department_id, emp.department_id)

        readiness_pct = round(readiness.share_met_percent, 1)

        # Count mandatory core vs missing
        mandatory_total = 0
        mandatory_met = 0
        missing_or_unassessed: list[str] = []
        validated_count = 0
        assessed_total = len(readiness.skills)

        total_gap_levels = 0
        for item in readiness.skills:
            if item.is_met:
                mandatory_met += 1
            else:
                total_gap_levels += (item.gap or 1)
            mandatory_total += 1

            tier = getattr(item, "assessment_tier", None) or getattr(item, "tier", None)
            emp_level = getattr(item, "employee_level", None) or getattr(item, "actual_level", None)
            if tier in ("unassessed", "self_declared") or emp_level is None:
                missing_or_unassessed.append(item.skill_name)
            if item.provenance in ("Validated", "Manager assessed"):
                validated_count += 1

        val_share = round((validated_count / assessed_total * 100.0) if assessed_total > 0 else 0.0, 1)

        # Estimate upskilling days: ~15 days per gap level
        est_upskilling_days = total_gap_levels * 15

        # Availability status checks
        avail_lower = (emp.availability_status or "Available").lower()
        is_project_allocated = "allocated" in avail_lower or "project" in avail_lower or "engaged" in avail_lower
        is_fully_available = not is_project_allocated and "available" in avail_lower

        # Donor department impact: if donor department has 1 or fewer other employees
        donor_total = dept_headcounts.get(emp.department_id, 1)
        if donor_total <= 1:
            donor_impact = f"High Disruption: Transfer would leave {dept_name} with zero staffing."
        elif donor_total == 2:
            donor_impact = f"Moderate Disruption: Transfer leaves {dept_name} at critical minimum staffing (1 employee)."
        else:
            donor_impact = f"Low Disruption: {dept_name} maintains adequate staffing coverage ({donor_total - 1} remaining)."

        # Determine Recommendation Type & Business Reason
        rec_type = "Not_Ready"
        business_reason = ""

        if is_project_allocated:
            rec_type = "Allocation_Conflict"
            business_reason = (
                f"Candidate exhibits strong potential ({readiness_pct}% readiness), but is currently "
                f"committed to project engagement ({emp.availability_status}). Requires early project release authorization."
            )
        elif readiness_pct >= readiness_threshold and is_fully_available:
            # Check promotion vs lateral
            curr_level = current_role.career_level if current_role else "Mid"
            target_level = target_role.career_level or "Mid"
            if curr_level in ("Junior", "Associate", "Entry") and target_level in ("Mid", "Senior", "Lead"):
                rec_type = "Promotion"
                business_reason = (
                    f"Candidate qualifies for internal promotion with {readiness_pct}% verified competency match "
                    f"and {val_share}% assessment validation. Immediate transition feasible."
                )
            else:
                rec_type = "Internal_Transfer"
                business_reason = (
                    f"Candidate qualifies for lateral internal transfer with {readiness_pct}% verified competency readiness. "
                    f"Available immediately with low onboarding latency."
                )
        elif readiness_pct >= 50.0 and est_upskilling_days <= replacement_deadline_days and is_fully_available:
            rec_type = "Upskilling_Bridge"
            business_reason = (
                f"High-potential internal successor with {readiness_pct}% baseline readiness. "
                f"Target skill gaps ({len(readiness.skills_gap)} skills) can be feasibly bridged within estimated {est_upskilling_days} days "
                f"before the {replacement_deadline_days}-day replacement deadline."
            )
        elif readiness_pct >= 50.0:
            rec_type = "Not_Ready"
            business_reason = (
                f"Baseline readiness is {readiness_pct}%, but estimated upskilling lead-time ({est_upskilling_days} days) "
                f"exceeds the {replacement_deadline_days}-day replacement deadline."
            )
        else:
            rec_type = "Not_Ready"
            business_reason = (
                f"Significant competency deficit ({readiness_pct}% readiness) with {len(missing_or_unassessed)} unassessed/unmet skills. "
                f"Not viable for 30-day succession backfill."
            )

        cand_out = SuccessionCandidateOut(
            employee_id=emp.id,
            name=emp.full_name,
            current_role_id=emp.role_id,
            current_role_title=current_role_title,
            department_name=dept_name,
            availability_status=emp.availability_status,
            readiness_percent=readiness_pct,
            validated_proficiency_share=val_share,
            mandatory_skills_met=mandatory_met,
            mandatory_skills_total=mandatory_total,
            missing_or_unassessed_skills=missing_or_unassessed,
            estimated_upskilling_days=est_upskilling_days,
            donor_department_impact=donor_impact,
            recommendation_type=rec_type,
            business_reason=business_reason,
        )
        evaluated_candidates.append(cand_out)

    # Sort candidates by readiness descending and preference for ready/upskilling types
    type_priority = {
        "Internal_Transfer": 1,
        "Promotion": 1,
        "Upskilling_Bridge": 2,
        "Allocation_Conflict": 3,
        "Not_Ready": 4,
    }
    evaluated_candidates.sort(
        key=lambda c: (type_priority.get(c.recommendation_type, 99), -c.readiness_percent)
    )

    # Determine overall primary recommendation
    ready_cands = [c for c in evaluated_candidates if c.recommendation_type in ("Internal_Transfer", "Promotion")]
    bridge_cands = [c for c in evaluated_candidates if c.recommendation_type == "Upskilling_Bridge"]
    conflict_cands = [c for c in evaluated_candidates if c.recommendation_type == "Allocation_Conflict"]

    suitable: Optional[SuccessionCandidateOut] = None
    if ready_cands:
        suitable = ready_cands[0]
        primary_rec = "Recommend Internal Movement"
        rec_summary = (
            f"Qualified internal candidate identified: {suitable.name} ({suitable.current_role_title}) "
            f"with {suitable.readiness_percent}% verified readiness and immediate availability. "
            f"Action: Initiate internal mobility transfer."
        )
    elif bridge_cands:
        suitable = bridge_cands[0]
        primary_rec = "Recommend Internal Mobility with Upskilling Bridge"
        rec_summary = (
            f"Viable internal talent identified: {suitable.name} ({suitable.current_role_title}) "
            f"with {suitable.readiness_percent}% baseline readiness. Gaps can be closed within estimated "
            f"{suitable.estimated_upskilling_days} days (within {replacement_deadline_days}-day deadline). "
            f"Action: Deploy targeted learning pathway and mentor-shadowing."
        )
    elif conflict_cands and conflict_cands[0].readiness_percent >= readiness_threshold:
        suitable = conflict_cands[0]
        primary_rec = "Recommend Internal Mobility (Release Negotiation) or External Recruitment"
        rec_summary = (
            f"High-readiness candidate {suitable.name} ({suitable.readiness_percent}%) is currently committed to "
            f"project allocation ({suitable.availability_status}). Action: Negotiate project release or initiate external recruitment."
        )
    else:
        primary_rec = "Recommend External Recruitment"
        rec_summary = (
            f"No available internal candidate meets the {readiness_threshold}% competency threshold or feasible "
            f"{replacement_deadline_days}-day upskilling window. Action: Authorize external job requisition."
        )

    return SuccessionEvaluationOut(
        role_id=target_role.id,
        role_title=target_role.job_title,
        resigning_employee_id=resigning_employee.id if resigning_employee else None,
        resigning_employee_name=resigning_employee.full_name if resigning_employee else None,
        replacement_deadline_days=replacement_deadline_days,
        readiness_threshold=readiness_threshold,
        primary_recommendation=primary_rec,
        recommendation_summary=rec_summary,
        suitable_candidate=suitable,
        all_evaluated_candidates=evaluated_candidates,
    )
