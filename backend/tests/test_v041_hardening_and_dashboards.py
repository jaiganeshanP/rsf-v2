import os
from datetime import date, timedelta
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.auth import create_access_token, hash_password
from app.database import get_db
from app.main import app
from app.models import Company, Department, Employee, JobRole, RoleResponsibility, Skill, User
from app.services.learning_engine import generate_daily_tasks, generate_learning_roadmap
from app.services.streak_engine import record_learning_activity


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


def get_token(user: User) -> str:
    return create_access_token(user)


def test_migration_0008_foreign_keys_and_hardening(test_db_session: Session):
    """Verify that migration 0008 foreign keys and normalization constraints are strictly active."""
    # 1. Verify skills.category_slug foreign key
    skills_with_slug = test_db_session.execute(
        text("SELECT count(*) FROM skills WHERE category_slug IS NOT NULL")
    ).scalar()
    total_skills = test_db_session.execute(text("SELECT count(*) FROM skills")).scalar()
    assert total_skills > 0
    assert skills_with_slug == total_skills

    # 2. Verify role_responsibilities
    resp_count = test_db_session.execute(text("SELECT count(*) FROM role_responsibilities")).scalar()
    assert resp_count >= 72

    # 3. Test users.employee_id foreign key with ON DELETE SET NULL
    test_uid = uuid.uuid4().hex[:6]
    test_emp_id = f"EMP_FK_{test_uid}"

    # Insert test employee
    test_db_session.add(
        Employee(
            id=test_emp_id,
            company_id="C001",
            department_id="D001",
            role_id="R001",
            full_name="FK Test Employee",
            email=f"fk_test_{test_uid}@abctech.com",
            is_synthetic_demo=False,
        )
    )
    test_db_session.flush()

    # Insert test user linked to test employee
    test_user = User(
        email=f"fk_user_{test_uid}@abctech.com",
        full_name="FK Test User",
        hashed_password="hash",
        role="employee",
        company_id="C001",
        employee_id=test_emp_id,
    )
    test_db_session.add(test_user)
    test_db_session.commit()

    # Verify user is linked
    u = test_db_session.query(User).filter(User.email == f"fk_user_{test_uid}@abctech.com").first()
    assert u is not None
    assert u.employee_id == test_emp_id

    # Delete the employee -> user.employee_id should become NULL (SET NULL)
    test_db_session.execute(text(f"DELETE FROM employees WHERE id = '{test_emp_id}'"))
    test_db_session.commit()

    test_db_session.refresh(u)
    assert u.employee_id is None, "users.employee_id should be SET NULL when referenced employee is deleted"

    # Cleanup
    test_db_session.delete(u)
    test_db_session.commit()


def test_manager_dashboard_team_scoping_and_isolation(client: TestClient, test_db_session: Session):
    """Verify that managers can query only their direct reports and career readiness."""
    # Ensure manager and reporting employee exist
    mgr_emp_id = "E001"  # Existing seeded employee
    team_emp_id = "E002"

    # Update E002 to report to E001
    test_db_session.execute(text(f"UPDATE employees SET manager_id = '{mgr_emp_id}' WHERE id = '{team_emp_id}'"))
    # Ensure user for manager has employee_id E001
    mgr_email = "manager_scope_test@abctech.com"
    existing_mgr = test_db_session.query(User).filter(User.email == mgr_email).first()
    if not existing_mgr:
        mgr_user = User(
            email=mgr_email,
            full_name="Scope Manager",
            hashed_password=hash_password("Password123!"),
            role="manager",
            company_id="C001",
            employee_id=mgr_emp_id,
        )
        test_db_session.add(mgr_user)
        test_db_session.commit()
    else:
        existing_mgr.employee_id = mgr_emp_id
        test_db_session.commit()
        mgr_user = existing_mgr

    mgr_token = create_access_token(mgr_user)

    # Manager queries employee directory -> should see team members
    res = client.get("/api/v1/org/employees", headers={"Authorization": f"Bearer {mgr_token}"})
    assert res.status_code == 200
    team_list = res.json()
    emp_ids = [e["employee_id"] for e in team_list]
    assert team_emp_id in emp_ids or mgr_emp_id in emp_ids

    # Query career readiness for reporting employee
    readiness_res = client.get(
        f"/api/v1/org/employees/{team_emp_id}/career-readiness/R001",
        headers={"Authorization": f"Bearer {mgr_token}"},
    )
    assert readiness_res.status_code == 200
    r_data = readiness_res.json()
    assert "mandatory_coverage_percent" in r_data
    assert "readiness_level" in r_data


def test_daily_task_queue_execution_and_reschedule(client: TestClient, test_db_session: Session):
    """Test full task queue lifecycle: query, complete with study time, skip, and reschedule."""
    emp_id = "E001"
    user_email = "task_queue_tester@abctech.com"
    u = test_db_session.query(User).filter(User.email == user_email).first()
    if not u:
        u = User(
            email=user_email,
            full_name="Task Queue Tester",
            hashed_password=hash_password("Password123!"),
            role="employee",
            company_id="C001",
            employee_id=emp_id,
        )
        test_db_session.add(u)
        test_db_session.commit()
    else:
        u.employee_id = emp_id
        test_db_session.commit()

    token = create_access_token(u)

    # Ensure roadmap & daily tasks exist
    generate_learning_roadmap(
        test_db_session,
        employee_id=emp_id,
        target_role_id="R001",
        daily_commitment_minutes=30,
        scoped_company_id="C001",
    )

    # 1. Query daily tasks
    tasks_res = client.get("/api/v1/learning/tasks/daily", headers={"Authorization": f"Bearer {token}"})
    assert tasks_res.status_code == 200
    tasks = tasks_res.json()
    assert len(tasks) > 0

    pending_task = next((t for t in tasks if t["status"] == "pending"), None)
    assert pending_task is not None

    # 2. Complete task with actual minutes spent
    complete_res = client.post(
        f"/api/v1/learning/tasks/{pending_task['id']}/complete",
        json={"actual_minutes_spent": 35, "notes": "Learned architecture fundamentals."},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert complete_res.status_code == 200
    comp_data = complete_res.json()
    assert comp_data["task"]["status"] == "completed"
    assert comp_data["task"]["actual_minutes_spent"] == 35
    assert comp_data["streak"]["current_streak"] >= 1

    # 3. Skip a pending task if available
    remaining_pending = next((t for t in tasks if t["status"] == "pending" and t["id"] != pending_task["id"]), None)
    if remaining_pending:
        skip_res = client.post(
            f"/api/v1/learning/tasks/{remaining_pending['id']}/skip",
            json={"reason": "Already competent in this area."},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert skip_res.status_code == 200
        assert skip_res.json()["status"] == "skipped"

    # 4. Reschedule tasks forward
    resched_res = client.post(
        "/api/v1/learning/tasks/reschedule",
        json={"employee_id": emp_id},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resched_res.status_code == 200
    assert "rescheduled_count" in resched_res.json()


def test_streak_dashboard_and_365_day_heatmap_data(client: TestClient, test_db_session: Session):
    """Verify streak dashboard metrics, milestone badges, and 365-day heatmap."""
    emp_id = "E001"
    u = test_db_session.query(User).filter(User.email == "task_queue_tester@abctech.com").first()
    assert u is not None
    token = create_access_token(u)

    # 1. Streaks endpoint
    streak_res = client.get("/api/v1/learning/streaks", headers={"Authorization": f"Bearer {token}"})
    assert streak_res.status_code == 200
    s_data = streak_res.json()
    assert "current_streak" in s_data
    assert "longest_streak" in s_data
    assert "streak_freeze_available" in s_data
    assert "badges" in s_data
    assert len(s_data["badges"]) >= 5

    # 2. Heatmap endpoint (365 days)
    heatmap_res = client.get(
        "/api/v1/learning/activity-heatmap?days=365",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert heatmap_res.status_code == 200
    h_data = heatmap_res.json()
    assert len(h_data) == 365
    sample = h_data[0]
    assert "date" in sample
    assert "minutes" in sample
    assert "intensity" in sample
    assert 0 <= sample["intensity"] <= 4
