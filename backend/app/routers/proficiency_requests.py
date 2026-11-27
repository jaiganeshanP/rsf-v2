"""Demonstrated Project Proficiency Improvement and Manager Approval Workflow (Phase 4).

Provides:
- POST /api/v1/me/proficiency-requests
- GET  /api/v1/me/proficiency-requests
- GET  /api/v1/me/proficiency-requests/{id}
- GET  /api/v1/managers/proficiency-requests
- POST /api/v1/managers/proficiency-requests/{id}/approve
- POST /api/v1/managers/proficiency-requests/{id}/reject
- POST /api/v1/managers/proficiency-requests/{id}/request-evidence
"""

from __future__ import annotations

import logging
import uuid
from datetime import date, datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_permissions_for_role, get_scoped_company_id
from app.database import get_db
from app.models import (
    AssessmentAuditLog,
    Employee,
    EmployeeSkillAssessment,
    EmployeeSkillHistory,
    JobRole,
    ProficiencyChangeRequest,
    RoleSkillMapping,
    Skill,
    User,
    UserNotification,
)
from app.routers.me_skills import _get_current_employee
from app.services.org_portal import get_employee_role_gaps, record_assessment
from app.services.career_mobility_engine import calculate_employee_readiness

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["Proficiency Improvement and Manager Approval"])


# ---------------------------------------------------------------------------
# Request & Response Models
# ---------------------------------------------------------------------------

class CreateProficiencyRequest(BaseModel):
    skill_id: str = Field(..., description="Canonical Skill ID (e.g., S001, S013)")
    requested_level: int = Field(..., ge=1, le=5, description="Requested proficiency level (1-5)")
    project_name: str = Field(..., min_length=3, max_length=255, description="Name of project demonstrating skill")
    project_description: str = Field(..., min_length=10, max_length=5000, description="Description of implementation and responsibilities")
    repository_url: str | None = Field(default=None, max_length=512, description="Optional GitHub / GitLab repository URL")
    supporting_documents: str | None = Field(default=None, max_length=1000, description="Optional links to documentation, tickets or pull requests")
    explanation: str = Field(..., min_length=10, max_length=5000, description="Detailed explanation of how work meets target level descriptors")


class ManagerReviewDecision(BaseModel):
    feedback: str = Field(..., min_length=5, max_length=2000, description="Evaluation feedback against L1-L5 descriptors")


# ---------------------------------------------------------------------------
# Employee Endpoints
# ---------------------------------------------------------------------------

@router.post("/me/proficiency-requests")
def submit_proficiency_request(
    payload: CreateProficiencyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Employee submits project evidence requesting a formal proficiency level increase."""
    emp = _get_current_employee(current_user, db)
    skill_obj = db.get(Skill, payload.skill_id)
    if not skill_obj:
        raise HTTPException(status_code=404, detail=f"Skill '{payload.skill_id}' not found.")

    # Determine current validated level
    latest_asmt = db.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == emp.id,
            EmployeeSkillAssessment.skill_id == payload.skill_id,
            EmployeeSkillAssessment.company_id == emp.company_id,
            EmployeeSkillAssessment.provenance.in_(["Validated", "Manager assessed"]),
        ).order_by(desc(EmployeeSkillAssessment.assessed_on), desc(EmployeeSkillAssessment.id))
    ).scalars().first()

    current_level = latest_asmt.assessed_level if latest_asmt else None

    # Check for existing pending request for this skill
    pending = db.execute(
        select(ProficiencyChangeRequest).where(
            ProficiencyChangeRequest.employee_id == emp.id,
            ProficiencyChangeRequest.skill_id == payload.skill_id,
            ProficiencyChangeRequest.status.in_(["submitted", "under_review", "more_evidence_required"]),
        )
    ).scalars().first()

    if pending:
        raise HTTPException(
            status_code=409,
            detail=f"A proficiency request for skill '{skill_obj.name}' is already pending review (ID: {pending.request_uid}).",
        )

    # Resolve reviewer (manager or HR)
    reviewer_id = None
    if emp.manager_id:
        mgr_user = db.execute(select(User).where(User.employee_id == emp.manager_id)).scalars().first()
        if mgr_user:
            reviewer_id = mgr_user.id

    request_uid = f"REQ-{uuid.uuid4().hex[:10].upper()}"
    new_request = ProficiencyChangeRequest(
        request_uid=request_uid,
        company_id=emp.company_id,
        employee_id=emp.id,
        skill_id=payload.skill_id,
        current_level=current_level,
        requested_level=payload.requested_level,
        project_name=payload.project_name,
        project_description=payload.project_description,
        repository_url=payload.repository_url,
        supporting_documents=payload.supporting_documents,
        explanation=payload.explanation,
        status="submitted",
        assigned_reviewer_id=reviewer_id,
    )
    db.add(new_request)

    # Notify reviewer
    if reviewer_id:
        db.add(UserNotification(
            user_id=reviewer_id,
            tenant_id=emp.company_id,
            category="PROFICIENCY_REQUEST",
            title=f"Proficiency Request: {skill_obj.name} (L{payload.requested_level})",
            message=f"{emp.full_name} submitted project evidence for {skill_obj.name} L{payload.requested_level} on project '{payload.project_name}'.",
            action_url=f"/manager?tab=approvals&request_id={request_uid}",
        ))

    db.commit()
    db.refresh(new_request)

    return {
        "request_uid": new_request.request_uid,
        "skill_id": new_request.skill_id,
        "skill_name": skill_obj.name,
        "current_level": current_level,
        "requested_level": new_request.requested_level,
        "status": new_request.status,
        "created_at": new_request.created_at.isoformat(),
        "message": "Proficiency increase request submitted successfully.",
    }


@router.get("/me/proficiency-requests")
def list_my_proficiency_requests(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """List all proficiency requests submitted by the current employee."""
    emp = _get_current_employee(current_user, db)
    requests = db.execute(
        select(ProficiencyChangeRequest).where(
            ProficiencyChangeRequest.employee_id == emp.id,
            ProficiencyChangeRequest.company_id == emp.company_id,
        ).order_by(desc(ProficiencyChangeRequest.created_at))
    ).scalars().all()

    formatted = []
    for r in requests:
        s = db.get(Skill, r.skill_id)
        reviewer = db.get(User, r.assigned_reviewer_id) if r.assigned_reviewer_id else None
        formatted.append({
            "id": r.id,
            "request_uid": r.request_uid,
            "skill_id": r.skill_id,
            "skill_name": s.name if s else r.skill_id,
            "category": s.category if s else "Technical",
            "current_level": r.current_level,
            "requested_level": r.requested_level,
            "project_name": r.project_name,
            "project_description": r.project_description,
            "repository_url": r.repository_url,
            "supporting_documents": r.supporting_documents,
            "explanation": r.explanation,
            "status": r.status,
            "reviewer_name": reviewer.full_name if reviewer else "Assigned Reviewer",
            "reviewer_feedback": r.reviewer_feedback,
            "decision_at": r.decision_at.isoformat() if r.decision_at else None,
            "created_at": r.created_at.isoformat(),
        })

    return {"requests_count": len(formatted), "requests": formatted}


@router.get("/me/proficiency-requests/{request_uid}")
def get_proficiency_request_detail(
    request_uid: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Retrieve details of a single proficiency request."""
    emp = _get_current_employee(current_user, db)
    r = db.execute(
        select(ProficiencyChangeRequest).where(
            ProficiencyChangeRequest.request_uid == request_uid,
            ProficiencyChangeRequest.company_id == emp.company_id,
        )
    ).scalar_one_or_none()

    if not r:
        raise HTTPException(status_code=404, detail="Proficiency request not found.")

    if current_user.role == "employee" and r.employee_id != emp.id:
        raise HTTPException(status_code=403, detail="Access denied.")

    s = db.get(Skill, r.skill_id)
    reviewer = db.get(User, r.assigned_reviewer_id) if r.assigned_reviewer_id else None

    return {
        "id": r.id,
        "request_uid": r.request_uid,
        "employee_id": r.employee_id,
        "skill_id": r.skill_id,
        "skill_name": s.name if s else r.skill_id,
        "category": s.category if s else "Technical",
        "current_level": r.current_level,
        "requested_level": r.requested_level,
        "project_name": r.project_name,
        "project_description": r.project_description,
        "repository_url": r.repository_url,
        "supporting_documents": r.supporting_documents,
        "explanation": r.explanation,
        "status": r.status,
        "reviewer_name": reviewer.full_name if reviewer else None,
        "reviewer_feedback": r.reviewer_feedback,
        "decision_at": r.decision_at.isoformat() if r.decision_at else None,
        "created_at": r.created_at.isoformat(),
    }


# ---------------------------------------------------------------------------
# Manager Approval Queue Endpoints
# ---------------------------------------------------------------------------

@router.get("/managers/proficiency-requests")
def get_manager_proficiency_queue(
    status_filter: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return pending proficiency increase requests for team members reporting to current manager."""
    if current_user.role not in ("manager", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(status_code=403, detail="Managerial permissions required.")

    scoped_company = get_scoped_company_id(current_user)

    if current_user.role == "manager":
        if not current_user.employee_id:
            raise HTTPException(status_code=400, detail="Manager user requires a linked employee profile.")
        emp_query = select(Employee).where(Employee.manager_id == current_user.employee_id)
    else:
        emp_query = select(Employee)

    if scoped_company:
        emp_query = emp_query.where(Employee.company_id == scoped_company)

    team_members = db.execute(emp_query).scalars().all()
    team_emp_ids = [e.id for e in team_members]
    emp_map = {e.id: e.full_name for e in team_members}

    if not team_emp_ids:
        return {"requests_count": 0, "requests": []}

    req_q = select(ProficiencyChangeRequest).where(
        ProficiencyChangeRequest.employee_id.in_(team_emp_ids),
        # Crucial security rule: Managers CANNOT approve their own requests
        ProficiencyChangeRequest.employee_id != current_user.employee_id,
    )
    if status_filter:
        req_q = req_q.where(ProficiencyChangeRequest.status == status_filter)
    else:
        req_q = req_q.where(ProficiencyChangeRequest.status.in_(["submitted", "under_review", "more_evidence_required"]))

    requests = db.execute(req_q.order_by(desc(ProficiencyChangeRequest.created_at))).scalars().all()

    formatted = []
    for r in requests:
        s = db.get(Skill, r.skill_id)
        formatted.append({
            "id": r.id,
            "request_uid": r.request_uid,
            "employee_id": r.employee_id,
            "employee_name": emp_map.get(r.employee_id, r.employee_id),
            "skill_id": r.skill_id,
            "skill_name": s.name if s else r.skill_id,
            "category": s.category if s else "Technical",
            "current_level": r.current_level,
            "requested_level": r.requested_level,
            "project_name": r.project_name,
            "project_description": r.project_description,
            "repository_url": r.repository_url,
            "supporting_documents": r.supporting_documents,
            "explanation": r.explanation,
            "status": r.status,
            "created_at": r.created_at.isoformat(),
        })

    return {"requests_count": len(formatted), "requests": formatted}


@router.post("/managers/proficiency-requests/{request_uid}/approve")
def approve_proficiency_request(
    request_uid: str,
    payload: ManagerReviewDecision,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Atomic manager approval of a demonstrated proficiency request."""
    if current_user.role not in ("manager", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(status_code=403, detail="Managerial permissions required.")

    req = db.execute(
        select(ProficiencyChangeRequest).where(ProficiencyChangeRequest.request_uid == request_uid)
    ).scalar_one_or_none()

    if not req:
        raise HTTPException(status_code=404, detail="Proficiency request not found.")

    emp = db.get(Employee, req.employee_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found.")

    scoped_company = get_scoped_company_id(current_user)
    if scoped_company and emp.company_id != scoped_company:
        raise HTTPException(status_code=403, detail="Cannot approve requests for another organisation.")

    # Rule: Employees must not approve their own requests
    if current_user.employee_id and current_user.employee_id == req.employee_id:
        raise HTTPException(status_code=403, detail="Employees cannot approve their own proficiency requests.")

    # Rule: Manager can only approve their direct team
    if current_user.role == "manager" and emp.manager_id != current_user.employee_id:
        raise HTTPException(status_code=403, detail="You may only approve requests for your assigned direct reports.")

    # Rule: Prevent duplicate approval
    if req.status == "approved":
        raise HTTPException(status_code=409, detail="Request has already been approved.")

    now = datetime.now(timezone.utc)
    old_level = req.current_level

    # 1. Update request status
    req.status = "approved"
    req.decision_at = now
    req.reviewer_feedback = payload.feedback
    req.assigned_reviewer_id = current_user.id

    # 2. Record new validated assessment
    source_key = f"proj-prof:{req.request_uid}"
    asmt = record_assessment(
        db,
        employee_id=req.employee_id,
        skill_id=req.skill_id,
        assessed_level=req.requested_level,
        provenance="Validated",
        assessed_on=date.today(),
        assessor_name=current_user.full_name or f"Manager {current_user.id}",
        evidence=f"Project demonstration: {req.project_name}. {payload.feedback}",
        source_system="project_proficiency_approval",
        source_key=source_key,
        actor_user_id=current_user.id,
        actor_role=current_user.role,
        actor_company_id=emp.company_id,
        actor_employee_id=current_user.employee_id,
    )

    # 3. Record immutable skill history transition
    history_entry = EmployeeSkillHistory(
        id=f"HIST-{uuid.uuid4().hex[:12].upper()}",
        company_id=emp.company_id,
        employee_id=emp.id,
        skill_id=req.skill_id,
        previous_level=old_level,
        new_level=req.requested_level,
        change_source="manager_approval",
        evidence_id=req.request_uid,
        evidence_summary=f"Project: {req.project_name}. Approver feedback: {payload.feedback}",
        approved_by=current_user.full_name or "Manager",
        effective_at=now,
        created_at=now,
    )
    db.add(history_entry)

    # 4. Audit Log
    db.add(AssessmentAuditLog(
        company_id=emp.company_id,
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        actor_role=current_user.role,
        action="proficiency_request_approved",
        resource_type="proficiency_change_request",
        resource_uid=req.request_uid,
        details_json={
            "employee_id": emp.id,
            "skill_id": req.skill_id,
            "previous_level": old_level,
            "new_level": req.requested_level,
            "project_name": req.project_name,
        },
    ))

    # 5. Notify employee
    emp_user = db.execute(select(User).where(User.employee_id == emp.id)).scalars().first()
    skill_obj = db.get(Skill, req.skill_id)
    skill_title = skill_obj.name if skill_obj else req.skill_id
    if emp_user:
        db.add(UserNotification(
            user_id=emp_user.id,
            tenant_id=emp.company_id,
            category="PROFICIENCY_APPROVED",
            title=f"Proficiency Approved: {skill_title} L{req.requested_level}",
            message=f"Congratulations! Your request for {skill_title} L{req.requested_level} has been approved. Feedback: {payload.feedback}",
            action_url="/me/skills/journey",
        ))

    db.commit()
    db.refresh(req)

    # 6. Recalculate dependent metrics
    new_gaps = get_employee_role_gaps(db, emp.id, emp.role_id) if emp.role_id else {}
    readiness = calculate_employee_readiness(db, emp.id, emp.role_id) if emp.role_id else None

    return {
        "request_uid": req.request_uid,
        "status": "approved",
        "skill_id": req.skill_id,
        "previous_level": old_level,
        "new_validated_level": req.requested_level,
        "effective_at": now.isoformat(),
        "readiness_percent": readiness.share_met_percent if readiness else None,
        "message": f"Successfully approved {emp.full_name}'s proficiency to L{req.requested_level}.",
    }


@router.post("/managers/proficiency-requests/{request_uid}/reject")
def reject_proficiency_request(
    request_uid: str,
    payload: ManagerReviewDecision,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Manager rejects proficiency request with feedback; existing proficiency remains untouched."""
    if current_user.role not in ("manager", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(status_code=403, detail="Managerial permissions required.")

    req = db.execute(
        select(ProficiencyChangeRequest).where(ProficiencyChangeRequest.request_uid == request_uid)
    ).scalar_one_or_none()

    if not req:
        raise HTTPException(status_code=404, detail="Proficiency request not found.")

    emp = db.get(Employee, req.employee_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found.")

    if current_user.employee_id and current_user.employee_id == req.employee_id:
        raise HTTPException(status_code=403, detail="Employees cannot evaluate their own requests.")

    if current_user.role == "manager" and emp.manager_id != current_user.employee_id:
        raise HTTPException(status_code=403, detail="You may only review requests for your direct team.")

    if req.status in ("approved", "rejected"):
        raise HTTPException(status_code=409, detail=f"Request has already been {req.status}.")

    now = datetime.now(timezone.utc)
    req.status = "rejected"
    req.decision_at = now
    req.reviewer_feedback = payload.feedback
    req.assigned_reviewer_id = current_user.id

    # Notify employee
    emp_user = db.execute(select(User).where(User.employee_id == emp.id)).scalars().first()
    skill_obj = db.get(Skill, req.skill_id)
    skill_title = skill_obj.name if skill_obj else req.skill_id
    if emp_user:
        db.add(UserNotification(
            user_id=emp_user.id,
            tenant_id=emp.company_id,
            category="PROFICIENCY_REJECTED",
            title=f"Proficiency Request Update: {skill_title}",
            message=f"Your proficiency request for {skill_title} was not approved at this time. Feedback: {payload.feedback}",
            action_url="/me",
        ))

    db.commit()
    db.refresh(req)

    return {
        "request_uid": req.request_uid,
        "status": "rejected",
        "message": f"Proficiency request rejected with feedback.",
    }


@router.post("/managers/proficiency-requests/{request_uid}/request-evidence")
def request_more_evidence(
    request_uid: str,
    payload: ManagerReviewDecision,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Manager requests additional evidence before deciding on proficiency increase."""
    if current_user.role not in ("manager", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(status_code=403, detail="Managerial permissions required.")

    req = db.execute(
        select(ProficiencyChangeRequest).where(ProficiencyChangeRequest.request_uid == request_uid)
    ).scalar_one_or_none()

    if not req:
        raise HTTPException(status_code=404, detail="Proficiency request not found.")

    emp = db.get(Employee, req.employee_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found.")

    if current_user.employee_id and current_user.employee_id == req.employee_id:
        raise HTTPException(status_code=403, detail="Employees cannot evaluate their own requests.")

    req.status = "more_evidence_required"
    req.reviewer_feedback = payload.feedback
    req.assigned_reviewer_id = current_user.id

    emp_user = db.execute(select(User).where(User.employee_id == emp.id)).scalars().first()
    skill_obj = db.get(Skill, req.skill_id)
    skill_title = skill_obj.name if skill_obj else req.skill_id
    if emp_user:
        db.add(UserNotification(
            user_id=emp_user.id,
            tenant_id=emp.company_id,
            category="MORE_EVIDENCE_REQUIRED",
            title=f"Additional Evidence Required: {skill_title}",
            message=f"Your manager requested additional evidence for {skill_title}. Feedback: {payload.feedback}",
            action_url=f"/me/skills/journey?request_id={req.request_uid}",
        ))

    db.commit()
    db.refresh(req)

    return {
        "request_uid": req.request_uid,
        "status": "more_evidence_required",
        "message": "Additional evidence requested from employee.",
    }
