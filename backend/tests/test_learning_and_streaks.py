from __future__ import annotations

import os
import uuid
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session, sessionmaker

from app.auth import create_access_token, hash_password
from app.database import get_db
from app.main import app
from app.models import (
    Company,
    Employee,
    EmployeeSkillAssessment,
    EmployeeStreak,
    JobRole,
    LearningActivity,
    LearningPlan,
    LearningPlanItem,
    LearningResource,
    LearningTask,
    Skill,
    User,
)
from app.services.learning_engine import (
    adaptive_reschedule_tasks,
    complete_learning_task,
    generate_daily_tasks,
    generate_learning_roadmap,
    get_learning_plan_details,
    list_employee_learning_plans,
    set_active_primary_plan,
    update_plan_item_status,
)
from app.services.streak_engine import (
    get_activity_heatmap,
    get_employee_streak_summary,
    record_learning_activity,
)


@pytest.fixture(scope="module")
def test_db_session():
    test_db_url = os.getenv(
        "TEST_DATABASE_URL",
        "postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap_test",
    )
    engine = create_engine(test_db_url, pool_pre_ping=True)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="module")
def client(test_db_session: Session):
    def override_get_db():
        try:
            yield test_db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture(scope="module", autouse=True)
def seed_learning_data(test_db_session: Session):
    db = test_db_session

    # Seed an official curated resource for Java
    res_java = db.query(LearningResource).filter(LearningResource.resource_uid == "res_java_core").first()
    if not res_java:
        res_java = LearningResource(
            resource_uid="res_java_core",
            title="Modern Java & Microservices Fundamentals",
            resource_type="course",
            url="https://learn.abctech.internal/courses/java-microservices",
            skill_id="S013",
            skill_name="Java",
            target_level=4,
            estimated_minutes=180,
            difficulty="intermediate",
            is_official=True,
        )
        db.add(res_java)

    # Seed assessment for E001 on Java (S013): level 2 (Required: 4, Gap: 2)
    asmt_e001 = db.query(EmployeeSkillAssessment).filter(
        EmployeeSkillAssessment.employee_id == "E001",
        EmployeeSkillAssessment.skill_id == "S013",
    ).first()
    if not asmt_e001:
        asmt_e001 = EmployeeSkillAssessment(
            assessment_uid="asmt_e001_s013_test",
            company_id="C001",
            employee_id="E001",
            skill_id="S013",
            assessed_level=2,
            provenance="Manager assessed",
            assessor_name="Engineering Manager",
            assessed_on=date(2025, 1, 15),
            source_system="hrms",
        )
        db.add(asmt_e001)

    # Seed Users for API testing
    u_e001 = db.query(User).filter(User.email == "rahul.test@abctech.internal").first()
    if not u_e001:
        u_e001 = User(
            email="rahul.test@abctech.internal",
            hashed_password=hash_password("password123"),
            full_name="Rahul Sharma",
            role="employee",
            company_id="C001",
            employee_id="E001",
            is_active=True,
        )
        db.add(u_e001)

    u_e003 = db.query(User).filter(User.email == "maya.test@medicore.internal").first()
    if not u_e003:
        u_e003 = User(
            email="maya.test@medicore.internal",
            hashed_password=hash_password("password123"),
            full_name="Maya Patel",
            role="employee",
            company_id="C002",
            employee_id="E003",
            is_active=True,
        )
        db.add(u_e003)

    db.commit()


def test_roadmap_generation_and_staging(test_db_session: Session):
    db = test_db_session

    # Clean existing test plans for E001 to ensure pristine 0.0% starting state
    db.execute(text("DELETE FROM learning_tasks WHERE employee_id = 'E001'"))
    db.execute(text("DELETE FROM learning_plan_items WHERE plan_id IN (SELECT id FROM learning_plans WHERE employee_id = 'E001')"))
    db.execute(text("DELETE FROM learning_plans WHERE employee_id = 'E001'"))
    db.commit()

    plan_data = generate_learning_roadmap(
        db,
        employee_id="E001",
        target_role_id="R004",  # Backend Developer
        daily_commitment_minutes=30,
        plan_type="role_elevation",
    )

    assert plan_data["employee_id"] == "E001"
    assert plan_data["target_role_id"] == "R004"
    assert plan_data["is_active_primary"] is True
    assert plan_data["status"] == "in_progress"
    assert plan_data["progress_percent"] == 0.0
    assert plan_data["total_estimated_hours"] > 0
    assert plan_data["daily_commitment_minutes"] == 30

    stages = plan_data["stages"]
    # Verify stages grouping exists
    assert "Immediate / Prerequisites" in stages or "Core Role Skills" in stages

    # Check that Java item is in the plan with gap=2 (4 - 2)
    all_items = []
    for s_items in stages.values():
        all_items.extend(s_items)

    java_item = next((i for i in all_items if i["skill_name"] == "Java"), None)
    assert java_item is not None
    assert java_item["target_level"] == 4
    assert java_item["current_level"] == 2
    assert java_item["gap"] == 2
    assert java_item["resource"] is not None
    assert "Java & Microservices" in java_item["resource"]["title"]

    # Initial daily tasks generated
    tasks_summary = plan_data["tasks_summary"]
    assert tasks_summary["total"] > 0
    assert tasks_summary["pending"] > 0


def test_roadmap_activation_and_item_lifecycle(test_db_session: Session):
    db = test_db_session

    # Generate a second plan for E001
    plan2_data = generate_learning_roadmap(
        db,
        employee_id="E001",
        target_role_id="R004",
        daily_commitment_minutes=45,
    )
    plan1_id = plan2_data["id"] - 1
    plan2_id = plan2_data["id"]

    # Plan 2 is now active, Plan 1 is deactivated
    p1 = get_learning_plan_details(db, plan1_id)
    p2 = get_learning_plan_details(db, plan2_id)
    assert p2["is_active_primary"] is True
    assert p1["is_active_primary"] is False

    # Reactivate Plan 1
    reactivated = set_active_primary_plan(db, plan1_id)
    assert reactivated["is_active_primary"] is True
    p2_check = get_learning_plan_details(db, plan2_id)
    assert p2_check["is_active_primary"] is False

    # Update item status to completed
    all_items = [item for s_items in reactivated["stages"].values() for item in s_items]
    assert len(all_items) > 0
    item_id = all_items[0]["id"]

    updated = update_plan_item_status(db, plan1_id, item_id, "completed")
    assert updated["status"] == "completed"
    assert updated["completed_hours"] > 0
    assert updated["plan_progress_percent"] > 0.0


def test_task_completion_and_streak_accumulation(test_db_session: Session):
    db = test_db_session

    plans = list_employee_learning_plans(db, "E001")
    active_plan = next(p for p in plans if p["is_active_primary"])

    tasks = db.query(LearningTask).filter(
        LearningTask.plan_id == active_plan["id"],
        LearningTask.status == "pending",
    ).order_by(LearningTask.scheduled_date.asc()).all()
    assert len(tasks) > 0

    first_task = tasks[0]

    # Complete task
    res = complete_learning_task(
        db,
        task_id=first_task.id,
        actual_minutes_spent=35,
        notes="Mastered connection pooling and ORM queries",
    )

    assert res["task"]["status"] == "completed"
    assert res["task"]["actual_minutes_spent"] == 35
    assert res["activity"]["minutes_spent"] == 35

    streak_info = res["streak"]
    assert streak_info["total_minutes_learned"] >= 35
    assert streak_info["current_streak"] >= 1
    assert streak_info["longest_streak"] >= 1
    assert streak_info["is_active_today"] is True


def test_streak_engine_calendar_progression(test_db_session: Session):
    db = test_db_session
    emp_id = "E002"  # Priya Nair

    # Clean up any prior test records for E002 to ensure a fresh calendar simulation
    db.query(LearningActivity).filter(LearningActivity.employee_id == emp_id).delete()
    db.query(EmployeeStreak).filter(EmployeeStreak.employee_id == emp_id).delete()
    db.commit()

    day1 = date(2026, 11, 10)
    day2 = date(2026, 11, 11)
    day3 = date(2026, 11, 12)
    day5 = date(2026, 11, 14)  # Gap of 1 day (day4 missed) -> freeze handles it
    day8 = date(2026, 11, 17)  # Gap of 2 days (day6 & 7 missed, 0 freezes left) -> resets to 1

    # Day 1: 30 minutes
    _, s1 = record_learning_activity(db, emp_id, "study_session", 30, activity_date=day1)
    assert s1.current_streak == 1
    assert s1.longest_streak >= 1
    assert s1.total_active_days >= 1

    # Day 1: Same day additional activity (does NOT double-increment streak)
    prev_streak = s1.current_streak
    _, s1_same = record_learning_activity(db, emp_id, "study_session", 20, activity_date=day1)
    assert s1_same.current_streak == prev_streak

    # Day 2: Consecutive day
    _, s2 = record_learning_activity(db, emp_id, "study_session", 30, activity_date=day2)
    assert s2.current_streak == prev_streak + 1

    # Day 3: Consecutive day
    _, s3 = record_learning_activity(db, emp_id, "study_session", 30, activity_date=day3)
    assert s3.current_streak == prev_streak + 2

    # Day 5: Missed Day 4. Streak Freeze should activate!
    _, s5 = record_learning_activity(db, emp_id, "study_session", 30, activity_date=day5)
    assert s5.streak_freeze_available == 0
    assert s5.current_streak == prev_streak + 3

    # Day 8: Missed Day 6 and Day 7 with 0 freezes available -> Streak resets to 1
    _, s8 = record_learning_activity(db, emp_id, "study_session", 30, activity_date=day8)
    assert s8.current_streak == 1
    assert s8.longest_streak >= prev_streak + 3

    # Check Heatmap
    heatmap = get_activity_heatmap(db, emp_id, days=14)
    assert len(heatmap) == 14
    for entry in heatmap:
        assert "date" in entry
        assert "minutes" in entry
        assert "intensity" in entry


def test_adaptive_rescheduling_of_overdue_tasks(test_db_session: Session):
    db = test_db_session
    emp_id = "E001"

    # Create 3 overdue tasks in the past
    past_date = date.today() - timedelta(days=4)
    plan = db.query(LearningPlan).filter(LearningPlan.employee_id == emp_id).first()
    plan_item = db.query(LearningPlanItem).filter(LearningPlanItem.plan_id == plan.id).first()

    # Clean up any leftover overdue test tasks
    db.query(LearningTask).filter(
        LearningTask.employee_id == emp_id,
        LearningTask.title.like("Overdue Task%"),
    ).delete()
    db.commit()

    run_id = uuid.uuid4().hex[:6]
    for i in range(3):
        t = LearningTask(
            task_uid=f"tsk_overdue_{run_id}_{i}",
            plan_id=plan.id,
            plan_item_id=plan_item.id,
            employee_id=emp_id,
            skill_id=plan_item.skill_id,
            title=f"Overdue Task {i}",
            task_type="reading",
            estimated_minutes=30,
            actual_minutes_spent=0,
            scheduled_date=past_date,
            due_date=past_date,
            status="pending",
            order_in_day=i + 1,
        )
        db.add(t)
    db.commit()

    # Run adaptive rescheduling
    result = adaptive_reschedule_tasks(db, emp_id, new_start_date=date.today())
    assert result["rescheduled_count"] >= 3

    # Verify none of the pending tasks are in the past now
    pending_tasks = (
        db.query(LearningTask)
        .filter(LearningTask.employee_id == emp_id, LearningTask.status == "pending")
        .all()
    )
    for pt in pending_tasks:
        assert pt.scheduled_date >= date.today()


def test_learning_api_endpoints_and_rbac(client: TestClient, test_db_session: Session):
    db = test_db_session
    u_e001 = db.query(User).filter(User.email == "rahul.test@abctech.internal").first()
    u_e003 = db.query(User).filter(User.email == "maya.test@medicore.internal").first()

    token_e001 = create_access_token(u_e001)
    token_e003 = create_access_token(u_e003)

    headers_e001 = {"Authorization": f"Bearer {token_e001}"}
    headers_e003 = {"Authorization": f"Bearer {token_e003}"}

    # 1. E001 lists own roadmaps
    resp = client.get("/api/v1/learning/roadmaps", headers=headers_e001)
    assert resp.status_code == 200
    plans = resp.json()
    assert len(plans) >= 1
    e001_plan_id = plans[0]["id"]

    # 2. E003 (MediCore C002) tries to access E001's (ABC Tech C001) roadmap -> 403 Forbidden
    resp_cross = client.get(f"/api/v1/learning/roadmaps/{e001_plan_id}", headers=headers_e003)
    assert resp_cross.status_code == 403

    # 3. E001 gets daily tasks
    resp_tasks = client.get("/api/v1/learning/tasks/daily", headers=headers_e001)
    assert resp_tasks.status_code == 200
    tasks = resp_tasks.json()
    assert len(tasks) > 0

    # 4. E001 gets streak summary
    resp_streak = client.get("/api/v1/learning/streaks", headers=headers_e001)
    assert resp_streak.status_code == 200
    streak_data = resp_streak.json()
    assert "current_streak" in streak_data
    assert "badges" in streak_data

    # 5. E001 gets heatmap
    resp_heat = client.get("/api/v1/learning/activity-heatmap?days=30", headers=headers_e001)
    assert resp_heat.status_code == 200
    assert len(resp_heat.json()) == 30
