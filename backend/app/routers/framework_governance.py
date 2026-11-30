"""Framework Change Management, Version Snapshots, and Workforce Impact Router (Phase 6).

Provides:
- GET  /api/v1/framework/versions
- GET  /api/v1/framework/changes
- POST /api/v1/framework/versions/{pixel_id}/publish
- GET  /api/v1/framework/changes/{pixel_id}/impact
- GET  /api/v1/managers/team/framework-impact
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_scoped_company_id
from app.database import get_db
from app.models import (
    Company,
    Employee,
    EmployeeSkillAssessment,
    FrameworkDraft,
    FrameworkVersionSnapshot,
    JobRole,
    RoleSkillMapping,
    Skill,
    User,
)
from app.services.cascading_recalculation_service import publish_framework
from app.services.framework_diff_engine import get_framework_diff
from app.services.proficiency_records import latest_verified_by_skill

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/framework", tags=["Framework Change Management"])


@router.get("/versions")
def list_framework_versions(
    role_id: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """List published framework versions and immutable snapshot history."""
    scoped_company = get_scoped_company_id(current_user)

    q = select(FrameworkVersionSnapshot)
    if scoped_company:
        q = q.where(FrameworkVersionSnapshot.company_id == scoped_company)
    if role_id:
        q = q.where(FrameworkVersionSnapshot.role_id == role_id)

    snapshots = db.execute(q.order_by(desc(FrameworkVersionSnapshot.published_at))).scalars().all()

    formatted = []
    for s in snapshots:
        role = db.get(JobRole, s.role_id)
        author = db.get(User, s.author_id) if s.author_id else None
        formatted.append({
            "id": s.id,
            "snapshot_uid": s.snapshot_uid,
            "pixel_id": s.pixel_id,
            "role_id": s.role_id,
            "role_title": role.job_title if role else s.role_id,
            "company_id": s.company_id,
            "version": s.version,
            "skills_count": len(s.mappings_json),
            "published_by": author.full_name if author else "System Governance",
            "published_at": s.published_at.isoformat(),
        })

    return {"versions_count": len(formatted), "versions": formatted}


@router.get("/changes")
def list_framework_changes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """List recent framework changes detected across roles in the organisation."""
    scoped_company = get_scoped_company_id(current_user)

    q = select(FrameworkVersionSnapshot).order_by(desc(FrameworkVersionSnapshot.published_at))
    if scoped_company:
        q = q.where(FrameworkVersionSnapshot.company_id == scoped_company)

    snapshots = db.execute(q).scalars().all()
    # Group snapshots by role_id
    by_role: dict[str, list[FrameworkVersionSnapshot]] = {}
    for s in snapshots:
        by_role.setdefault(s.role_id, []).append(s)

    all_changes = []
    for r_id, snaps in by_role.items():
        if len(snaps) >= 2:
            latest, prev = snaps[0], snaps[1]
            lat_skills = {m["skill_id"]: m for m in latest.mappings_json}
            prev_skills = {m["skill_id"]: m for m in prev.mappings_json}

            role_obj = db.get(JobRole, r_id)
            for s_id, m in lat_skills.items():
                s_obj = db.get(Skill, s_id)
                s_name = s_obj.name if s_obj else s_id
                if s_id not in prev_skills:
                    all_changes.append({
                        "role_id": r_id,
                        "role_title": role_obj.job_title if role_obj else r_id,
                        "skill_id": s_id,
                        "skill_name": s_name,
                        "change_type": "New skill added",
                        "new_level": m.get("required_proficiency", 3),
                        "previous_level": None,
                        "version": f"v{latest.version} (from v{prev.version})",
                        "published_at": latest.published_at.isoformat(),
                    })
                elif m.get("required_proficiency") != prev_skills[s_id].get("required_proficiency"):
                    all_changes.append({
                        "role_id": r_id,
                        "role_title": role_obj.job_title if role_obj else r_id,
                        "skill_id": s_id,
                        "skill_name": s_name,
                        "change_type": "Proficiency requirement increased" if m.get("required_proficiency", 0) > prev_skills[s_id].get("required_proficiency", 0) else "Proficiency requirement decreased",
                        "new_level": m.get("required_proficiency"),
                        "previous_level": prev_skills[s_id].get("required_proficiency"),
                        "version": f"v{latest.version} (from v{prev.version})",
                        "published_at": latest.published_at.isoformat(),
                    })

    return {"changes_count": len(all_changes), "changes": all_changes}


@router.post("/versions/{pixel_id}/publish")
def publish_framework_version(
    pixel_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Publish draft framework version, freeze snapshot, and notify impacted employees."""
    if current_user.role not in ("hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(status_code=403, detail="Governance publication requires HR or Platform Administrator privileges.")

    return publish_framework(db, pixel_id=pixel_id, user=current_user)


@router.get("/changes/{pixel_id}/impact")
def get_framework_change_impact(
    pixel_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Analyze workforce impact of a framework change on assigned employees."""
    if current_user.role not in ("hr_admin", "org_admin", "platform_admin", "super_admin", "manager", "dept_head"):
        raise HTTPException(403, "Individual framework impact requires workforce management access")
    diff = get_framework_diff(db, pixel_id=pixel_id, user=current_user)
    role_id = diff.get("role_id")
    if not role_id:
        return {"impact": {"affected_employees_count": 0, "employees": []}}

    employee_query = select(Employee).where(Employee.role_id == role_id)
    company_id = get_scoped_company_id(current_user)
    if company_id:
        employee_query = employee_query.where(Employee.company_id == company_id)
    if current_user.role == "manager":
        employee_query = employee_query.where(Employee.manager_id == current_user.employee_id)
    if current_user.role == "dept_head":
        head = db.get(Employee, current_user.employee_id) if current_user.employee_id else None
        if not head or head.company_id != company_id:
            raise HTTPException(403, "An assigned department is required")
        employee_query = employee_query.where(Employee.department_id == head.department_id)
    employees = db.scalars(employee_query).all()
    emp_impacts = []
    new_skills = diff.get("skills_added", [])
    mod_skills = diff.get("skills_modified", [])

    for emp in employees:
        asmts = db.execute(
            select(EmployeeSkillAssessment).where(
                EmployeeSkillAssessment.employee_id == emp.id,
                EmployeeSkillAssessment.provenance.in_(["Validated", "Manager assessed"]),
            )
        ).scalars().all()
        val_map = {
            skill_id: assessment.assessed_level
            for skill_id, assessment in latest_verified_by_skill(asmts, company_id=emp.company_id).items()
        }

        new_gaps = []
        for ns in new_skills:
            s_id = ns.get("skill_id")
            req = int(ns.get("required_proficiency", 3))
            curr = val_map.get(s_id, 0)
            if curr < req:
                new_gaps.append({"skill_name": ns.get("skill_name"), "gap": req - curr})

        for ms in mod_skills:
            s_id = ms.get("skill_id")
            req = int(ms.get("draft_value") or ms.get("required_proficiency", 3))
            curr = val_map.get(s_id, 0)
            if curr < req:
                new_gaps.append({"skill_name": ms.get("skill_name"), "gap": req - curr})

        if new_gaps:
            emp_impacts.append({
                "employee_id": emp.id,
                "employee_name": emp.full_name,
                "new_gaps_count": len(new_gaps),
                "gaps": new_gaps,
            })

    return {
        "pixel_id": pixel_id,
        "role_id": role_id,
        "affected_employees_count": len(emp_impacts),
        "total_assigned_employees": len(employees),
        "impacted_employees": emp_impacts,
    }


@router.get("/managers/team/framework-impact")
def get_manager_team_framework_impact(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Manager view of how recent framework changes impact direct team members."""
    if current_user.role not in ("manager", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(status_code=403, detail="Managerial permissions required.")

    if current_user.role == "manager" and not current_user.employee_id:
        raise HTTPException(status_code=400, detail="Manager account requires a linked employee profile.")

    scoped_company = get_scoped_company_id(current_user)
    if current_user.role == "manager":
        emp_query = select(Employee).where(Employee.manager_id == current_user.employee_id)
    else:
        emp_query = select(Employee)

    if scoped_company:
        emp_query = emp_query.where(Employee.company_id == scoped_company)

    team_members = db.execute(emp_query).scalars().all()
    roles_represented = set(e.role_id for e in team_members if e.role_id)

    impact_by_role = []
    for r_id in roles_represented:
        role_obj = db.get(JobRole, r_id)
        if not role_obj:
            continue
        team_in_role = [e for e in team_members if e.role_id == r_id]
        impact_by_role.append({
            "role_id": r_id,
            "role_title": role_obj.job_title,
            "team_members_affected": len(team_in_role),
            "team_member_names": [e.full_name for e in team_in_role],
        })

    return {
        "manager_id": current_user.employee_id,
        "impact_summary": impact_by_role,
    }

