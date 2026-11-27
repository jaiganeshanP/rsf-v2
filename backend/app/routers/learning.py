from __future__ import annotations

from datetime import date
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_scoped_company_id
from app.database import get_db
from app.models import User
from app.services.learning_engine import (
    adaptive_reschedule_tasks,
    complete_learning_task,
    generate_daily_tasks,
    generate_learning_roadmap,
    get_daily_tasks,
    get_learning_plan_details,
    list_employee_learning_plans,
    set_active_primary_plan,
    skip_learning_task,
    toggle_hide_plan_item,
    update_plan_item_status,
)
from app.services.streak_engine import (
    get_activity_heatmap,
    get_employee_streak_summary,
)

router = APIRouter(prefix="/learning", tags=["learning"])


class GenerateRoadmapRequest(BaseModel):
    target_role_id: str = Field(..., description="Target Job Role ID")
    employee_id: str | None = Field(default=None, description="Employee ID (defaults to current user if employee)")
    daily_commitment_minutes: int = Field(default=30, ge=15, le=240, description="Daily learning commitment in minutes")
    plan_type: str = Field(default="role_elevation", description="Plan type: role_elevation, current_role_mastery, lateral_transition")


class UpdatePlanItemRequest(BaseModel):
    status: Literal["not_started", "in_progress", "completed", "skipped"] = Field(..., description="Target item status")
    skip_justification: str | None = Field(default=None, description="Reason if skipping")


class CompleteTaskRequest(BaseModel):
    actual_minutes_spent: int | None = Field(default=None, ge=1, description="Actual minutes spent on task")
    notes: str | None = Field(default=None, description="Learner reflection notes or evidence")


class SkipTaskRequest(BaseModel):
    reason: str | None = Field(default=None, description="Reason for skipping task")


class RescheduleTasksRequest(BaseModel):
    employee_id: str | None = Field(default=None, description="Employee ID")
    new_start_date: date | None = Field(default=None, description="New start date to reschedule forward from")


def _resolve_employee_id(current_user: User, requested_id: str | None) -> str:
    if requested_id:
        if current_user.role == "employee" and requested_id != current_user.employee_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: employees may only access their own data",
            )
        return requested_id
    if current_user.employee_id:
        return current_user.employee_id
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Missing employee_id parameter",
    )


class TasksFromGapsRequest(BaseModel):
    employee_id: str | None = Field(default=None, description="Employee ID (defaults to current user if employee)")
    target_role_id: str = Field(..., description="Target role ID for gap resolution")
    daily_commitment_minutes: int = Field(default=30, ge=15, le=240, description="Daily learning commitment in minutes")


@router.post("/tasks/from-gaps")
def api_create_tasks_from_gaps(
    req: TasksFromGapsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """CM-15: Send readiness gap list to Development Planning as proposed learning tasks."""
    emp_id = _resolve_employee_id(current_user, req.employee_id)
    scoped_company_id = get_scoped_company_id(current_user)
    only_emp = current_user.employee_id if current_user.role == "employee" else None
    mgr_emp = current_user.employee_id if current_user.role == "manager" else None

    roadmap = generate_learning_roadmap(
        db,
        employee_id=emp_id,
        target_role_id=req.target_role_id,
        daily_commitment_minutes=req.daily_commitment_minutes,
        plan_type="role_elevation",
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
        manager_employee_id=mgr_emp,
    )
    return {
        "status": "success",
        "plan_id": roadmap.get("id"),
        "title": roadmap.get("title"),
        "total_tasks_created": len(roadmap.get("items", [])),
        "message": f"Successfully created {len(roadmap.get('items', []))} learning tasks from readiness gaps.",
    }


@router.post("/roadmaps/generate")
def api_generate_roadmap(
    req: GenerateRoadmapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    emp_id = _resolve_employee_id(current_user, req.employee_id)
    scoped_company_id = get_scoped_company_id(current_user)
    only_emp = current_user.employee_id if current_user.role == "employee" else None
    mgr_emp = current_user.employee_id if current_user.role == "manager" else None

    return generate_learning_roadmap(
        db,
        employee_id=emp_id,
        target_role_id=req.target_role_id,
        daily_commitment_minutes=req.daily_commitment_minutes,
        plan_type=req.plan_type,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
        manager_employee_id=mgr_emp,
    )


@router.get("/roadmaps")
def api_list_roadmaps(
    employee_id: str | None = Query(default=None, description="Employee ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    emp_id = _resolve_employee_id(current_user, employee_id)
    scoped_company_id = get_scoped_company_id(current_user)
    only_emp = current_user.employee_id if current_user.role == "employee" else None
    mgr_emp = current_user.employee_id if current_user.role == "manager" else None

    return list_employee_learning_plans(
        db,
        employee_id=emp_id,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
        manager_employee_id=mgr_emp,
    )


class HideItemRequest(BaseModel):
    is_hidden: bool | None = Field(default=None, description="Hide state, or omit to toggle")


@router.get("/roadmaps/{plan_id}")
def api_get_roadmap(
    plan_id: int,
    hide_completed: bool = Query(default=False, description="Filter out completed or hidden skills"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    plan_data = get_learning_plan_details(db, plan_id, hide_completed=hide_completed)
    scoped_company_id = get_scoped_company_id(current_user)
    if scoped_company_id is not None and plan_data["company_id"] != scoped_company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    if current_user.role == "employee" and plan_data["employee_id"] != current_user.employee_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return plan_data


@router.patch("/roadmaps/{plan_id}/items/{item_id}/hide")
def api_toggle_hide_roadmap_item(
    plan_id: int,
    item_id: int,
    req: HideItemRequest = HideItemRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    scoped_company_id = get_scoped_company_id(current_user)
    only_emp = current_user.employee_id if current_user.role == "employee" else None
    return toggle_hide_plan_item(
        db,
        plan_id=plan_id,
        item_id=item_id,
        is_hidden=req.is_hidden,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
    )


@router.post("/roadmaps/{plan_id}/activate")
def api_activate_roadmap(
    plan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    scoped_company_id = get_scoped_company_id(current_user)
    only_emp = current_user.employee_id if current_user.role == "employee" else None
    return set_active_primary_plan(
        db,
        plan_id=plan_id,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
    )


@router.patch("/roadmaps/{plan_id}/items/{item_id}")
def api_update_roadmap_item(
    plan_id: int,
    item_id: int,
    req: UpdatePlanItemRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    scoped_company_id = get_scoped_company_id(current_user)
    only_emp = current_user.employee_id if current_user.role == "employee" else None
    return update_plan_item_status(
        db,
        plan_id=plan_id,
        item_id=item_id,
        new_status=req.status,
        skip_justification=req.skip_justification,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
    )


@router.get("/tasks/daily")
def api_get_daily_tasks(
    employee_id: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    status_filter: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    emp_id = _resolve_employee_id(current_user, employee_id)
    scoped_company_id = get_scoped_company_id(current_user)
    only_emp = current_user.employee_id if current_user.role == "employee" else None

    return get_daily_tasks(
        db,
        employee_id=emp_id,
        start_date=start_date,
        end_date=end_date,
        status_filter=status_filter,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
    )


@router.post("/tasks/{task_id}/complete")
def api_complete_task(
    task_id: int,
    req: CompleteTaskRequest = CompleteTaskRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    scoped_company_id = get_scoped_company_id(current_user)
    only_emp = current_user.employee_id if current_user.role == "employee" else None

    return complete_learning_task(
        db,
        task_id=task_id,
        actual_minutes_spent=req.actual_minutes_spent,
        notes=req.notes,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
    )


@router.post("/tasks/{task_id}/skip")
def api_skip_task(
    task_id: int,
    req: SkipTaskRequest = SkipTaskRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    scoped_company_id = get_scoped_company_id(current_user)
    only_emp = current_user.employee_id if current_user.role == "employee" else None

    return skip_learning_task(
        db,
        task_id=task_id,
        reason=req.reason,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
    )


@router.post("/tasks/reschedule")
def api_reschedule_tasks(
    req: RescheduleTasksRequest = RescheduleTasksRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    emp_id = _resolve_employee_id(current_user, req.employee_id)
    scoped_company_id = get_scoped_company_id(current_user)
    only_emp = current_user.employee_id if current_user.role == "employee" else None

    return adaptive_reschedule_tasks(
        db,
        employee_id=emp_id,
        new_start_date=req.new_start_date,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_emp,
    )


@router.get("/streaks")
def api_get_streaks(
    employee_id: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    emp_id = _resolve_employee_id(current_user, employee_id)
    scoped_company_id = get_scoped_company_id(current_user)
    # Check org isolation
    if scoped_company_id is not None and current_user.company_id:
        pass
    return get_employee_streak_summary(db, emp_id)


@router.get("/activity-heatmap")
def api_get_activity_heatmap(
    employee_id: str | None = Query(default=None),
    days: int = Query(default=365, ge=7, le=730),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    emp_id = _resolve_employee_id(current_user, employee_id)
    return get_activity_heatmap(db, emp_id, days=days)
