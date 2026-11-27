"""Assessment Management Router (v0.5.0)

Provides REST endpoints for:
- Assessment definitions, skills mapping, and questions.
- Scheduling and timezone-aware sessions.
- Assignment to employees and learner assignments list.
- Assessment attempt lifecycle (start, fetch, submit).
- Evaluation (auto-graded and manager rubric review).
- Pending evaluation queues for managers.
- Audit logs for compliance and transparency.
"""
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import AssessmentAuditLog, User
from app.schemas import (
    AssessmentAssignmentCreate,
    AssessmentAssignmentOut,
    AssessmentAttemptDetailOut,
    AssessmentAttemptOut,
    AssessmentAttemptSubmit,
    AssessmentAuditLogOut,
    AssessmentCreate,
    AssessmentDetailOut,
    AssessmentEvaluationRequest,
    AssessmentOut,
    AssessmentScheduleCreate,
    AssessmentScheduleOut,
)
from app.services import assessment_engine as svc


router = APIRouter(prefix="/api/v1/assessments", tags=["assessment-management"])


@router.post("", response_model=AssessmentOut, status_code=status.HTTP_201_CREATED)
def api_create_assessment(
    payload: AssessmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    asm = svc.create_assessment(db, payload, current_user)
    # Re-fetch formatted detail
    return svc.get_assessment_detail(db, asm.id, current_user, for_admin=True)


@router.get("", response_model=list[AssessmentOut])
def api_list_assessments(
    role_id: str | None = Query(default=None),
    status_filter: str = Query(default="active"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return svc.list_assessments(
        db,
        current_user,
        role_id=role_id,
        status_filter=status_filter,
        limit=limit,
        offset=offset,
    )


@router.get("/my-assignments", response_model=list[AssessmentAssignmentOut])
def api_list_my_assignments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return svc.list_learner_assignments(db, current_user)


@router.get("/evaluations/pending")
def api_list_pending_evaluations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return svc.list_pending_evaluations(db, current_user)


@router.get("/schedules", response_model=list[AssessmentScheduleOut])
def api_list_schedules(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return svc.list_schedules(db, current_user, limit=limit, offset=offset)


@router.post("/schedules", response_model=AssessmentScheduleOut, status_code=status.HTTP_201_CREATED)
def api_create_schedule(
    payload: AssessmentScheduleCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sched = svc.create_schedule(db, payload, current_user)
    return {
        "id": sched.id,
        "schedule_uid": sched.schedule_uid,
        "company_id": sched.company_id,
        "assessment_id": sched.assessment_id,
        "assessment_title": sched.assessment.title if sched.assessment else None,
        "title": sched.title,
        "start_time": sched.start_time,
        "end_time": sched.end_time,
        "timezone": sched.timezone,
        "is_proctored": sched.is_proctored,
        "instructions": sched.instructions,
        "assigned_count": len(sched.assignments),
        "created_at": sched.created_at,
    }


@router.post("/assignments", response_model=list[AssessmentAssignmentOut], status_code=status.HTTP_201_CREATED)
def api_assign_assessment(
    payload: AssessmentAssignmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    assignments = svc.assign_assessment(db, payload, current_user)
    try:
        from app.services.email.workflows import send_assessment_notification_email
        from app.models import Employee
        for asg in assignments:
            emp = db.get(Employee, asg.employee_id)
            if emp and emp.email:
                send_assessment_notification_email(
                    db,
                    recipient_email=emp.email,
                    recipient_name=emp.full_name or "Colleague",
                    title=f"New Assessment Assigned: {asg.assessment.title if asg.assessment else 'Skill Assessment'}",
                    action_url="/assessments",
                )
    except Exception as exc:
        import logging
        logging.getLogger("app.assessments").warning("Could not dispatch assessment assignment email: %s", exc)
    results = []
    for a in assignments:
        asm = a.assessment
        results.append({
            "id": a.id,
            "assignment_uid": a.assignment_uid,
            "company_id": a.company_id,
            "assessment_id": a.assessment_id,
            "assessment_title": asm.title,
            "assessment_uid": asm.assessment_uid,
            "assessment_type": asm.assessment_type,
            "time_limit_minutes": asm.time_limit_minutes,
            "passing_score_percent": float(asm.passing_score_percent),
            "schedule_id": a.schedule_id,
            "schedule_title": a.schedule.title if a.schedule else None,
            "employee_id": a.employee_id,
            "employee_name": a.employee.full_name if a.employee else None,
            "due_date": a.due_date,
            "status": a.status,
            "attempt_count": len(a.attempts),
            "max_attempts": asm.max_attempts,
            "best_score": None,
            "latest_attempt_status": None,
            "created_at": a.created_at,
        })
    return results


@router.post("/{assessment_id}/start", response_model=AssessmentAttemptOut)
def api_start_attempt(
    assessment_id: int,
    assignment_id: int | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    att = svc.start_assessment_attempt(db, assessment_id, current_user, assignment_id=assignment_id)
    asm = att.assessment
    emp = att.employee
    return {
        "id": att.id,
        "attempt_uid": att.attempt_uid,
        "company_id": att.company_id,
        "assessment_id": att.assessment_id,
        "assessment_title": asm.title,
        "assignment_id": att.assignment_id,
        "employee_id": att.employee_id,
        "employee_name": emp.full_name if emp else None,
        "attempt_number": att.attempt_number,
        "status": att.status,
        "started_at": att.started_at,
        "expires_at": att.expires_at,
        "submitted_at": att.submitted_at,
        "score_percent": float(att.score_percent) if att.score_percent is not None else None,
        "points_earned": float(att.points_earned) if att.points_earned is not None else None,
        "points_possible": float(att.points_possible) if att.points_possible is not None else None,
        "passed": att.passed,
        "evaluator_feedback": att.evaluator_feedback,
        "evaluated_at": att.evaluated_at,
        "verified_assessment_id": att.verified_assessment_id,
        "created_at": att.created_at,
    }


@router.get("/attempts/{attempt_uid}", response_model=AssessmentAttemptDetailOut)
def api_get_attempt_detail(
    attempt_uid: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return svc.get_attempt_detail(db, attempt_uid, current_user)


@router.get("/attempts/{attempt_uid}/snapshot")
def api_get_attempt_snapshot(
    attempt_uid: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from app.services.assessment_snapshot_service import get_attempt_snapshot
    return get_attempt_snapshot(db, attempt_uid, current_user)


@router.post("/attempts/{attempt_uid}/submit", response_model=AssessmentAttemptOut)
def api_submit_attempt(
    attempt_uid: str,
    payload: AssessmentAttemptSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    att = svc.submit_assessment_attempt(db, attempt_uid, payload, current_user)
    asm = att.assessment
    emp = att.employee
    return {
        "id": att.id,
        "attempt_uid": att.attempt_uid,
        "company_id": att.company_id,
        "assessment_id": att.assessment_id,
        "assessment_title": asm.title,
        "assignment_id": att.assignment_id,
        "employee_id": att.employee_id,
        "employee_name": emp.full_name if emp else None,
        "attempt_number": att.attempt_number,
        "status": att.status,
        "started_at": att.started_at,
        "expires_at": att.expires_at,
        "submitted_at": att.submitted_at,
        "score_percent": float(att.score_percent) if att.score_percent is not None else None,
        "points_earned": float(att.points_earned) if att.points_earned is not None else None,
        "points_possible": float(att.points_possible) if att.points_possible is not None else None,
        "passed": att.passed,
        "evaluator_feedback": att.evaluator_feedback,
        "evaluated_at": att.evaluated_at,
        "verified_assessment_id": att.verified_assessment_id,
        "created_at": att.created_at,
    }


@router.post("/attempts/{attempt_uid}/evaluate", response_model=AssessmentAttemptOut)
def api_evaluate_attempt(
    attempt_uid: str,
    payload: AssessmentEvaluationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    att = svc.evaluate_assessment_attempt(db, attempt_uid, payload, current_user)
    asm = att.assessment
    emp = att.employee
    return {
        "id": att.id,
        "attempt_uid": att.attempt_uid,
        "company_id": att.company_id,
        "assessment_id": att.assessment_id,
        "assessment_title": asm.title,
        "assignment_id": att.assignment_id,
        "employee_id": att.employee_id,
        "employee_name": emp.full_name if emp else None,
        "attempt_number": att.attempt_number,
        "status": att.status,
        "started_at": att.started_at,
        "expires_at": att.expires_at,
        "submitted_at": att.submitted_at,
        "score_percent": float(att.score_percent) if att.score_percent is not None else None,
        "points_earned": float(att.points_earned) if att.points_earned is not None else None,
        "points_possible": float(att.points_possible) if att.points_possible is not None else None,
        "passed": att.passed,
        "evaluator_feedback": att.evaluator_feedback,
        "evaluated_at": att.evaluated_at,
        "verified_assessment_id": att.verified_assessment_id,
        "created_at": att.created_at,
    }


@router.get("/audit-logs", response_model=list[AssessmentAuditLogOut])
def api_list_audit_logs(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role not in ("admin", "org_admin", "super_admin", "platform_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Audit logs can only be viewed by administrators.",
        )
    query = select(AssessmentAuditLog).order_by(desc(AssessmentAuditLog.timestamp))
    if current_user.role not in ("super_admin", "platform_admin"):
        query = query.where(AssessmentAuditLog.company_id == current_user.company_id)
    logs = db.execute(query.limit(limit).offset(offset)).scalars().all()
    return [
        {
            "id": l.id,
            "company_id": l.company_id,
            "actor_email": l.actor_email,
            "actor_role": l.actor_role,
            "action": l.action,
            "resource_type": l.resource_type,
            "resource_uid": l.resource_uid,
            "details": l.details_json,
            "timestamp": l.timestamp,
        }
        for l in logs
    ]


@router.get("/{id_or_uid}", response_model=AssessmentDetailOut)
def api_get_assessment(
    id_or_uid: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    is_staff = current_user.role in ("manager", "admin", "org_admin", "hr_admin", "super_admin")
    return svc.get_assessment_detail(db, id_or_uid, current_user, for_admin=is_staff)
