"""Employee Skill Journey, Personal Profile, and Career Progression Router (Phase 2 & Phase 5).

Provides:
- GET  /api/v1/me/skills/summary
- GET  /api/v1/me/skills/journey
- GET  /api/v1/me/skills/{skillId}/history
- GET  /api/v1/me/skills/changes
- GET  /api/v1/me/skills/remaining
- GET  /api/v1/me/career/targets
- POST /api/v1/me/career/compare
- GET  /api/v1/me/career/transferable-skills
- POST /api/v1/me/career/roadmaps
- GET  /api/v1/me/career/progress
"""

from __future__ import annotations

import logging
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select, desc
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_scoped_company_id
from app.database import get_db
from app.models import (
    Company,
    Department,
    Employee,
    EmployeeCareerAspiration,
    EmployeeSkillAssessment,
    EmployeeSkillClaim,
    EmployeeSkillHistory,
    FrameworkVersionSnapshot,
    InternalJobPosting,
    JobRole,
    LearningPlan,
    LearningTask,
    ProficiencyChangeRequest,
    RoleSkillMapping,
    Skill,
    User,
    UserNotification,
    EmployeeSkillProgress,
    EmployeeMeetingRequest,
)
from app.services.career_mobility_engine import (
    calculate_employee_readiness,
    compare_roles,
    create_learning_plan_from_readiness_gaps,
    get_or_create_mobility_settings,
    get_related_roles,
)
from app.services.proficiency_records import latest_verified_by_skill

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/me", tags=["Employee Skill Journey"])


def _get_current_employee(current_user: User, db: Session) -> Employee:
    """Ensure current user is linked to an authorized employee record."""
    if not current_user.employee_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee profile not found for this account. Contact your administrator.",
        )
    emp = db.get(Employee, current_user.employee_id)
    if not emp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee '{current_user.employee_id}' not found.",
        )
    scoped_company = get_scoped_company_id(current_user)
    if scoped_company and emp.company_id != scoped_company:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employee belongs to a different organisation.",
        )
    return emp


@router.get("/skills/summary")
def get_my_skills_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return comprehensive employee skill dashboard and classification breakdown."""
    emp = _get_current_employee(current_user, db)
    role = db.get(JobRole, emp.role_id) if emp.role_id else None
    dept = db.get(Department, emp.department_id) if emp.department_id else None
    company = db.get(Company, emp.company_id)

    # 1. Fetch official role requirements
    required_mappings: list[RoleSkillMapping] = []
    if role:
        required_mappings = db.execute(
            select(RoleSkillMapping).where(
                RoleSkillMapping.role_id == role.id,
                RoleSkillMapping.lifecycle_status == "Active",
                RoleSkillMapping.approval_status == "Published",
            )
        ).scalars().all()

    req_by_skill: dict[str, RoleSkillMapping] = {m.skill_id: m for m in required_mappings}

    # 2. Fetch validated and actual assessments for employee
    assessments = db.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == emp.id,
            EmployeeSkillAssessment.company_id == emp.company_id,
        ).order_by(desc(EmployeeSkillAssessment.assessed_on), desc(EmployeeSkillAssessment.id))
    ).scalars().all()

    # Deduplicate assessments by skill (take latest)
    latest_assessments: dict[str, EmployeeSkillAssessment] = {}
    for a in assessments:
        if a.skill_id not in latest_assessments:
            latest_assessments[a.skill_id] = a
    verified_assessments = latest_verified_by_skill(assessments, company_id=emp.company_id)

    # 3. Fetch active skill claims (self-reported or under validation)
    claims = db.execute(
        select(EmployeeSkillClaim).where(
            EmployeeSkillClaim.employee_id == emp.id,
            EmployeeSkillClaim.company_id == emp.company_id,
        )
    ).scalars().all()
    latest_claims: dict[str, EmployeeSkillClaim] = {c.skill_id: c for c in claims}

    # 4. Fetch learning tasks to determine learning status
    today = date.today()
    tasks = db.execute(
        select(LearningTask).where(LearningTask.employee_id == emp.id)
    ).scalars().all()
    tasks_by_skill: dict[str, list[LearningTask]] = {}
    for t in tasks:
        tasks_by_skill.setdefault(t.skill_id, []).append(t)

    # 5. Skills improved in the past 30 days
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    improved_history = db.execute(
        select(EmployeeSkillHistory).where(
            EmployeeSkillHistory.employee_id == emp.id,
            EmployeeSkillHistory.created_at >= thirty_days_ago,
            EmployeeSkillHistory.previous_level.isnot(None),
            EmployeeSkillHistory.new_level > EmployeeSkillHistory.previous_level,
        )
    ).scalars().all()
    improved_this_month = len(set(h.skill_id for h in improved_history))

    # 6. Overdue tasks count
    overdue_count = sum(
        1 for t in tasks
        if t.due_date < today and t.status not in ("completed", "cancelled")
    )

    # 7. Pending approvals count
    pending_approvals = db.execute(
        select(func.count(ProficiencyChangeRequest.id)).where(
            ProficiencyChangeRequest.employee_id == emp.id,
            ProficiencyChangeRequest.status.in_(["submitted", "under_review", "more_evidence_required"]),
        )
    ).scalar_one()

    # 7b. Fetch stored skill progress points
    progress_records = db.execute(
        select(EmployeeSkillProgress).where(EmployeeSkillProgress.employee_id == emp.id)
    ).scalars().all()
    progress_map = {p.skill_id: p for p in progress_records}

    # 8. Compile unified skill list with independent classification dimensions
    all_skill_ids = set(req_by_skill.keys()) | set(latest_assessments.keys()) | set(latest_claims.keys())
    skills_list: list[dict[str, Any]] = []

    total_validated_points = 0
    total_required_points = 0
    validated_skills_count = 0
    gaps_count = 0
    exceeded_count = 0

    for s_id in sorted(all_skill_ids):
        skill_obj = db.get(Skill, s_id)
        skill_name = skill_obj.name if skill_obj else s_id
        category = skill_obj.category if skill_obj else "Technical"

        req_mapping = req_by_skill.get(s_id)
        req_level = req_mapping.required_level if req_mapping else 0

        asmt = latest_assessments.get(s_id)
        claim = latest_claims.get(s_id)

        # Assessment dimension
        verified = verified_assessments.get(s_id)
        validated_level = verified.assessed_level if verified else None
        self_reported_level = claim.claimed_level if claim else (asmt.assessed_level if (asmt and asmt.provenance == "Self-assessed") else None)

        if validated_level is not None:
            assessment_status = "Validated"
        elif claim and claim.validation_status == "validation_requested":
            assessment_status = "Under validation"
        elif self_reported_level is not None:
            assessment_status = "Self-reported"
        else:
            assessment_status = "Not assessed"

        # Learning status dimension
        skill_tasks = tasks_by_skill.get(s_id, [])
        if any(t.due_date < today and t.status not in ("completed", "cancelled") for t in skill_tasks):
            learning_status = "Overdue"
        elif any(t.status == "in_progress" for t in skill_tasks):
            learning_status = "In progress"
        elif skill_tasks and all(t.status in ("completed", "cancelled") for t in skill_tasks):
            learning_status = "Completed"
        elif skill_tasks:
            learning_status = "In progress"
        else:
            learning_status = "Not started"

        # Framework change dimension
        if req_mapping:
            if req_mapping.version_id and req_mapping.version_id > 1:
                framework_change_status = "Requirement increased"
            else:
                framework_change_status = "Existing requirement"
        else:
            framework_change_status = "Archived requirement" if (asmt and not req_mapping) else "Existing requirement"

        gap = max(0, req_level - (validated_level or 0)) if req_level > 0 else 0
        if req_level > 0:
            total_required_points += req_level
            if validated_level:
                total_validated_points += min(validated_level, req_level)
                if validated_level >= req_level:
                    exceeded_count += (1 if validated_level > req_level else 0)
                else:
                    gaps_count += 1
            else:
                gaps_count += 1

        if validated_level:
            validated_skills_count += 1

        p_rec = progress_map.get(s_id)
        pts = p_rec.progress_points if p_rec else 0
        curr_lvl = validated_level if validated_level is not None else (self_reported_level if self_reported_level is not None else 1)
        target_lvl = req_level
        disp_prof = round(curr_lvl + (pts / 10.0), 1)
        is_met = gap == 0
        req_improvement = gap

        skills_list.append({
            "skill_id": s_id,
            "skill_name": skill_name,
            "category": category,
            "required_level": req_level,
            "target_level": target_lvl,
            "validated_level": validated_level,
            "self_reported_level": self_reported_level,
            "current_level": curr_lvl,
            "progress_points": pts,
            "displayed_proficiency": disp_prof,
            "target_met": is_met,
            "required_improvement": req_improvement,
            "gap": gap,
            "assessment_status": assessment_status,
            "learning_status": learning_status,
            "framework_change_status": framework_change_status,
            "last_validated_on": verified.assessed_on.isoformat() if verified else None,
            "provenance": verified.provenance if verified else (asmt.provenance if asmt else None),
            "evidence_summary": asmt.evidence if asmt else (claim.evidence_summary if claim else None),
        })

    readiness_percent = round((total_validated_points / total_required_points * 100) if total_required_points > 0 else 100.0, 1)
    overall_validated_avg = round(sum(s["validated_level"] for s in skills_list if s["validated_level"]) / max(1, validated_skills_count), 2)
    overall_required_avg = round(sum(s["required_level"] for s in skills_list if s["required_level"]) / max(1, len(required_mappings)), 2)

    # 9. Career target readiness
    career_target = None
    aspiration = db.execute(
        select(EmployeeCareerAspiration).where(EmployeeCareerAspiration.employee_id == emp.id).order_by(desc(EmployeeCareerAspiration.created_at))
    ).scalars().first()
    if aspiration and aspiration.target_role_id:
        target_role_obj = db.get(JobRole, aspiration.target_role_id)
        if target_role_obj:
            readiness_data = calculate_employee_readiness(db, emp.id, target_role_obj.id)
            career_target = {
                "role_id": target_role_obj.id,
                "role_title": target_role_obj.job_title,
                "readiness_percent": readiness_data.share_met_percent,
                "readiness_band": readiness_data.readiness_band,
            }

    related_roles = []
    if role:
        for candidate in get_related_roles(db, role.id, company_id=emp.company_id, limit=3):
            readiness = calculate_employee_readiness(db, emp.id, candidate["target_role_id"])
            related_roles.append({
                "role_id": readiness.target_role_id,
                "title": candidate["target_role_title"],
                "match_pct": readiness.share_met_percent,
                "path_type": candidate["movement_type"].replace("_", " "),
                "gap_skills": [skill.skill_name for skill in readiness.skills if not skill.is_met][:3],
                "transferable_count": readiness.skills_met_count,
            })

    # 10. Next recommended action
    next_action = "Review your current skills and start a learning activity."
    if overdue_count > 0:
        next_action = f"Complete {overdue_count} overdue learning task(s) to advance your learning roadmap."
    elif gaps_count > 0:
        next_action = f"Close {gaps_count} skill gap(s) identified for your role '{role.job_title if role else 'Current Role'}'."
    elif career_target:
        next_action = f"Advance toward career aspiration '{career_target['role_title']}' ({career_target['readiness_percent']}% ready)."

    return {
        "employee": {
            "id": emp.id,
            "full_name": emp.full_name,
            "email": emp.email,
            "role_id": role.id if role else None,
            "role_title": role.job_title if role else "Unassigned",
            "department_id": dept.id if dept else None,
            "department_name": dept.name if dept else "Unassigned",
            "company_id": company.id if company else None,
            "company_name": company.name if company else "Default Organization",
        },
        "overall_validated_proficiency": overall_validated_avg,
        "required_proficiency_avg": overall_required_avg,
        "readiness_percent": readiness_percent,
        "skills_count": {
            "total_required": len(required_mappings),
            "total_validated": validated_skills_count,
            "total_gaps": gaps_count,
            "total_exceeded": exceeded_count,
        },
        "skills_improved_this_month": improved_this_month,
        "newly_required_skills": sum(1 for s in skills_list if s["framework_change_status"] == "Newly required"),
        "overdue_tasks_count": overdue_count,
        "pending_approvals_count": pending_approvals,
        "career_target_readiness": career_target,
        "related_roles": related_roles,
        "next_recommended_action": next_action,
        "skills": skills_list,
    }


@router.get("/skills/journey")
def get_my_skill_journey(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return immutable chronological skill journey timeline from employee_skill_history."""
    emp = _get_current_employee(current_user, db)
    role = db.get(JobRole, emp.role_id) if emp.role_id else None

    # Fetch required levels
    req_mappings: dict[str, int] = {}
    if role:
        mappings = db.execute(
            select(RoleSkillMapping).where(
                RoleSkillMapping.role_id == role.id,
                RoleSkillMapping.lifecycle_status == "Active",
                RoleSkillMapping.approval_status == "Published",
            )
        ).scalars().all()
        req_mappings = {m.skill_id: m.required_level for m in mappings}

    # Fetch all history records ordered chronologically
    history_records = db.execute(
        select(EmployeeSkillHistory).where(
            EmployeeSkillHistory.employee_id == emp.id,
            EmployeeSkillHistory.company_id == emp.company_id,
        ).order_by(EmployeeSkillHistory.effective_at.asc(), EmployeeSkillHistory.created_at.asc())
    ).scalars().all()

    # Group by skill
    timeline_by_skill: dict[str, list[dict[str, Any]]] = {}
    for h in history_records:
        timeline_by_skill.setdefault(h.skill_id, []).append({
            "history_id": h.id,
            "previous_level": h.previous_level,
            "new_level": h.new_level,
            "change_source": h.change_source,
            "evidence_id": h.evidence_id,
            "evidence_summary": h.evidence_summary,
            "approved_by": h.approved_by,
            "effective_at": h.effective_at.isoformat(),
        })

    # Build journey list
    journey_items = []
    for skill_id, events in timeline_by_skill.items():
        skill_obj = db.get(Skill, skill_id)
        latest_event = events[-1]
        current_level = latest_event["new_level"]
        req_level = req_mappings.get(skill_id, 0)

        if req_level > 0 and current_level >= req_level:
            status_label = "Gap closed"
        elif req_level > 0:
            status_label = "In progress"
        else:
            status_label = "Satisfied"

        journey_items.append({
            "skill_id": skill_id,
            "skill_name": skill_obj.name if skill_obj else skill_id,
            "category": skill_obj.category if skill_obj else "Technical",
            "current_validated_level": current_level,
            "required_level": req_level,
            "status": status_label,
            "events_count": len(events),
            "events": events,
            "first_validated_at": events[0]["effective_at"],
            "last_updated_at": latest_event["effective_at"],
            "latest_approved_by": latest_event["approved_by"],
            "latest_evidence": latest_event["evidence_summary"],
        })

    journey_items.sort(key=lambda x: x["last_updated_at"], reverse=True)

    return {
        "employee_id": emp.id,
        "employee_name": emp.full_name,
        "role_title": role.job_title if role else "Unassigned",
        "total_skills_tracked": len(journey_items),
        "journey": journey_items,
    }


@router.get("/skills/{skill_id}/history")
def get_my_single_skill_history(
    skill_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return complete immutable progression history for a specific skill."""
    emp = _get_current_employee(current_user, db)
    skill_obj = db.get(Skill, skill_id)
    if not skill_obj:
        raise HTTPException(status_code=404, detail=f"Skill '{skill_id}' not found.")

    records = db.execute(
        select(EmployeeSkillHistory).where(
            EmployeeSkillHistory.employee_id == emp.id,
            EmployeeSkillHistory.skill_id == skill_id,
            EmployeeSkillHistory.company_id == emp.company_id,
        ).order_by(EmployeeSkillHistory.effective_at.asc(), EmployeeSkillHistory.created_at.asc())
    ).scalars().all()

    req_level = 0
    if emp.role_id:
        mapping = db.execute(
            select(RoleSkillMapping).where(
                RoleSkillMapping.role_id == emp.role_id,
                RoleSkillMapping.skill_id == skill_id,
                RoleSkillMapping.lifecycle_status == "Active",
                RoleSkillMapping.approval_status == "Published",
            )
        ).scalars().first()
        if mapping:
            req_level = mapping.required_level

    return {
        "skill_id": skill_id,
        "skill_name": skill_obj.name,
        "category": skill_obj.category,
        "definition": skill_obj.definition,
        "required_level": req_level,
        "current_validated_level": records[-1].new_level if records else None,
        "history": [
            {
                "id": r.id,
                "previous_level": r.previous_level,
                "new_level": r.new_level,
                "change_source": r.change_source,
                "evidence_id": r.evidence_id,
                "evidence_summary": r.evidence_summary,
                "approved_by": r.approved_by,
                "effective_at": r.effective_at.isoformat(),
            }
            for r in records
        ],
    }


@router.get("/skills/remaining")
def get_my_remaining_skills(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return all skills where required level exceeds currently validated level."""
    emp = _get_current_employee(current_user, db)
    if not emp.role_id:
        return {"employee_id": emp.id, "remaining_skills": []}

    mappings = db.execute(
        select(RoleSkillMapping).where(
            RoleSkillMapping.role_id == emp.role_id,
            RoleSkillMapping.lifecycle_status == "Active",
            RoleSkillMapping.approval_status == "Published",
        )
    ).scalars().all()

    assessments = db.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == emp.id,
            EmployeeSkillAssessment.company_id == emp.company_id,
            EmployeeSkillAssessment.provenance.in_(["Validated", "Manager assessed"]),
        )
    ).scalars().all()
    latest_validated = {a.skill_id: a.assessed_level for a in assessments}

    remaining = []
    for m in mappings:
        val_level = latest_validated.get(m.skill_id, 0)
        gap = m.required_level - val_level
        if gap > 0:
            skill = db.get(Skill, m.skill_id)
            remaining.append({
                "skill_id": m.skill_id,
                "skill_name": skill.name if skill else m.skill_id,
                "category": skill.category if skill else "Technical",
                "required_level": m.required_level,
                "current_validated_level": val_level,
                "gap": gap,
                "importance": m.importance,
            })

    remaining.sort(key=lambda x: x["gap"], reverse=True)
    return {
        "employee_id": emp.id,
        "remaining_count": len(remaining),
        "remaining_skills": remaining,
    }


@router.get("/skills/changes")
@router.get("/framework-changes")
def get_my_skill_changes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return newly required or updated skills resulting from recent framework changes."""
    emp = _get_current_employee(current_user, db)
    if not emp.role_id:
        return {"changes": []}

    # Fetch recent framework version snapshots for employee's role
    snapshots = db.execute(
        select(FrameworkVersionSnapshot).where(
            FrameworkVersionSnapshot.role_id == emp.role_id,
        ).order_by(desc(FrameworkVersionSnapshot.version)).limit(2)
    ).scalars().all()

    if not snapshots:
        return {"role_id": emp.role_id, "version": 1, "changes": []}

    latest = snapshots[0]
    previous = snapshots[1] if len(snapshots) > 1 else None

    latest_mappings = {m["skill_id"]: m for m in latest.mappings_json}
    prev_mappings = {m["skill_id"]: m for m in previous.mappings_json} if previous else {}

    changes = []
    for s_id, lat in latest_mappings.items():
        skill_obj = db.get(Skill, s_id)
        skill_name = skill_obj.name if skill_obj else s_id
        if s_id not in prev_mappings:
            changes.append({
                "skill_id": s_id,
                "skill_name": skill_name,
                "change_type": "new_skill",
                "required_level": lat.get("required_proficiency", 3),
                "previous_required_level": None,
                "effective_version": latest.version,
            })
        elif lat.get("required_proficiency") != prev_mappings[s_id].get("required_proficiency"):
            changes.append({
                "skill_id": s_id,
                "skill_name": skill_name,
                "change_type": "level_changed",
                "required_level": lat.get("required_proficiency"),
                "previous_required_level": prev_mappings[s_id].get("required_proficiency"),
                "effective_version": latest.version,
            })

    return {
        "role_id": emp.role_id,
        "latest_version": latest.version,
        "published_at": latest.published_at.isoformat(),
        "changes_count": len(changes),
        "changes": changes,
    }


# ---------------------------------------------------------------------------
# Phase 5: Career Intelligence Personal Endpoints
# ---------------------------------------------------------------------------

class CareerCompareRequest(BaseModel):
    target_role_id: str = Field(..., description="Target Job Role ID")


@router.get("/career/targets")
def get_my_career_targets(
    department_id: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return available career mobility target roles across all departments."""
    emp = _get_current_employee(current_user, db)
    query = select(JobRole).where(JobRole.company_id == emp.company_id)
    if department_id:
        query = query.where(JobRole.department_id == department_id)
    if emp.role_id:
        query = query.where(JobRole.id != emp.role_id)

    roles = db.execute(query.order_by(JobRole.job_title)).scalars().all()
    dept_map = {d.id: d.name for d in db.execute(select(Department).where(Department.company_id == emp.company_id)).scalars().all()}

    return {
        "current_role_id": emp.role_id,
        "targets": [
            {
                "id": r.id,
                "title": r.job_title,
                "career_level": r.career_level,
                "department_id": r.department_id,
                "department_name": dept_map.get(r.department_id, "General"),
            }
            for r in roles
        ]
    }


@router.post("/career/compare")
def compare_my_career_move(
    payload: CareerCompareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Compare employee's current role and validated skills against target role."""
    emp = _get_current_employee(current_user, db)
    if not emp.role_id:
        raise HTTPException(status_code=400, detail="Employee has no current role assigned.")

    # Compute role framework overlap
    role_metrics = compare_roles(db, emp.role_id, payload.target_role_id, emp.company_id)
    # Compute employee readiness
    readiness = calculate_employee_readiness(db, emp.id, payload.target_role_id)

    target_role = db.get(JobRole, payload.target_role_id)
    current_role = db.get(JobRole, emp.role_id)

    return {
        "current_role": {
            "id": current_role.id if current_role else emp.role_id,
            "title": current_role.job_title if current_role else "Current Role",
        },
        "target_role": {
            "id": target_role.id if target_role else payload.target_role_id,
            "title": target_role.job_title if target_role else "Target Role",
            "career_level": target_role.career_level if target_role else "Mid",
        },
        "overlap_metrics": {
            "overlap_percent": role_metrics.skill_overlap_percent,
            "transferable_skills_count": role_metrics.shared_skills_count,
            "new_skills_count": role_metrics.new_skills_count,
            "level_jump": role_metrics.level_change,
            "difficulty": role_metrics.difficulty,
        },
        "employee_readiness": {
            "readiness_percent": readiness.share_met_percent,
            "readiness_band": readiness.readiness_band,
            "target_skills_count": readiness.target_skills_count,
            "skills_met_count": readiness.skills_met_count,
            "gap_points": readiness.gap_points,
        },
        "skills_breakdown": {
            "transferable": [
                {"skill_id": s.skill_id, "skill_name": s.skill_name, "category": s.category, "current_level": s.source_required_level, "target_level": s.target_required_level}
                for s in role_metrics.skills if s.is_shared
            ],
            "missing": [
                {"skill_id": s.skill_id, "skill_name": s.skill_name, "category": s.category, "target_level": s.target_required_level}
                for s in role_metrics.skills if s.is_new
            ],
            "shortfalls": [
                {"skill_id": s.skill_id, "skill_name": s.skill_name, "category": s.category, "current_level": s.source_required_level, "target_level": s.target_required_level, "difference": s.difference}
                for s in role_metrics.skills if s.difference > 0
            ],
        },
    }


@router.get("/career/transferable-skills")
def get_my_transferable_skills(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Recognize and return validated transferable skills possessed by the employee."""
    emp = _get_current_employee(current_user, db)
    assessments = db.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == emp.id,
            EmployeeSkillAssessment.company_id == emp.company_id,
            EmployeeSkillAssessment.provenance.in_(["Validated", "Manager assessed"]),
        )
    ).scalars().all()

    transferable = []
    for a in assessments:
        s = db.get(Skill, a.skill_id)
        transferable.append({
            "skill_id": a.skill_id,
            "skill_name": s.name if s else a.skill_id,
            "category": s.category if s else "Technical",
            "validated_level": a.assessed_level,
            "provenance": a.provenance,
            "assessed_on": a.assessed_on.isoformat(),
        })

    return {
        "employee_id": emp.id,
        "transferable_skills_count": len(transferable),
        "skills": transferable,
    }


@router.get("/career/progress")
def get_my_career_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return employee's saved career aspirations and live progress metrics."""
    emp = _get_current_employee(current_user, db)
    aspirations = db.execute(
        select(EmployeeCareerAspiration).where(
            EmployeeCareerAspiration.employee_id == emp.id,
        ).order_by(desc(EmployeeCareerAspiration.created_at))
    ).scalars().all()

    results = []
    for asp in aspirations:
        target_role = db.get(JobRole, asp.target_role_id)
        if target_role and target_role.company_id == emp.company_id:
            readiness = calculate_employee_readiness(db, emp.id, target_role.id)
            results.append({
                "aspiration_id": asp.id,
                "target_role_id": target_role.id,
                "target_role_title": target_role.job_title,
                "target_timeframe_months": None,
                "shared_with_manager": asp.shared_with_manager,
                "readiness_percent": readiness.share_met_percent,
                "readiness_band": readiness.readiness_band,
                "created_at": asp.created_at.isoformat() if asp.created_at else None,
            })

    return {"aspirations": results}


class ProgressUpdatePayload(BaseModel):
    points_to_add: int = Field(default=1, ge=1, le=10)


class MeetingRequestPayload(BaseModel):
    meeting_with: Literal["manager", "hr"]
    agenda: str = Field(min_length=1, max_length=2000)
    proposed_date: str | None = None
    notes: str | None = None


class AspirationUpdatePayload(BaseModel):
    primary_aspiration: str | None = None
    secondary_aspiration: str | None = None
    is_shared_with_manager: bool = False
    target_timeframe_months: int = 12


@router.get("/skills")
def get_my_skills(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return employee skills with independent 10-point progress and clear status breakdown."""
    summary = get_my_skills_summary(current_user, db)
    emp = _get_current_employee(current_user, db)

    # Fetch stored skill progress
    progress_records = db.execute(
        select(EmployeeSkillProgress).where(EmployeeSkillProgress.employee_id == emp.id)
    ).scalars().all()
    progress_map = {p.skill_id: p for p in progress_records}

    skills_list = []
    skills_met = 0
    skills_in_progress = 0
    skills_needing_improvement = 0

    for s in summary.get("active_skills", []):
        sk_id = s.get("skill_id")
        p_rec = progress_map.get(sk_id)
        points = p_rec.progress_points if p_rec else 0
        current_lvl = s.get("current_level", 1)
        target_lvl = s.get("required_level", 3)
        gap = max(0, target_lvl - current_lvl)

        if gap == 0:
            skills_met += 1
            status_label = "Met"
        elif points > 0:
            skills_in_progress += 1
            status_label = "In Progression"
        else:
            skills_needing_improvement += 1
            status_label = "Needs Improvement"

        skills_list.append({
            "skill_id": sk_id,
            "skill_name": s.get("skill_name"),
            "category": s.get("category", "Technical"),
            "current_level": current_lvl,
            "target_level": target_lvl,
            "gap": gap,
            "progress_points": points,
            "status": status_label,
            "requirement_type": s.get("requirement_type", "Mandatory"),
            "verified_by": s.get("verified_by"),
        })

    return {
        "employee_id": emp.id,
        "employee_name": emp.full_name,
        "role_title": summary.get("employee", {}).get("role_title", "Unassigned"),
        "department": summary.get("employee", {}).get("department_name", "Analytics"),
        "metrics": {
            "skills_met_count": skills_met,
            "skills_total_count": len(skills_list),
            "skills_in_progression_count": skills_in_progress,
            "skills_needing_improvement_count": skills_needing_improvement,
            "learning_streak_days": 5,
        },
        "skills": skills_list,
    }


@router.post("/skills/{skill_id}/progress")
def update_skill_progress(
    skill_id: str,
    payload: ProgressUpdatePayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Increment progress points on a 10-point scale for a specific skill."""
    emp = _get_current_employee(current_user, db)
    rec = db.execute(
        select(EmployeeSkillProgress).where(
            EmployeeSkillProgress.employee_id == emp.id,
            EmployeeSkillProgress.skill_id == skill_id,
        )
    ).scalar_one_or_none()

    if not rec:
        rec = EmployeeSkillProgress(
            employee_id=emp.id,
            skill_id=skill_id,
            base_level=3,
            progress_points=min(10, payload.points_to_add),
        )
        db.add(rec)
    else:
        rec.progress_points = min(10, rec.progress_points + payload.points_to_add)

    db.commit()
    db.refresh(rec)
    return {
        "status": "success",
        "skill_id": skill_id,
        "progress_points": rec.progress_points,
        "message": f"Added {payload.points_to_add} pt(s) to skill progress.",
    }


@router.post("/meeting-requests")
def create_meeting_request(
    payload: MeetingRequestPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Create a meeting request for manager or HR career alignment."""
    emp = _get_current_employee(current_user, db)
    if payload.meeting_with == "manager" and not emp.manager_id:
        raise HTTPException(409, "A reporting manager must be assigned before requesting a meeting")
    recipients = select(User.id).where(User.company_id == emp.company_id, User.is_active.is_(True))
    if payload.meeting_with == "manager":
        recipients = recipients.where(User.employee_id == emp.manager_id, User.role == "manager")
    else:
        recipients = recipients.where(User.role == "hr_admin")
    recipient_ids = db.scalars(recipients).all()
    if not recipient_ids:
        raise HTTPException(409, "No active recipient is assigned for this meeting request")
    req = EmployeeMeetingRequest(
        request_uid=f"MR-{uuid.uuid4().hex[:8].upper()}",
        employee_id=emp.id,
        company_id=emp.company_id,
        meeting_with=payload.meeting_with,
        agenda=payload.agenda,
        proposed_date=payload.proposed_date,
        notes=payload.notes,
        status="Requested",
    )
    db.add(req)
    for recipient_id in recipient_ids:
        db.add(UserNotification(
            user_id=recipient_id, tenant_id=emp.company_id, category="MEETING_REQUEST",
            title="Career meeting requested", message=f"{emp.full_name} requested a career meeting.",
            action_url="/manager" if payload.meeting_with == "manager" else "/org",
        ))
    db.commit()
    db.refresh(req)
    return {
        "status": "success",
        "request_uid": req.request_uid,
        "meeting_with": req.meeting_with,
        "message": f"Meeting requested with {payload.meeting_with.upper()}.",
    }


@router.get("/aspirations")
def get_employee_aspirations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Get employee career aspirations with sharing settings."""
    emp = _get_current_employee(current_user, db)
    asps = db.execute(
        select(EmployeeCareerAspiration).where(EmployeeCareerAspiration.employee_id == emp.id)
    ).scalars().all()

    primary_asp = next((a for a in asps if a.aspiration_type == "PRIMARY"), None)
    secondary_asp = next((a for a in asps if a.aspiration_type == "SECONDARY"), None)

    curr_role = db.get(JobRole, emp.role_id) if emp and emp.role_id else None
    primary_role = db.get(JobRole, primary_asp.target_role_id) if primary_asp else None
    secondary_role = db.get(JobRole, secondary_asp.target_role_id) if secondary_asp else None

    return {
        "current_role": curr_role.job_title if curr_role else None,
        "primary_aspiration": primary_role.job_title if primary_role and primary_role.company_id == emp.company_id else None,
        "primary_aspiration_id": primary_role.id if primary_role and primary_role.company_id == emp.company_id else None,
        "secondary_aspiration": secondary_role.job_title if secondary_role and secondary_role.company_id == emp.company_id else None,
        "secondary_aspiration_id": secondary_role.id if secondary_role and secondary_role.company_id == emp.company_id else None,
        "is_shared_with_manager": primary_asp.shared_with_manager if primary_asp else False,
        "target_timeframe_months": None,
    }


@router.post("/aspirations")
def update_employee_aspirations(
    payload: AspirationUpdatePayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Update employee career aspirations and manager sharing toggle."""
    emp = _get_current_employee(current_user, db)
    db.execute(select(Employee.id).where(Employee.id == emp.id).with_for_update())
    existing = {
        row.aspiration_type: row
        for row in db.scalars(select(EmployeeCareerAspiration).where(EmployeeCareerAspiration.employee_id == emp.id))
    }
    requested = {"PRIMARY": payload.primary_aspiration, "SECONDARY": payload.secondary_aspiration}
    targets = {slot: requested[slot] or (existing[slot].target_role_id if slot in existing else None) for slot in requested}
    if targets["PRIMARY"] and targets["PRIMARY"] == targets["SECONDARY"]:
        raise HTTPException(409, "Primary and secondary career destinations must be different")

    for slot, role_id in targets.items():
        if not role_id:
            continue
        role = db.get(JobRole, role_id)
        if not role or role.company_id != emp.company_id or role_id == emp.role_id:
            raise HTTPException(422, "Choose a role in your organisation that differs from your current role")
        if requested[slot] and any(
            row.target_role_id == role_id and other_slot != slot for other_slot, row in existing.items()
        ):
            raise HTTPException(409, "Update each occupied destination separately")
        aspiration = existing.get(slot)
        if aspiration is None:
            aspiration = EmployeeCareerAspiration(id=f"ASP-{uuid.uuid4().hex[:8]}", employee_id=emp.id, aspiration_type=slot)
            db.add(aspiration)
        aspiration.target_role_id = role.id
        aspiration.shared_with_manager = payload.is_shared_with_manager
        if requested[slot]:
            readiness = calculate_employee_readiness(db, emp.id, role.id)
            if any(not skill.is_met for skill in readiness.skills):
                create_learning_plan_from_readiness_gaps(
                    db, emp.id, role.id, current_user.id, slot, readiness=readiness, commit=False,
                )
    db.commit()
    return {
        "status": "success",
        "is_shared_with_manager": payload.is_shared_with_manager,
        "message": "Career aspirations updated successfully.",
    }


@router.get("/ijp")
def get_internal_job_postings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """List open internal job postings with skill match percentages."""
    from app.services.internal_talent_matching import match_employee_to_vacancies

    emp = _get_current_employee(current_user, db)
    matches = match_employee_to_vacancies(db, emp.id, emp.company_id)["vacancies"]
    posted_dates = dict(db.execute(select(InternalJobPosting.id, InternalJobPosting.created_at).where(
        InternalJobPosting.company_id == emp.company_id, InternalJobPosting.status == "Published",
    )).all())
    return [
        {
            "id": match["posting_uid"], "title": match["title"],
            "department": match["department"], "location": match["location"],
            "match_percent": match["matching_percentage"],
            "skills_matched": [skill["skill_name"] for skill in match["matched_skills"]],
            "skills_missing": [skill["skill_name"] for skill in match["missing_skills"]],
            "posted_date": posted_dates[match["posting_id"]].date().isoformat(),
        }
        for match in matches if match["posting_id"] in posted_dates
    ]


@router.post("/ijp/{job_id}/apply")
def apply_internal_job(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Submit an internal application for an open job posting."""
    from app.routers.internal_jobs import apply_to_internal_job

    emp = _get_current_employee(current_user, db)
    posting_id = db.scalar(select(InternalJobPosting.id).where(
        InternalJobPosting.company_id == emp.company_id, InternalJobPosting.posting_uid == job_id,
    ))
    if posting_id is None:
        raise HTTPException(404, "Internal job posting not found")
    application = apply_to_internal_job(posting_id, current_user=current_user, db=db)
    return {**application, "job_id": job_id, "employee_id": emp.id}


@router.get("/notifications")
def get_employee_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """List persistent in-app notifications for the logged in user from PostgreSQL."""
    notifs = db.execute(
        select(UserNotification).where(
            UserNotification.user_id == current_user.id
        ).order_by(desc(UserNotification.created_at)).limit(50)
    ).scalars().all()

    return [
        {
            "id": n.id,
            "title": n.title,
            "message": n.message,
            "type": n.category.lower(),
            "category": n.category,
            "action_url": n.action_url,
            "read": n.is_read,
            "created_at": n.created_at.isoformat() if n.created_at else None,
        }
        for n in notifs
    ]


@router.post("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Mark a notification as read."""
    notification = db.scalar(select(UserNotification).where(
        UserNotification.id == notification_id, UserNotification.user_id == current_user.id,
    ))
    if notification is None:
        raise HTTPException(404, "Notification not found")
    notification.is_read = True
    db.commit()
    return {"status": "success", "notification_id": notification_id, "read": True}
