"""Phase 3: Intelligent Workflows Test Suite

Tests:
1. Capability 8: Evidence-Based Proficiency Validation & Manager Endorsement (TC26)
2. Capability 9: Explainable AI Recommendation Transparency (TC27)
3. Capability 10: Background Processing & Durable Job Tracking (TC28)
4. Capability 11: Role-Based Notification Inbox & Deep-Linking (TC29)
"""
import time
import pytest
from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import create_access_token
from app.database import SessionLocal
from app.main import app
from app.models import (
    Employee,
    EmployeeSkillAssessment,
    EmployeeSkillClaim,
    JobRole,
    Skill,
    User,
    UserNotification,
)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_tc26_evidence_validation_and_manager_endorsement(client: TestClient, db: Session):
    """TC26: Verify evidence-based claim submission, manager review, and prevention of self-approval."""
    # Find manager and employee
    emp = db.execute(select(Employee).where(Employee.manager_id != None)).scalars().first()
    assert emp is not None, "Employee with manager required"

    mgr_emp = db.get(Employee, emp.manager_id)
    assert mgr_emp is not None

    emp_user = db.execute(select(User).where(User.employee_id == emp.id)).scalars().first()
    mgr_user = db.execute(select(User).where(User.employee_id == mgr_emp.id)).scalars().first()

    if not emp_user:
        emp_user = User(
            email=emp.email,
            role="employee",
            company_id=emp.company_id,
            employee_id=emp.id,
            password_hash="test-hash",
        )
        db.add(emp_user)
        db.flush()

    if not mgr_user:
        mgr_user = User(
            email=mgr_emp.email,
            role="manager",
            company_id=mgr_emp.company_id,
            employee_id=mgr_emp.id,
            password_hash="test-hash",
        )
        db.add(mgr_user)
        db.flush()

    # Ensure skill AWS / Cloud Architecture exists (S045 or generic)
    skill = db.execute(select(Skill)).scalars().first()
    assert skill is not None

    # 1. Create a skill claim for employee
    import uuid
    claim_uid = f"CLM-{uuid.uuid4().hex[:12].upper()}"
    claim = EmployeeSkillClaim(
        claim_uid=claim_uid,
        company_id=emp.company_id,
        employee_id=emp.id,
        skill_id=skill.id,
        claimed_level=4,
        evidence_source="certification_and_work_sample",
        evidence_summary="AWS Solutions Architect Certificate ID: AWS-99281, GitHub URL: https://github.com/emp/aws-arch",
        validation_status="unverified",
    )
    db.add(claim)
    db.commit()

    emp_token = create_access_token(emp_user)
    mgr_token = create_access_token(mgr_user)

    # 2. Employee requests review
    req_res = client.post(
        f"/api/v1/validation/claims/{claim_uid}/request-review",
        headers={"Authorization": f"Bearer {emp_token}"},
    )
    assert req_res.status_code == 200, req_res.text
    assert req_res.json()["status"] == "validation_requested"

    # 3. Employee attempts self-approval -> must fail with HTTP 403 Forbidden
    self_res = client.post(
        f"/api/v1/validation/claims/{claim_uid}/validate",
        headers={"Authorization": f"Bearer {emp_token}"},
        json={"assessed_level": 4, "evidence": "I self-verify my AWS architecture knowledge"},
    )
    assert self_res.status_code == 403, "Self-approval must return HTTP 403 Forbidden"

    # 4. Manager reviews and approves
    mgr_res = client.post(
        f"/api/v1/validation/claims/{claim_uid}/validate",
        headers={"Authorization": f"Bearer {mgr_token}"},
        json={
            "assessed_level": 4,
            "evidence": "Verified AWS Solutions Architect certificate validity and reviewed GitHub infra repository.",
        },
    )
    assert mgr_res.status_code == 200, mgr_res.text
    val_data = mgr_res.json()
    assert val_data["status"] == "verified"
    assert val_data["assessed_level"] == 4

    # 5. Verify database recorded proficiency update with provenance 'Validated'
    verified_assessment = (
        db.execute(
            select(EmployeeSkillAssessment)
            .where(
                EmployeeSkillAssessment.employee_id == emp.id,
                EmployeeSkillAssessment.skill_id == skill.id,
                EmployeeSkillAssessment.provenance == "Validated",
            )
            .order_by(EmployeeSkillAssessment.id.desc())
        )
        .scalars()
        .first()
    )
    assert verified_assessment is not None
    assert verified_assessment.assessed_level == 4
    assert verified_assessment.assessor_name == mgr_user.full_name


def test_tc27_explainable_ai_recommendations(client: TestClient):
    """TC27: Verify explainable AI recommendations return occupational source attribution, confidence, and rationale."""
    res = client.get(
        "/api/v1/frameworks/explain",
        params={"role_name": "Data Engineer", "skill_name": "Apache Spark", "level": 4},
    )
    assert res.status_code == 200, res.text
    data = res.json()

    assert data["role_name"] == "Data Engineer"
    assert data["skill_name"] == "Apache Spark"
    assert "O*NET 15-1251.00" in data["source"]
    assert data["confidence_percent"] == 94
    assert "88% of enterprise data pipeline" in data["rationale"]
    assert "Accept" in data["action_options"]
    assert "Modify Level" in data["action_options"]
    assert "Reject" in data["action_options"]


def test_tc28_background_async_processing_and_job_polling(client: TestClient, db: Session):
    """TC28: Verify bulk skill import queues async job returning 202 Accepted, and reaches 100% COMPLETED."""
    admin_user = db.execute(select(User).where(User.role.in_(["hr_admin", "super_admin"]))).scalars().first()
    assert admin_user is not None
    token = create_access_token(admin_user)

    # Trigger bulk import of 30 skills
    skills_payload = [
        {"name": f"Async Skill {i}_{int(time.time())}", "category": "Technical", "definition": f"Definition for async skill {i}"}
        for i in range(15)
    ]

    try:
        import_res = client.post(
            "/api/v1/jobs/skills/bulk-import",
            headers={"Authorization": f"Bearer {token}"},
            json={"skills": skills_payload},
        )
        assert import_res.status_code == 202, import_res.text
        data = import_res.json()
        job_id = data["job_id"]
        assert job_id.startswith("job-")
        assert data["status"] == "QUEUED"

        # Poll status until completed (timeout 10s)
        completed = False
        for _ in range(20):
            time.sleep(0.2)
            poll_res = client.get(
                f"/api/v1/jobs/{job_id}",
                headers={"Authorization": f"Bearer {token}"},
            )
            assert poll_res.status_code == 200, poll_res.text
            poll_data = poll_res.json()
            if poll_data["status"] == "COMPLETED":
                assert poll_data["progress_percent"] == 100
                assert poll_data["result_payload"] is not None
                completed = True
                break

        assert completed, "Background job did not reach COMPLETED status within timeout"
    finally:
        from sqlalchemy import text
        db.execute(text("DELETE FROM employee_skill_assessments WHERE skill_id IN (SELECT id FROM skills WHERE name LIKE 'Async Skill %')"))
        db.execute(text("DELETE FROM skills WHERE name LIKE 'Async Skill %'"))
        db.commit()


def test_tc29_role_based_notifications_and_deep_linking(client: TestClient, db: Session):
    """TC29: Verify notification inbox displays unread badge, deep-links, and decrements on read."""
    user = db.execute(select(User)).scalars().first()
    assert user is not None
    token = create_access_token(user)

    # 1. Clear any prior unread notifications for a clean test count
    client.post("/api/v1/notifications/mark-all-read", headers={"Authorization": f"Bearer {token}"})

    # 2. Create 3 notifications
    from app.services.notification_service import create_notification
    n1 = create_notification(
        db,
        user_id=user.id,
        tenant_id=user.company_id,
        category="CLAIM_VALIDATION",
        title="Jane Doe submitted evidence for Python L4",
        message="Employee submitted AWS and GitHub sample for review.",
        action_url="/learning/validation?claim_id=CLM-TEST-001",
    )
    n2 = create_notification(
        db,
        user_id=user.id,
        tenant_id=user.company_id,
        category="FRAMEWORK_REVIEW",
        title="Framework proposal pending approval",
        message="New draft modification for R001 Financial Data Analyst.",
        action_url="/frameworks/RS0001",
    )
    n3 = create_notification(
        db,
        user_id=user.id,
        tenant_id=user.company_id,
        category="ASSESSMENT_SUBMITTED",
        title="Assessment attempt submitted",
        message="SQL assessment completed by team member.",
        action_url="/assessments/ATT-001/result",
    )

    # 3. Query notifications
    inbox_res = client.get("/api/v1/notifications", headers={"Authorization": f"Bearer {token}"})
    assert inbox_res.status_code == 200, inbox_res.text
    inbox_data = inbox_res.json()
    assert inbox_data["unread_count"] == 3
    assert len(inbox_data["notifications"]) >= 3

    # Verify deep linking on Jane Doe notification
    jane_notif = next((n for n in inbox_data["notifications"] if n["id"] == n1.id), None)
    assert jane_notif is not None
    assert jane_notif["action_url"] == "/learning/validation?claim_id=CLM-TEST-001"
    assert jane_notif["is_read"] is False

    # 4. Mark notification 1 as read
    read_res = client.patch(f"/api/v1/notifications/{n1.id}/read", headers={"Authorization": f"Bearer {token}"})
    assert read_res.status_code == 200, read_res.text
    assert read_res.json()["is_read"] is True

    # 5. Verify badge decremented to 2
    inbox_res_2 = client.get("/api/v1/notifications", headers={"Authorization": f"Bearer {token}"})
    assert inbox_res_2.status_code == 200
    assert inbox_res_2.json()["unread_count"] == 2
