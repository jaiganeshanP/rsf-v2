from __future__ import annotations

import math
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    DataChangeHistory,
    Employee,
    JobRole,
    LearningActivity,
    LearningPlan,
    LearningPlanItem,
    LearningResource,
    LearningTask,
    PixelCourseMapping,
    SkillLevelCompetency,
)
from app.ai.provider import StubLLMProvider, capture_ai_usage, get_llm_provider
from app.services.progression import build_milestones
from app.services.org_portal import get_employee_role_gaps
from app.services.streak_engine import (
    get_employee_streak_summary,
    record_learning_activity,
)


def generate_learning_roadmap(
    db: Session,
    employee_id: str,
    target_role_id: str,
    *,
    daily_commitment_minutes: int = 30,
    plan_type: str = "role_elevation",
    generation_source: str = "rules_based",
    ai_model_used: str | None = None,
    prompt_version: str | None = None,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
    manager_employee_id: str | None = None,
    gap_data: dict[str, Any] | None = None,
    preserve_primary: bool = False,
) -> dict[str, Any]:
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee '{employee_id}' not found",
        )

    # Scoping checks
    if scoped_company_id is not None and emp.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employee belongs to a different organisation",
        )
    if only_employee_id is not None and emp.id != only_employee_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employees may only generate their own roadmap",
        )
    if (
        manager_employee_id is not None
        and emp.manager_id != manager_employee_id
        and emp.id != manager_employee_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: managers may only generate roadmaps for their team",
        )

    role = db.get(JobRole, target_role_id)
    if role is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target JobRole '{target_role_id}' not found",
        )

    # Calculate gap analysis
    gap_data = gap_data if gap_data is not None else get_employee_role_gaps(
        db,
        employee_id=employee_id,
        role_id=target_role_id,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_employee_id,
        manager_employee_id=manager_employee_id,
    )

    gap_items = gap_data.get("items", [])
    needed_skills: list[dict[str, Any]] = []

    # Check prior plans for this employee and target role to preserve completed progress
    prior_completed_by_skill: dict[tuple[str, int, int], dict[str, Any]] = {}
    prior_plans_for_role = db.execute(
        select(LearningPlan).where(
            LearningPlan.employee_id == employee_id,
            LearningPlan.target_role_id == target_role_id,
            LearningPlan.company_id == emp.company_id,
        )
    ).scalars().all()
    for p in prior_plans_for_role:
        for it in p.items:
            if it.status == "completed" or (it.completed_hours and it.completed_hours > 0):
                prior_completed_by_skill[it.skill_id, it.current_level, it.target_level] = {
                    "completed_hours": it.completed_hours,
                    "status": it.status,
                    "completed_at": it.completed_at,
                }

    for item in gap_items:
        item_status = item.get("status")
        # Only assign unmet competencies: skip skills that already meet or exceed requirements
        if item_status not in ("below_requirement", "not_assessed", "upgrade_needed"):
            continue

        target_lvl = item["required_level"]
        actual_lvl = item.get("actual_level") or 0
        gap_lvl = item.get("gap_levels") if item_status in ("below_requirement", "upgrade_needed") else target_lvl
        importance = (item.get("importance") or "Mandatory").strip()
        cat_name = (item.get("category_name") or item.get("category") or "").strip().lower()
        skip_msg = item.get("skip_message")

        # Determine Stage:
        # Stage 1: Immediate / Prerequisites (mandatory with gap >= 2 or core foundational)
        # Stage 2: Core Role Skills (mandatory with gap = 1 or standard core)
        # Stage 3: Advanced / Specialised Skills (preferred/optional/developmental or level 4-5)
        if importance.lower() == "mandatory" and (gap_lvl >= 2 or cat_name in ("foundational", "core", "compliance")):
            stage = "Immediate / Prerequisites"
            stage_order = 1
        elif importance.lower() == "mandatory":
            stage = "Core Role Skills"
            stage_order = 2
        else:
            stage = "Advanced / Specialised Skills"
            stage_order = 3

        # Deterministic hours calculation:
        # Base: 12h per level gap.
        # Importance weights: Mandatory: 1.25x, Preferred: 1.0x, Developmental: 0.85x, Optional: 0.7x
        # Level difficulty: 1: 0.8x, 2: 1.0x, 3: 1.2x, 4: 1.5x, 5: 2.0x
        imp_mult = (
            1.25 if importance.lower() == "mandatory"
            else 1.0 if importance.lower() == "preferred"
            else 0.85 if importance.lower() == "developmental"
            else 0.7
        )
        lvl_mult = 0.8 + (target_lvl * 0.25)
        est_hours = round(max(12.0 * max(1, gap_lvl) * imp_mult * lvl_mult, 4.0), 1)

        # Learning Resource Recommendation matching (Pixel Courses prioritized)
        pixel_course = db.execute(
            select(PixelCourseMapping)
            .where(
                PixelCourseMapping.skill_id == item["skill_id"],
                PixelCourseMapping.is_active == True,
            )
            .order_by(PixelCourseMapping.average_rating.desc().nullslast())
        ).scalars().first()

        if pixel_course:
            res_title = pixel_course.course_title
            res_url = pixel_course.course_url
            # Check corresponding learning resource
            lr = db.execute(
                select(LearningResource).where(LearningResource.resource_uid == f"pixel-{pixel_course.external_course_id}")
            ).scalars().first()
            res_id = lr.id if lr else None
        else:
            resource = db.execute(
                select(LearningResource)
                .where(
                    (
                        (LearningResource.skill_id == item["skill_id"])
                        | (LearningResource.skill_id.is_(None) & LearningResource.skill_name.ilike(item["skill_name"]))
                    ),
                    LearningResource.url.is_not(None),
                    ~LearningResource.url.startswith("https://learn.roleskillframework.internal/unverified/"),
                )
                .order_by(LearningResource.is_official.desc())
            ).scalars().first()

            res_id = resource.id if resource else None
            res_title = resource.title if resource else None
            res_url = resource.url if resource else None

        # Check if preserved from prior plan
        prior_info = prior_completed_by_skill.get((item["skill_id"], actual_lvl, target_lvl))
        init_status = prior_info["status"] if prior_info else "not_started"
        init_completed_hours = prior_info["completed_hours"] if prior_info else 0.0
        init_completed_at = prior_info["completed_at"] if prior_info else None

        needed_skills.append({
            "skill_id": item["skill_id"],
            "skill_name": item["skill_name"],
            "stage": stage,
            "stage_order": stage_order,
            "current_level": actual_lvl,
            "target_level": target_lvl,
            "gap": gap_lvl,
            "estimated_hours": est_hours,
            "completed_hours": init_completed_hours,
            "status": init_status,
            "completed_at": init_completed_at,
            "skip_justification": skip_msg,
            "resource_id": res_id,
            "resource_title": res_title,
            "resource_url": res_url,
        })

    # Sort items by stage_order ASC, then gap DESC, then skill_name ASC
    needed_skills.sort(key=lambda s: (s["stage_order"], -s["gap"], s["skill_name"]))

    # Deactivate existing active plans for this employee
    prior_active_plans = db.execute(
        select(LearningPlan).where(
            LearningPlan.employee_id == employee_id,
            LearningPlan.is_active_primary == True,
        )
    ).scalars().all()
    make_primary = not preserve_primary or not any(
        active.target_role_id != target_role_id for active in prior_active_plans
    )
    if make_primary:
        for active in prior_active_plans:
            active.is_active_primary = False

    study_usage = []
    gaps_without_resources = [
        {key: item[key] for key in ("skill_name", "current_level", "target_level", "gap")}
        for item in needed_skills if not item["resource_url"]
    ]
    if generation_source in ("ai_generated", "hybrid"):
        generation_source = "rules_based"
        if gaps_without_resources:
            ai_provider = get_llm_provider()
            if not isinstance(ai_provider, StubLLMProvider):
                with capture_ai_usage() as study_usage:
                    recs = ai_provider.generate_study_recommendations("Employee", role.job_title, gaps_without_resources)
                if study_usage and recs:
                    generation_source = "hybrid"
                    ai_model_used = study_usage[-1]["model"]
                    prompt_version = "v1.0"
                    rec_by_skill = {r.get("skill_name"): r.get("recommended_resource") for r in recs if isinstance(r, dict)}
                    for item in needed_skills:
                        recommendation = rec_by_skill.get(item["skill_name"])
                        if not item["resource_url"] and isinstance(recommendation, str) and recommendation.strip():
                            item["resource_title"] = f"Suggested study topic: {recommendation.strip()[:200]}"

    total_est_hours = sum(s["estimated_hours"] for s in needed_skills)
    commitment = max(15, daily_commitment_minutes)
    days_duration = math.ceil((total_est_hours * 60) / commitment) if total_est_hours > 0 else 14
    target_date = date.today() + timedelta(days=days_duration)

    total_completed_hrs = sum(s.get("completed_hours", 0.0) for s in needed_skills)
    init_progress = round((total_completed_hrs / max(1.0, total_est_hours)) * 100, 1)

    plan_uid = f"plan_{uuid.uuid4().hex[:12]}"
    new_plan = LearningPlan(
        plan_uid=plan_uid,
        employee_id=employee_id,
        company_id=emp.company_id,
        title=f"Path to {role.job_title} ({role.id})",
        plan_type=plan_type,
        target_role_id=target_role_id,
        target_role_title=role.job_title,
        is_active_primary=make_primary,
        status="completed" if init_progress >= 100.0 else "in_progress",
        total_estimated_hours=round(total_est_hours, 1),
        daily_commitment_minutes=commitment,
        progress_percent=init_progress,
        generation_source=generation_source,
        ai_model_used=ai_model_used,
        prompt_version=prompt_version,
        target_completion_date=target_date,
        activated_at=datetime.now(timezone.utc),
    )
    db.add(new_plan)
    if study_usage:
        db.add(DataChangeHistory(
            entity_table="learning_plans",
            entity_id=plan_uid,
            change_type="ai_usage",
            after_json={
                "feature": "learning_recommendations",
                "company_id": emp.company_id,
                "provider_calls": study_usage,
                "token_usage": {
                    key: sum(event[key] for event in study_usage)
                    for key in ("input_tokens", "output_tokens", "total_tokens")
                },
            },
        ))
    db.flush()

    # Create Plan Items
    plan_items: list[LearningPlanItem] = []
    for idx, s in enumerate(needed_skills, start=1):
        item = LearningPlanItem(
            plan_id=new_plan.id,
            skill_id=s["skill_id"],
            skill_name=s["skill_name"],
            stage=s["stage"],
            priority_order=idx,
            current_level=s["current_level"],
            target_level=s["target_level"],
            gap=s["gap"],
            estimated_hours=s["estimated_hours"],
            completed_hours=s.get("completed_hours", 0.0),
            status=s.get("status", "not_started"),
            skip_justification=s.get("skip_justification"),
            completed_at=s.get("completed_at"),
            resource_id=s["resource_id"],
            resource_title=s["resource_title"],
            resource_url=s["resource_url"],
        )
        db.add(item)
        plan_items.append(item)
    db.flush()

    # Slice the initial 7 days of actionable daily tasks
    initial_tasks = generate_daily_tasks(
        db,
        plan_id=new_plan.id,
        days_ahead=7,
        start_date=date.today(),
    )

    db.commit()
    db.refresh(new_plan)

    return get_learning_plan_details(db, plan_id=new_plan.id)


def generate_daily_tasks(
    db: Session,
    plan_id: int,
    days_ahead: int = 7,
    start_date: date | None = None,
) -> list[dict[str, Any]]:
    plan = db.get(LearningPlan, plan_id)
    if plan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LearningPlan '{plan_id}' not found",
        )

    current_date = start_date or date.today()
    items = db.execute(
        select(LearningPlanItem)
        .where(
            LearningPlanItem.plan_id == plan_id,
            LearningPlanItem.status.in_(("not_started", "in_progress")),
        )
        .order_by(LearningPlanItem.priority_order.asc())
    ).scalars().all()

    if not items:
        return []

    created_tasks: list[LearningTask] = []
    task_templates = [
        ("reading", "Core Concepts & Official Standards", 30),
        ("practice", "Guided Lab & Hands-on Implementation", 30),
        ("quiz", "Proficiency Check & Assessment Review", 15),
        ("project", "Real-World Scenario & Deliverable", 45),
        ("review", "Deep Dive & Edge Cases Study", 30),
    ]

    item_idx = 0
    tpl_idx = 0

    for day_offset in range(days_ahead):
        schedule_date = current_date + timedelta(days=day_offset)

        # Check existing pending/completed tasks scheduled for that day
        existing_count = db.execute(
            select(func.count(LearningTask.id)).where(
                LearningTask.plan_id == plan_id,
                LearningTask.scheduled_date == schedule_date,
            )
        ).scalar() or 0

        if existing_count > 0:
            continue

        item = items[item_idx % len(items)]
        task_type, desc_tpl, est_mins = task_templates[tpl_idx % len(task_templates)]
        tpl_idx += 1
        if tpl_idx % 3 == 0:
            item_idx = (item_idx + 1) % len(items)

        if item.current_level == 0:
            task_type, desc_tpl, est_mins = "quiz", "Placement assessment and evidence review", 15
        task_title = f"{item.skill_name}: {task_type.capitalize()} - {desc_tpl}"
        task = LearningTask(
            task_uid=f"tsk_{uuid.uuid4().hex[:12]}",
            plan_id=plan.id,
            plan_item_id=item.id,
            employee_id=plan.employee_id,
            skill_id=item.skill_id,
            title=task_title,
            description=f"Level {item.target_level} preparation for {item.skill_name}. Focus on {desc_tpl}.",
            task_type=task_type,
            estimated_minutes=min(est_mins, plan.daily_commitment_minutes),
            actual_minutes_spent=0,
            scheduled_date=schedule_date,
            due_date=schedule_date,
            status="pending",
            order_in_day=1,
        )
        db.add(task)
        created_tasks.append(task)

    db.flush()
    return [
        {
            "id": t.id,
            "task_uid": t.task_uid,
            "plan_id": t.plan_id,
            "plan_item_id": t.plan_item_id,
            "skill_id": t.skill_id,
            "title": t.title,
            "description": t.description,
            "task_type": t.task_type,
            "estimated_minutes": t.estimated_minutes,
            "scheduled_date": t.scheduled_date.isoformat(),
            "due_date": t.due_date.isoformat(),
            "status": t.status,
        }
        for t in created_tasks
    ]


def get_learning_plan_details(
    db: Session,
    plan_id: int,
    hide_completed: bool = False,
) -> dict[str, Any]:
    plan = db.get(LearningPlan, plan_id)
    if plan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LearningPlan '{plan_id}' not found",
        )

    items = db.execute(
        select(LearningPlanItem)
        .where(LearningPlanItem.plan_id == plan_id)
        .order_by(LearningPlanItem.priority_order.asc())
    ).scalars().all()

    tasks = db.execute(
        select(LearningTask)
        .where(LearningTask.plan_id == plan_id)
        .order_by(LearningTask.scheduled_date.asc(), LearningTask.order_in_day.asc())
    ).scalars().all()

    stages_dict: dict[str, list[dict[str, Any]]] = {
        "Immediate / Prerequisites": [],
        "Core Role Skills": [],
        "Advanced / Specialised Skills": [],
    }

    for item in items:
        if hide_completed and (item.is_hidden or item.status == "completed"):
            continue

        descriptors = db.execute(select(SkillLevelCompetency).where(
            SkillLevelCompetency.skill_id == item.skill_id)).scalars().all()
        progression = build_milestones(required_level=item.target_level,
                                      verified_level=item.current_level or None,
                                      descriptors=descriptors)
        item_dict = {
            "progression": progression,
            "assessment_status": "NOT ASSESSED" if item.current_level == 0 else "VERIFIED",
            "id": item.id,
            "skill_id": item.skill_id,
            "skill_name": item.skill_name,
            "stage": item.stage,
            "priority_order": item.priority_order,
            "current_level": item.current_level or None,
            "target_level": item.target_level,
            "gap": item.gap if item.current_level else None,
            "estimated_hours": item.estimated_hours,
            "completed_hours": item.completed_hours,
            "status": item.status,
            "is_hidden": item.is_hidden,
            "skip_justification": item.skip_justification,
            "resource": {
                "id": item.resource_id,
                "title": item.resource_title,
                "url": item.resource_url,
            } if item.resource_title else None,
            "started_at": item.started_at.isoformat() if item.started_at else None,
            "completed_at": item.completed_at.isoformat() if item.completed_at else None,
        }
        if item.stage in stages_dict:
            stages_dict[item.stage].append(item_dict)
        else:
            stages_dict.setdefault(item.stage, []).append(item_dict)

    return {
        "id": plan.id,
        "plan_uid": plan.plan_uid,
        "employee_id": plan.employee_id,
        "company_id": plan.company_id,
        "title": plan.title,
        "plan_type": plan.plan_type,
        "target_role_id": plan.target_role_id,
        "target_role_title": plan.target_role_title,
        "is_active_primary": plan.is_active_primary,
        "status": plan.status,
        "total_estimated_hours": plan.total_estimated_hours,
        "daily_commitment_minutes": plan.daily_commitment_minutes,
        "progress_percent": plan.progress_percent,
        "generation_source": plan.generation_source,
        "ai_model_used": plan.ai_model_used,
        "prompt_version": plan.prompt_version,
        "target_completion_date": plan.target_completion_date.isoformat() if plan.target_completion_date else None,
        "activated_at": plan.activated_at.isoformat() if plan.activated_at else None,
        "completed_at": plan.completed_at.isoformat() if plan.completed_at else None,
        "created_at": plan.created_at.isoformat(),
        "stages": stages_dict,
        "items_count": len(items),
        "tasks_summary": {
            "total": len(tasks),
            "pending": sum(1 for t in tasks if t.status == "pending"),
            "completed": sum(1 for t in tasks if t.status == "completed"),
            "skipped": sum(1 for t in tasks if t.status == "skipped"),
        },
    }


def list_employee_learning_plans(
    db: Session,
    employee_id: str,
    *,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
    manager_employee_id: str | None = None,
) -> list[dict[str, Any]]:
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee '{employee_id}' not found",
        )

    if scoped_company_id is not None and emp.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employee belongs to a different organisation",
        )
    if only_employee_id is not None and emp.id != only_employee_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employees may only view their own plans",
        )
    if (
        manager_employee_id is not None
        and emp.manager_id != manager_employee_id
        and emp.id != manager_employee_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: managers may only view their team members' plans",
        )

    plans = db.execute(
        select(LearningPlan)
        .where(LearningPlan.employee_id == employee_id)
        .order_by(LearningPlan.is_active_primary.desc(), LearningPlan.created_at.desc())
    ).scalars().all()

    return [
        {
            "id": p.id,
            "plan_uid": p.plan_uid,
            "employee_id": p.employee_id,
            "company_id": p.company_id,
            "title": p.title,
            "plan_type": p.plan_type,
            "target_role_id": p.target_role_id,
            "target_role_title": p.target_role_title,
            "is_active_primary": p.is_active_primary,
            "status": p.status,
            "total_estimated_hours": p.total_estimated_hours,
            "daily_commitment_minutes": p.daily_commitment_minutes,
            "progress_percent": p.progress_percent,
            "target_completion_date": p.target_completion_date.isoformat() if p.target_completion_date else None,
            "created_at": p.created_at.isoformat(),
        }
        for p in plans
    ]


def set_active_primary_plan(
    db: Session,
    plan_id: int,
    *,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
) -> dict[str, Any]:
    plan = db.get(LearningPlan, plan_id)
    if plan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LearningPlan '{plan_id}' not found",
        )

    if scoped_company_id is not None and plan.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: plan belongs to another organisation",
        )
    if only_employee_id is not None and plan.employee_id != only_employee_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: cannot activate another employee's plan",
        )

    # Deactivate other plans for this employee
    prior_plans = db.execute(
        select(LearningPlan).where(
            LearningPlan.employee_id == plan.employee_id,
            LearningPlan.id != plan.id,
        )
    ).scalars().all()
    for p in prior_plans:
        p.is_active_primary = False

    plan.is_active_primary = True
    plan.activated_at = datetime.now(timezone.utc)
    if plan.status == "draft":
        plan.status = "in_progress"

    db.commit()
    db.refresh(plan)
    return get_learning_plan_details(db, plan.id)


def update_plan_item_status(
    db: Session,
    plan_id: int,
    item_id: int,
    new_status: str,
    *,
    skip_justification: str | None = None,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
) -> dict[str, Any]:
    item = db.get(LearningPlanItem, item_id)
    if item is None or item.plan_id != plan_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LearningPlanItem '{item_id}' not found in plan '{plan_id}'",
        )

    plan = item.plan
    if scoped_company_id is not None and plan.company_id != scoped_company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    if only_employee_id is not None and plan.employee_id != only_employee_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    valid_statuses = ("not_started", "in_progress", "completed", "skipped")
    if new_status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status '{new_status}'. Must be one of {valid_statuses}",
        )

    now = datetime.now(timezone.utc)
    item.status = new_status
    if new_status == "in_progress" and item.started_at is None:
        item.started_at = now
    elif new_status == "completed":
        item.completed_at = now
        item.completed_hours = item.estimated_hours
    elif new_status == "skipped":
        item.skip_justification = skip_justification or "Skipped by employee / manager request"

    # Recalculate plan progress
    all_items = db.execute(
        select(LearningPlanItem).where(LearningPlanItem.plan_id == plan.id)
    ).scalars().all()

    active_items = [i for i in all_items if i.status != "skipped"]
    total_est = sum(i.estimated_hours for i in active_items)
    done_hours = sum(min(i.completed_hours, i.estimated_hours) for i in active_items)

    plan.progress_percent = round((done_hours / total_est * 100) if total_est > 0 else 100.0, 1)

    if all_items and all(i.status in ("completed", "skipped") for i in all_items):
        plan.status = "completed"
        plan.completed_at = now

    db.commit()
    db.refresh(item)
    return {
        "id": item.id,
        "plan_id": item.plan_id,
        "skill_id": item.skill_id,
        "status": item.status,
        "completed_hours": item.completed_hours,
        "plan_progress_percent": plan.progress_percent,
        "plan_status": plan.status,
    }


def toggle_hide_plan_item(
    db: Session,
    plan_id: int,
    item_id: int,
    is_hidden: bool | None = None,
    *,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
) -> dict[str, Any]:
    item = db.get(LearningPlanItem, item_id)
    if not item or item.plan_id != plan_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plan item '{item_id}' not found in plan '{plan_id}'",
        )

    plan = item.plan
    if scoped_company_id is not None and plan.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: belongs to different organisation",
        )
    if only_employee_id is not None and plan.employee_id != only_employee_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employees may only modify their own plan",
        )

    if is_hidden is None:
        item.is_hidden = not item.is_hidden
    else:
        item.is_hidden = is_hidden

    db.commit()
    db.refresh(item)
    return {
        "id": item.id,
        "plan_id": item.plan_id,
        "skill_id": item.skill_id,
        "skill_name": item.skill_name,
        "is_hidden": item.is_hidden,
        "status": item.status,
    }



def record_task_completion(
    db: Session, task: LearningTask, actual_minutes_spent: int | None = None, notes: str | None = None,
) -> tuple[LearningPlan, LearningPlanItem, LearningActivity]:
    plan = db.get(LearningPlan, task.plan_id, with_for_update=True, populate_existing=True)
    item = db.get(LearningPlanItem, task.plan_item_id, populate_existing=True)
    minutes = actual_minutes_spent if (actual_minutes_spent is not None and actual_minutes_spent > 0) else task.estimated_minutes
    now = datetime.now(timezone.utc)

    task.status = "completed"
    task.progress_percent = 100
    task.actual_minutes_spent = minutes
    task.completed_at = now

    # Update item completed hours
    item.completed_hours = min(item.estimated_hours, round(item.completed_hours + (minutes / 60.0), 2))
    if item.status == "not_started":
        item.status = "in_progress"
        item.started_at = now
    if item.completed_hours >= item.estimated_hours:
        item.status = "completed"
        item.completed_at = now

    # Recalculate plan progress
    db.flush()
    all_items = db.execute(
        select(LearningPlanItem).where(LearningPlanItem.plan_id == plan.id)
    ).scalars().all()
    active_items = [i for i in all_items if i.status != "skipped"]
    total_est = sum(i.estimated_hours for i in active_items)
    done_hours = sum(min(i.completed_hours, i.estimated_hours) for i in active_items)
    plan.progress_percent = round((done_hours / total_est * 100) if total_est > 0 else 100.0, 1)

    if all_items and all(i.status in ("completed", "skipped") for i in all_items):
        plan.status = "completed"
        plan.completed_at = now

    # Record learning activity & update streaks!
    activity, _ = record_learning_activity(
        db,
        employee_id=task.employee_id,
        activity_type="task_completed",
        minutes_spent=minutes,
        task_id=task.id,
        plan_id=plan.id,
        activity_date=date.today(),
        metadata_json={
            "task_title": task.title,
            "skill_id": task.skill_id,
            "notes": notes,
        },
    )

    return plan, item, activity


def complete_learning_task(
    db: Session,
    task_id: int,
    *,
    actual_minutes_spent: int | None = None,
    notes: str | None = None,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
) -> dict[str, Any]:
    task = db.get(LearningTask, task_id, with_for_update=True)
    if task is None:
        raise HTTPException(status_code=404, detail=f"LearningTask '{task_id}' not found")
    if scoped_company_id is not None and task.plan.company_id != scoped_company_id:
        raise HTTPException(status_code=403, detail="Access denied")
    if only_employee_id is not None and task.employee_id != only_employee_id:
        raise HTTPException(status_code=403, detail="Access denied")
    if task.status == "completed":
        raise HTTPException(409, "This learning task is already complete")
    if task.assigned_by or task.status == "submitted":
        raise HTTPException(409, "Submit assigned work for manager review")

    plan, item, activity = record_task_completion(db, task, actual_minutes_spent, notes)
    db.commit()
    db.refresh(task)

    streak_summary = get_employee_streak_summary(db, task.employee_id)

    return {
        "task": {
            "id": task.id,
            "task_uid": task.task_uid,
            "title": task.title,
            "status": task.status,
            "actual_minutes_spent": task.actual_minutes_spent,
            "completed_at": task.completed_at.isoformat() if task.completed_at else None,
        },
        "item": {
            "id": item.id,
            "status": item.status,
            "completed_hours": item.completed_hours,
        },
        "plan": {
            "id": plan.id,
            "progress_percent": plan.progress_percent,
            "status": plan.status,
        },
        "activity": {
            "activity_uid": activity.activity_uid,
            "minutes_spent": activity.minutes_spent,
        },
        "streak": streak_summary,
    }


def skip_learning_task(
    db: Session,
    task_id: int,
    *,
    reason: str | None = None,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
) -> dict[str, Any]:
    task = db.get(LearningTask, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LearningTask '{task_id}' not found",
        )

    plan = task.plan
    if scoped_company_id is not None and plan.company_id != scoped_company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    if only_employee_id is not None and task.employee_id != only_employee_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    task.status = "skipped"
    task.skip_reason = reason or "Skipped by employee"
    db.commit()
    db.refresh(task)

    return {
        "id": task.id,
        "task_uid": task.task_uid,
        "status": task.status,
        "skip_reason": task.skip_reason,
    }


def adaptive_reschedule_tasks(
    db: Session,
    employee_id: str,
    *,
    new_start_date: date | None = None,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
) -> dict[str, Any]:
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee '{employee_id}' not found",
        )

    if scoped_company_id is not None and emp.company_id != scoped_company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    if only_employee_id is not None and emp.id != only_employee_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    today = date.today()
    start = new_start_date or today

    # Find pending tasks that are overdue (scheduled_date < start)
    overdue_tasks = db.execute(
        select(LearningTask)
        .where(
            LearningTask.employee_id == employee_id,
            LearningTask.status == "pending",
            LearningTask.scheduled_date < start,
        )
        .order_by(LearningTask.scheduled_date.asc(), LearningTask.order_in_day.asc())
    ).scalars().all()

    if not overdue_tasks:
        return {
            "rescheduled_count": 0,
            "message": "No overdue tasks to reschedule",
            "rescheduled_tasks": [],
        }

    # Reschedule forward starting from `start`
    current_schedule_date = start
    rescheduled_records = []

    for idx, t in enumerate(overdue_tasks):
        t.scheduled_date = current_schedule_date
        t.due_date = current_schedule_date
        rescheduled_records.append({
            "task_id": t.id,
            "title": t.title,
            "new_scheduled_date": current_schedule_date.isoformat(),
        })
        # Spread tasks across consecutive days (1-2 per day)
        if (idx + 1) % 2 == 0:
            current_schedule_date += timedelta(days=1)

    db.commit()
    return {
        "rescheduled_count": len(overdue_tasks),
        "message": f"Successfully rescheduled {len(overdue_tasks)} overdue tasks",
        "rescheduled_tasks": rescheduled_records,
    }


def get_daily_tasks(
    db: Session,
    employee_id: str,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
    status_filter: str | None = None,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
) -> list[dict[str, Any]]:
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee '{employee_id}' not found",
        )

    if scoped_company_id is not None and emp.company_id != scoped_company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    if only_employee_id is not None and emp.id != only_employee_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    s_date = start_date or date.today()
    e_date = end_date or (s_date + timedelta(days=7))

    stmt = select(LearningTask).where(
        LearningTask.employee_id == employee_id,
        LearningTask.scheduled_date >= s_date,
        LearningTask.scheduled_date <= e_date,
    )
    if status_filter:
        stmt = stmt.where(LearningTask.status == status_filter)

    stmt = stmt.order_by(LearningTask.scheduled_date.asc(), LearningTask.order_in_day.asc())
    tasks = db.execute(stmt).scalars().all()

    return [
        {
            "id": t.id,
            "task_uid": t.task_uid,
            "plan_id": t.plan_id,
            "plan_item_id": t.plan_item_id,
            "skill_id": t.skill_id,
            "title": t.title,
            "description": t.description,
            "task_type": t.task_type,
            "estimated_minutes": t.estimated_minutes,
            "actual_minutes_spent": t.actual_minutes_spent,
            "scheduled_date": t.scheduled_date.isoformat(),
            "due_date": t.due_date.isoformat(),
            "status": t.status,
            "completed_at": t.completed_at.isoformat() if t.completed_at else None,
            "skip_reason": t.skip_reason,
        }
        for t in tasks
    ]
