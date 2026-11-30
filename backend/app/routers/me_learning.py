"""My Learning Workspace, Task Lifecycle, and Overdue Intelligence Engine (Phase 3).

Provides:
- GET   /api/v1/me/learning/tasks
- GET   /api/v1/me/learning/overdue
- POST  /api/v1/me/learning/tasks/{id}/start
- POST  /api/v1/me/learning/tasks/{id}/submit
- GET   /api/v1/managers/team/tasks
- POST  /api/v1/managers/team/tasks
- PATCH /api/v1/managers/team/tasks/{id}
- GET   /api/v1/me/notifications
- POST  /api/v1/me/notifications/{id}/read
"""

from __future__ import annotations

import logging
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_scoped_company_id
from app.database import get_db
from app.models import (
    DataChangeHistory,
    Employee,
    EmployeeSkillAssessment,
    JobRole,
    LearningPlan,
    LearningPlanItem,
    LearningTask,
    RoleSkillMapping,
    Skill,
    SkillLibraryMetadata,
    User,
    UserNotification,
)
from app.routers.me_skills import _get_current_employee
from app.services.streak_engine import record_learning_activity
from app.services.learning_engine import record_task_completion
from app.services.proficiency_records import latest_verified_by_skill

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["Learning Tasks and Overdue Engine"])


# ---------------------------------------------------------------------------
# Request Models
# ---------------------------------------------------------------------------

class TaskSubmitRequest(BaseModel):
    notes: str = Field(min_length=5, max_length=5000, description="Task completion summary and evidence")
    actual_minutes_spent: int | None = Field(default=None, ge=1, le=1440)


class ManagerTaskCreateRequest(BaseModel):
    employee_id: str = Field(..., description="Target Employee ID")
    skill_id: str = Field(..., description="Target Canonical Skill ID")
    title: str = Field(..., min_length=3, max_length=255)
    description: str | None = Field(default=None, max_length=2000)
    task_type: str = Field(default="project", description="reading, practice, project, quiz, review")
    priority: str = Field(default="medium", description="low, medium, high, critical")
    due_date: date = Field(...)
    estimated_minutes: int = Field(default=60, ge=15, le=1440)


class ManagerTaskUpdateRequest(BaseModel):
    due_date: date | None = None
    reason_for_extension: str | None = Field(default=None, min_length=5, max_length=500)
    priority: str | None = None
    review_status: Literal["approved", "needs_revision", "rejected"] | None = None
    manager_feedback: str | None = None


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def _format_task(t: LearningTask, db: Session, today: date) -> dict[str, Any]:
    skill_obj = db.get(Skill, t.skill_id)
    is_overdue = (t.due_date < today) and (t.status not in ("completed", "cancelled"))
    days_overdue = (today - t.due_date).days if is_overdue else 0

    return {
        "id": t.id,
        "task_uid": t.task_uid,
        "title": t.title,
        "description": t.description,
        "skill_id": t.skill_id,
        "skill_name": skill_obj.name if skill_obj else t.skill_id,
        "category": skill_obj.category if skill_obj else "Technical",
        "task_type": t.task_type,
        "priority": getattr(t, "priority", "medium") or "medium",
        "progress_percent": getattr(t, "progress_percent", 0) or 0,
        "status": t.status,
        "is_overdue": is_overdue,
        "days_overdue": days_overdue,
        "scheduled_date": t.scheduled_date.isoformat(),
        "due_date": t.due_date.isoformat(),
        "estimated_minutes": t.estimated_minutes,
        "actual_minutes_spent": t.actual_minutes_spent,
        "evidence": getattr(t, "evidence", None),
        "review_status": getattr(t, "review_status", None),
        "completed_at": t.completed_at.isoformat() if t.completed_at else None,
        "created_at": t.created_at.isoformat() if t.created_at else None,
    }


# ---------------------------------------------------------------------------
# Employee Learning Workspace Endpoints
# ---------------------------------------------------------------------------

@router.get("/me/learning/tasks")
def get_my_learning_tasks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return categorized tasks for My Learning Workspace."""
    try:
        emp = _get_current_employee(current_user, db)
    except HTTPException as exc:
        if exc.status_code == status.HTTP_404_NOT_FOUND:
            return {
                "tasks": [],
                "summary": {
                    "total_active": 0,
                    "today_due": 0,
                    "this_week_due": 0,
                    "overdue": 0,
                    "completed": 0,
                    "awaiting_review": 0,
                },
                "today": [],
                "this_week": [],
                "upcoming": [],
                "overdue": [],
                "completed": [],
                "awaiting_review": [],
            }
        raise

    today = date.today()
    week_ahead = today + timedelta(days=7)

    tasks = db.execute(
        select(LearningTask).where(
            LearningTask.employee_id == emp.id
        ).order_by(LearningTask.due_date.asc(), LearningTask.order_in_day.asc())
    ).scalars().all()

    today_tasks = []
    this_week_tasks = []
    upcoming_tasks = []
    overdue_tasks = []
    completed_tasks = []
    awaiting_review_tasks = []

    for t in tasks:
        fmt = _format_task(t, db, today)
        if fmt["is_overdue"]:
            overdue_tasks.append(fmt)
        elif t.status == "completed":
            completed_tasks.append(fmt)
        elif t.status == "submitted":
            awaiting_review_tasks.append(fmt)
        elif t.due_date == today:
            today_tasks.append(fmt)
        elif today < t.due_date <= week_ahead:
            this_week_tasks.append(fmt)
        else:
            upcoming_tasks.append(fmt)

    return {
        "employee_id": emp.id,
        "summary": {
            "total_tasks": len(tasks),
            "today_count": len(today_tasks),
            "this_week_count": len(this_week_tasks),
            "overdue_count": len(overdue_tasks),
            "completed_count": len(completed_tasks),
            "awaiting_review_count": len(awaiting_review_tasks),
        },
        "today": today_tasks,
        "this_week": this_week_tasks,
        "upcoming": upcoming_tasks,
        "overdue": overdue_tasks,
        "awaiting_review": awaiting_review_tasks,
        "completed": completed_tasks[:20],
    }


@router.get("/me/learning/overdue")
def get_my_overdue_tasks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return strictly overdue tasks with escalation metadata."""
    emp = _get_current_employee(current_user, db)
    today = date.today()

    tasks = db.execute(
        select(LearningTask).where(
            LearningTask.employee_id == emp.id,
            LearningTask.due_date < today,
            LearningTask.status.not_in(["completed", "cancelled"]),
        ).order_by(LearningTask.due_date.asc())
    ).scalars().all()

    formatted = []
    for t in tasks:
        days = (today - t.due_date).days
        escalation_tier = "Standard"
        if days > 14:
            escalation_tier = "Escalated to HR"
        elif days > 7:
            escalation_tier = "Manager Follow-up Queue"

        item = _format_task(t, db, today)
        item["escalation_tier"] = escalation_tier
        item["escalation_action"] = "Request deadline extension or submit completed work."
        formatted.append(item)

    return {
        "employee_id": emp.id,
        "overdue_count": len(formatted),
        "overdue_tasks": formatted,
    }


@router.post("/me/learning/tasks/{task_id}/start")
def start_learning_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Transition learning task to in_progress."""
    emp = _get_current_employee(current_user, db)
    task = db.get(LearningTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    if task.employee_id != emp.id:
        raise HTTPException(status_code=403, detail="Access denied: not your task.")

    if task.status in ("completed", "cancelled"):
        raise HTTPException(status_code=409, detail=f"Cannot start task in '{task.status}' state.")

    task.status = "in_progress"
    task.progress_percent = max(getattr(task, "progress_percent", 0) or 0, 10)
    db.commit()
    db.refresh(task)

    return {"id": task.id, "status": task.status, "message": "Task marked in progress."}


@router.post("/me/learning/tasks/{task_id}/submit")
def submit_learning_task(
    task_id: int,
    payload: TaskSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Submit learning task for manager review with evidence notes."""
    emp = _get_current_employee(current_user, db)
    task = db.get(LearningTask, task_id, with_for_update=True)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    if task.employee_id != emp.id:
        raise HTTPException(status_code=403, detail="Access denied: not your task.")
    if task.status in ("submitted", "completed"):
        raise HTTPException(409, "This task has already been submitted or completed")

    now = datetime.now(timezone.utc)
    task.status = "submitted"
    task.evidence = payload.notes
    task.submitted_at = now
    task.progress_percent = 100
    if payload.actual_minutes_spent:
        task.actual_minutes_spent = payload.actual_minutes_spent

    # Notify manager if assigned
    if emp.manager_id:
        mgr_user = db.scalar(select(User).where(
            User.employee_id == emp.manager_id, User.company_id == emp.company_id,
            User.role == "manager", User.is_active.is_(True),
        ))
        if mgr_user:
            db.add(UserNotification(
                user_id=mgr_user.id,
                tenant_id=emp.company_id,
                category="TASK_SUBMITTED",
                title=f"Task Submission: {task.title}",
                message=f"{emp.full_name} submitted work for review on skill '{task.skill_id}'.",
                action_url=f"/manager?tab=tasks&task_id={task.id}",
            ))

    # Record streak activity
    record_learning_activity(
        db,
        employee_id=emp.id,
        activity_type="task_submitted",
        minutes_spent=task.actual_minutes_spent or task.estimated_minutes,
        task_id=task.id,
        plan_id=task.plan_id,
        activity_date=date.today(),
        metadata_json={"title": task.title, "skill_id": task.skill_id},
    )

    db.commit()
    db.refresh(task)

    return {
        "id": task.id,
        "status": task.status,
        "message": "Task submitted for manager review. Your learning streak was updated!",
    }


# ---------------------------------------------------------------------------
# Manager Team Tasks Endpoints
# ---------------------------------------------------------------------------

@router.get("/managers/team/tasks")
def get_manager_team_tasks(
    status_filter: str | None = None,
    employee_id: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return tasks for team members reporting to the current manager."""
    if current_user.role not in ("manager", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(status_code=403, detail="Managerial permissions required.")

    scoped_company = get_scoped_company_id(current_user)

    # Resolve manager's direct reports
    if current_user.role == "manager":
        if not current_user.employee_id:
            raise HTTPException(status_code=400, detail="Manager user requires a linked employee profile.")
        emp_query = select(Employee).where(Employee.manager_id == current_user.employee_id)
    else:
        emp_query = select(Employee)

    if scoped_company:
        emp_query = emp_query.where(Employee.company_id == scoped_company)
    if employee_id:
        emp_query = emp_query.where(Employee.id == employee_id)

    team_members = db.execute(emp_query).scalars().all()
    team_emp_ids = [e.id for e in team_members]
    emp_map = {e.id: e.full_name for e in team_members}

    if not team_emp_ids:
        return {"tasks_count": 0, "tasks": []}

    tasks_q = select(LearningTask).where(LearningTask.employee_id.in_(team_emp_ids))
    if status_filter:
        tasks_q = tasks_q.where(LearningTask.status == status_filter)

    tasks = db.execute(tasks_q.order_by(LearningTask.due_date.asc())).scalars().all()
    today = date.today()

    results = []
    for t in tasks:
        item = _format_task(t, db, today)
        item["employee_name"] = emp_map.get(t.employee_id, t.employee_id)
        results.append(item)

    return {"tasks_count": len(results), "tasks": results}


@router.post("/managers/team/tasks")
def create_manager_team_task(
    payload: ManagerTaskCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Manager assigns a new project or learning task to a team member."""
    if current_user.role not in ("manager", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(status_code=403, detail="Managerial permissions required.")

    emp = db.scalar(select(Employee).where(Employee.id == payload.employee_id).with_for_update())
    if not emp:
        raise HTTPException(status_code=404, detail=f"Employee '{payload.employee_id}' not found.")

    scoped_company = get_scoped_company_id(current_user)
    if scoped_company and emp.company_id != scoped_company:
        raise HTTPException(status_code=403, detail="Cannot assign tasks to another organisation.")

    if current_user.role == "manager" and emp.manager_id != current_user.employee_id:
        raise HTTPException(status_code=403, detail="You may only assign tasks to your direct team members.")
    skill = db.get(Skill, payload.skill_id)
    metadata = db.get(SkillLibraryMetadata, payload.skill_id)
    if not skill or (metadata and metadata.company_id not in (None, emp.company_id)):
        raise HTTPException(404, "Skill not found in the employee's organisation")
    assigned_role = db.get(JobRole, emp.role_id)
    if not assigned_role or assigned_role.company_id != emp.company_id:
        raise HTTPException(409, "The employee needs a current role assignment")

    # Find or create a learning plan for employee
    plan = db.execute(
        select(LearningPlan).where(
            LearningPlan.employee_id == emp.id,
            LearningPlan.target_role_id == assigned_role.id,
            LearningPlan.plan_type == "manager_assigned",
            LearningPlan.status == "active",
        )
    ).scalars().first()

    if not plan:
        plan = LearningPlan(
            plan_uid=f"PLAN-{uuid.uuid4().hex[:8].upper()}",
            company_id=emp.company_id,
            employee_id=emp.id,
            title=f"Development Plan - {emp.full_name}",
            target_role_id=assigned_role.id,
            target_role_title=assigned_role.job_title,
            plan_type="manager_assigned",
            status="active",
            is_active_primary=False,
            target_completion_date=payload.due_date,
        )
        db.add(plan)
        db.flush()

    # Find or create a plan item for skill
    item = db.execute(
        select(LearningPlanItem).where(
            LearningPlanItem.plan_id == plan.id,
            LearningPlanItem.skill_id == payload.skill_id,
        )
    ).scalars().first()

    if not item:
        assessments = db.scalars(select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == emp.id,
            EmployeeSkillAssessment.skill_id == skill.id,
        ))
        verified = latest_verified_by_skill(assessments, company_id=emp.company_id).get(skill.id)
        current_level = verified.assessed_level if verified else 0
        required_level = db.scalar(select(func.max(RoleSkillMapping.required_level)).where(
            RoleSkillMapping.company_id == emp.company_id, RoleSkillMapping.role_id == assigned_role.id,
            RoleSkillMapping.skill_id == skill.id, RoleSkillMapping.lifecycle_status == "Active",
            RoleSkillMapping.approval_status == "Published",
        ))
        target_level = required_level if required_level is not None else current_level
        item = LearningPlanItem(
            plan_id=plan.id,
            skill_id=payload.skill_id,
            skill_name=skill.name,
            stage="foundation",
            priority_order=1,
            gap=max(0, target_level - current_level),
            current_level=current_level,
            target_level=target_level,
            estimated_hours=round(payload.estimated_minutes / 60.0, 1),
            status="in_progress",
        )
        db.add(item)
        db.flush()

    new_task = LearningTask(
        task_uid=f"TSK-{uuid.uuid4().hex[:8].upper()}",
        plan_id=plan.id,
        plan_item_id=item.id,
        employee_id=emp.id,
        skill_id=payload.skill_id,
        title=payload.title,
        description=payload.description,
        task_type=payload.task_type,
        estimated_minutes=payload.estimated_minutes,
        scheduled_date=date.today(),
        due_date=payload.due_date,
        status="assigned",
        assigned_by=current_user.full_name or str(current_user.id),
        priority=payload.priority,
        progress_percent=0,
    )
    db.add(new_task)

    # Deliver notification to employee
    emp_user = db.execute(select(User).where(User.employee_id == emp.id)).scalars().first()
    if emp_user:
        db.add(UserNotification(
            user_id=emp_user.id,
            tenant_id=emp.company_id,
            category="TASK_ASSIGNED",
            title=f"New Task Assigned: {payload.title}",
            message=f"{current_user.full_name or 'Your manager'} assigned a new {payload.task_type} due on {payload.due_date.isoformat()}.",
            action_url=f"/me/learning?task_id={new_task.task_uid}",
        ))

    db.commit()
    db.refresh(new_task)

    return {
        "id": new_task.id,
        "task_uid": new_task.task_uid,
        "title": new_task.title,
        "status": new_task.status,
        "message": f"Successfully assigned task to {emp.full_name}.",
    }


@router.patch("/managers/team/tasks/{task_id}")
def update_manager_team_task(
    task_id: int,
    payload: ManagerTaskUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Manager updates deadline with audited reason, approves/requests revision on task."""
    if current_user.role not in ("manager", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(status_code=403, detail="Managerial permissions required.")

    task = db.get(LearningTask, task_id, with_for_update=True)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")

    emp = db.get(Employee, task.employee_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found.")

    scoped_company = get_scoped_company_id(current_user)
    if scoped_company and emp.company_id != scoped_company:
        raise HTTPException(status_code=403, detail="Cannot manage tasks for another organisation.")

    if current_user.role == "manager" and emp.manager_id != current_user.employee_id:
        raise HTTPException(status_code=403, detail="You may only update tasks for your direct team.")

    emp_user = db.scalar(select(User).where(
        User.employee_id == emp.id, User.company_id == emp.company_id, User.is_active.is_(True),
    ))

    # Deadline extension
    if payload.due_date:
        old_due = task.due_date
        task.due_date = payload.due_date
        reason = payload.reason_for_extension or "Manager approved deadline extension."
        if emp_user:
            db.add(UserNotification(
                user_id=emp_user.id,
                tenant_id=emp.company_id,
                category="DEADLINE_EXTENDED",
                title=f"Deadline Extended: {task.title}",
                message=f"Due date changed from {old_due.isoformat()} to {payload.due_date.isoformat()}. Reason: {reason}",
                action_url="/me/learning",
            ))

    if payload.priority:
        task.priority = payload.priority

    if payload.review_status:
        if task.status == "completed" and payload.review_status == "approved":
            db.commit()
            return {"id": task.id, "status": task.status, "due_date": task.due_date.isoformat(), "review_status": task.review_status}
        if task.status != "submitted":
            raise HTTPException(409, "The employee must submit this task before it can be reviewed")
        task.review_status = payload.review_status
        if payload.review_status == "approved":
            record_task_completion(db, task, task.actual_minutes_spent, payload.manager_feedback)
            if emp_user:
                db.add(UserNotification(
                    user_id=emp_user.id,
                    tenant_id=emp.company_id,
                    category="TASK_APPROVED",
                    title=f"Task Approved: {task.title}",
                    message=f"Your manager approved your submission! Feedback: {payload.manager_feedback or 'Great work.'}",
                    action_url="/me/learning",
                ))
        elif payload.review_status == "needs_revision":
            task.status = "in_progress"
            if emp_user:
                db.add(UserNotification(
                    user_id=emp_user.id,
                    tenant_id=emp.company_id,
                    category="TASK_REVISION_REQUESTED",
                    title=f"Revision Requested: {task.title}",
                    message=f"Please revise your submission. Feedback: {payload.manager_feedback or 'See comments.'}",
                    action_url="/me/learning",
                ))
        else:
            task.status = "rejected"
        db.add(DataChangeHistory(
            entity_table="learning_tasks", entity_id=task.task_uid, change_type="task_review",
            actor_user_id=current_user.id, before_json={"status": "submitted"},
            after_json={"status": task.status, "review_status": task.review_status, "company_id": emp.company_id},
            reason=payload.manager_feedback,
        ))

    db.commit()
    db.refresh(task)

    return {
        "id": task.id,
        "status": task.status,
        "due_date": task.due_date.isoformat(),
        "review_status": getattr(task, "review_status", None),
        "message": "Task updated successfully.",
    }


# ---------------------------------------------------------------------------
# Notifications Endpoints
# ---------------------------------------------------------------------------

@router.get("/me/notifications")
def get_my_notifications(
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return user notifications list."""
    notifications = db.execute(
        select(UserNotification).where(
            UserNotification.user_id == current_user.id,
        ).order_by(desc(UserNotification.created_at)).limit(limit)
    ).scalars().all()

    unread_count = db.execute(
        select(func.count(UserNotification.id)).where(
            UserNotification.user_id == current_user.id,
            UserNotification.is_read == False,
        )
    ).scalar_one()

    return {
        "unread_count": unread_count,
        "notifications": [
            {
                "id": n.id,
                "category": n.category,
                "title": n.title,
                "message": n.message,
                "action_url": n.action_url,
                "is_read": n.is_read,
                "created_at": n.created_at.isoformat(),
            }
            for n in notifications
        ],
    }


@router.post("/me/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Mark a user notification as read."""
    notif = db.get(UserNotification, notification_id)
    if not notif or notif.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Notification not found.")

    notif.is_read = True
    db.commit()
    return {"id": notif.id, "is_read": True}
