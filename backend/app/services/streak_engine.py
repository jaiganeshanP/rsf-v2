from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Employee, EmployeeStreak, LearningActivity

DAILY_MINIMUM_LEARNING_MINUTES = 15


def get_or_create_employee_streak(db: Session, employee_id: str) -> EmployeeStreak:
    streak = db.execute(
        select(EmployeeStreak).where(EmployeeStreak.employee_id == employee_id)
    ).scalar_one_or_none()

    if streak is None:
        streak = EmployeeStreak(
            employee_id=employee_id,
            current_streak=0,
            longest_streak=0,
            last_activity_date=None,
            streak_freeze_available=1,
            total_active_days=0,
            total_minutes_learned=0,
        )
        db.add(streak)
        db.flush()
    return streak


def update_employee_streak(
    db: Session,
    employee_id: str,
    activity_date: date,
    minutes_spent: int,
    is_task_completion: bool = False,
) -> EmployeeStreak:
    streak = get_or_create_employee_streak(db, employee_id)
    streak.total_minutes_learned += max(0, minutes_spent)

    # Check total minutes learned on this activity date across all activities
    day_total_minutes = (
        db.execute(
            select(func.coalesce(func.sum(LearningActivity.minutes_spent), 0)).where(
                LearningActivity.employee_id == employee_id,
                LearningActivity.activity_date == activity_date,
            )
        ).scalar()
        or 0
    )

    # Check whether daily threshold is met (either >= 15 min total, or completed a structured task)
    meets_threshold = (day_total_minutes >= DAILY_MINIMUM_LEARNING_MINUTES) or is_task_completion

    if not meets_threshold:
        db.flush()
        return streak

    # If already counted today as active, don't double count the streak day
    if streak.last_activity_date == activity_date:
        db.flush()
        return streak

    if streak.last_activity_date is None:
        # First active day ever
        streak.current_streak = 1
        streak.longest_streak = 1
        streak.total_active_days = 1
        streak.last_activity_date = activity_date
    elif streak.last_activity_date == activity_date - timedelta(days=1):
        # Consecutive active day
        streak.current_streak += 1
        streak.longest_streak = max(streak.longest_streak, streak.current_streak)
        streak.total_active_days += 1
        streak.last_activity_date = activity_date
        # Replenish 1 streak freeze every 14 active days (max 2)
        if streak.total_active_days % 14 == 0 and streak.streak_freeze_available < 2:
            streak.streak_freeze_available += 1
    elif streak.last_activity_date < activity_date - timedelta(days=1):
        # Gap between active days
        gap_days = (activity_date - streak.last_activity_date).days
        if gap_days == 2 and streak.streak_freeze_available > 0:
            # 1 missed day covered by streak freeze
            streak.streak_freeze_available -= 1
            streak.current_streak += 1
            streak.longest_streak = max(streak.longest_streak, streak.current_streak)
            streak.total_active_days += 1
            streak.last_activity_date = activity_date
        else:
            # Streak broken, resets to 1
            streak.current_streak = 1
            streak.longest_streak = max(streak.longest_streak, streak.current_streak)
            streak.total_active_days += 1
            streak.last_activity_date = activity_date

    db.flush()
    return streak


def record_learning_activity(
    db: Session,
    employee_id: str,
    activity_type: str,
    minutes_spent: int,
    *,
    task_id: int | None = None,
    plan_id: int | None = None,
    activity_date: date | None = None,
    metadata_json: dict[str, Any] | None = None,
) -> tuple[LearningActivity, EmployeeStreak]:
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee '{employee_id}' not found",
        )

    act_date = activity_date or date.today()
    activity = LearningActivity(
        activity_uid=f"act_{uuid.uuid4().hex[:12]}",
        employee_id=employee_id,
        activity_date=act_date,
        activity_type=activity_type,
        minutes_spent=max(0, minutes_spent),
        task_id=task_id,
        plan_id=plan_id,
        metadata_json=metadata_json or {},
    )
    db.add(activity)
    db.flush()

    is_task_comp = activity_type in ("task_completed", "task_completion")
    streak = update_employee_streak(
        db,
        employee_id=employee_id,
        activity_date=act_date,
        minutes_spent=minutes_spent,
        is_task_completion=is_task_comp,
    )
    return activity, streak


def get_employee_streak_summary(db: Session, employee_id: str, *, create_if_missing: bool = True) -> dict[str, Any]:
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee '{employee_id}' not found",
        )

    streak = get_or_create_employee_streak(db, employee_id) if create_if_missing else db.scalar(select(EmployeeStreak).where(EmployeeStreak.employee_id==employee_id))
    if streak is None:
        streak=EmployeeStreak(employee_id=employee_id,current_streak=0,longest_streak=0,last_activity_date=None,streak_freeze_available=1,total_active_days=0,total_minutes_learned=0)
    today = date.today()

    # Active status today
    is_active_today = streak.last_activity_date == today

    # Weekly progress (Monday through Sunday)
    start_of_week = today - timedelta(days=today.weekday())
    weekly_active_days = (
        db.execute(
            select(func.count(func.distinct(LearningActivity.activity_date))).where(
                LearningActivity.employee_id == employee_id,
                LearningActivity.activity_date >= start_of_week,
                LearningActivity.activity_date <= today,
            )
        ).scalar()
        or 0
    )

    # Badges calculation
    badges = [
        {
            "id": "streak_3",
            "name": "Fast Starter",
            "required_streak": 3,
            "earned": streak.longest_streak >= 3,
            "description": "Completed learning 3 consecutive days",
        },
        {
            "id": "streak_7",
            "name": "Weekly Champion",
            "required_streak": 7,
            "earned": streak.longest_streak >= 7,
            "description": "Completed learning 7 consecutive days",
        },
        {
            "id": "streak_14",
            "name": "Habit Builder",
            "required_streak": 14,
            "earned": streak.longest_streak >= 14,
            "description": "Completed learning 14 consecutive days",
        },
        {
            "id": "streak_30",
            "name": "Dedicated Scholar",
            "required_streak": 30,
            "earned": streak.longest_streak >= 30,
            "description": "Completed learning 30 consecutive days",
        },
        {
            "id": "streak_100",
            "name": "Master Learner",
            "required_streak": 100,
            "earned": streak.longest_streak >= 100,
            "description": "Completed learning 100 consecutive days",
        },
    ]

    # Find next milestone
    next_milestone = None
    for b in badges:
        if not b["earned"]:
            next_milestone = {
                "name": b["name"],
                "required_streak": b["required_streak"],
                "days_remaining": max(0, b["required_streak"] - streak.current_streak),
            }
            break

    return {
        "employee_id": employee_id,
        "current_streak": streak.current_streak,
        "longest_streak": streak.longest_streak,
        "last_activity_date": streak.last_activity_date.isoformat() if streak.last_activity_date else None,
        "streak_freeze_available": streak.streak_freeze_available,
        "total_active_days": streak.total_active_days,
        "total_minutes_learned": streak.total_minutes_learned,
        "total_hours_learned": round(streak.total_minutes_learned / 60.0, 1),
        "is_active_today": is_active_today,
        "weekly_progress": {
            "days_active": weekly_active_days,
            "target_days": 5,
            "goal_met": weekly_active_days >= 5,
        },
        "next_milestone": next_milestone,
        "badges": badges,
    }


def get_activity_heatmap(
    db: Session, employee_id: str, days: int = 365
) -> list[dict[str, Any]]:
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee '{employee_id}' not found",
        )

    end_date = date.today()
    start_date = end_date - timedelta(days=days - 1)

    rows = db.execute(
        select(
            LearningActivity.activity_date,
            func.sum(LearningActivity.minutes_spent).label("total_minutes"),
            func.count(LearningActivity.id).label("activity_count"),
        )
        .where(
            LearningActivity.employee_id == employee_id,
            LearningActivity.activity_date >= start_date,
            LearningActivity.activity_date <= end_date,
        )
        .group_by(LearningActivity.activity_date)
        .order_by(LearningActivity.activity_date.asc())
    ).all()

    activity_by_date = {
        row.activity_date: (row.total_minutes or 0, row.activity_count or 0)
        for row in rows
    }

    result: list[dict[str, Any]] = []
    current = start_date
    while current <= end_date:
        minutes, count = activity_by_date.get(current, (0, 0))
        # Intensity levels: 0 (0), 1 (1-29m), 2 (30-59m), 3 (60-89m), 4 (90m+)
        if minutes == 0:
            intensity = 0
        elif minutes < 30:
            intensity = 1
        elif minutes < 60:
            intensity = 2
        elif minutes < 90:
            intensity = 3
        else:
            intensity = 4

        result.append(
            {
                "date": current.isoformat(),
                "minutes": minutes,
                "activities_count": count,
                "intensity": intensity,
            }
        )
        current += timedelta(days=1)

    return result

