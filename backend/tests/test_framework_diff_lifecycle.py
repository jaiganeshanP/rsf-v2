"""Phase 2: Framework Lifecycle & Version Freezing Test Suite

Tests:
1. Capability 5: Framework Published vs Draft Diff Engine (TC23)
2. Capability 6: Controlled Cascading Gap Recalculation upon Framework Publication (TC24)
3. Capability 7: Historical Assessment Snapshots & Version Freezing (TC25)
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.main import app
from app.auth import create_access_token
from app.models import (
    Assessment,
    AssessmentAttempt,
    AssessmentQuestion,
    AssessmentSnapshot,
    Employee,
    EmployeeSkillAssessment,
    FrameworkDraft,
    FrameworkVersionSnapshot,
    JobRole,
    LearningPlan,
    LearningPlanItem,
    RoleSkillMapping,
    Skill,
    User,
)
from app.database import SessionLocal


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


def _headers(db, email):
    user = db.scalar(select(User).where(User.email == email))
    assert user is not None
    return {"Authorization": f"Bearer {create_access_token(user)}"}


def test_tc23_framework_published_vs_draft_diff(client: TestClient, db: Session):
    """TC23: Verify side-by-side comparison between published and draft framework."""
    # 1. Clean existing draft for RS0001 if any
    draft = db.execute(select(FrameworkDraft).where(FrameworkDraft.pixel_id == "RS0001")).scalars().first()
    if draft:
        db.delete(draft)
        db.commit()

    # 2. Save a draft modification for RS0001:
    # Add "Docker" at L3, remove "SVN", change "Python" from L3 to L4
    draft_payload = {
        "skills_added": [
            {"skill_name": "Docker", "required_proficiency": 3, "requirement_type": "Role-Specific", "badge": "Added"}
        ],
        "skills_removed": [
            {"skill_name": "SVN", "badge": "Removed"}
        ],
        "skills_modified": [
            {"skill_name": "Python", "field": "required_proficiency", "published_value": 3, "draft_value": 4, "badge": "Modified"}
        ]
    }
    maker = _headers(db, "expert@finedge.demo")
    outsider = _headers(db, "hr@medicore.demo")
    assert client.post("/api/v1/frameworks/RS0001/draft", json=draft_payload).status_code == 401
    assert client.post("/api/v1/frameworks/RS0001/draft", headers=outsider, json=draft_payload).status_code == 404
    save_res = client.post("/api/v1/frameworks/RS0001/draft", headers=maker, json=draft_payload)
    assert save_res.status_code == 200, save_res.text
    saved_data = save_res.json()
    assert saved_data["status"] == "DRAFT_PENDING"

    # 3. Retrieve diff via GET /api/v1/frameworks/RS0001/diff
    diff_res = client.get("/api/v1/frameworks/RS0001/diff", headers=maker)
    assert diff_res.status_code == 200, diff_res.text
    diff_data = diff_res.json()

    # Verify sections:
    # Added: Docker (L3) with green badge "Added"
    assert len(diff_data["skills_added"]) >= 1
    added_docker = next((s for s in diff_data["skills_added"] if s["skill_name"] == "Docker"), None)
    assert added_docker is not None
    assert added_docker["required_proficiency"] == 3
    assert added_docker["badge"] == "Added"

    # Removed: SVN with red badge "Removed"
    assert len(diff_data["skills_removed"]) >= 1
    removed_svn = next((s for s in diff_data["skills_removed"] if s["skill_name"] == "SVN"), None)
    assert removed_svn is not None
    assert removed_svn["badge"] == "Removed"

    # Modified: Python (L3 -> L4) with amber badge "Modified"
    assert len(diff_data["skills_modified"]) >= 1
    mod_python = next((s for s in diff_data["skills_modified"] if s["skill_name"] == "Python"), None)
    assert mod_python is not None
    assert mod_python["field"] == "required_proficiency"
    assert mod_python["published_value"] == 3
    assert mod_python["draft_value"] == 4
    assert mod_python["badge"] == "Modified"

    # Audit metadata
    assert diff_data["author"] is not None
    assert diff_data["updated_at"] is not None


def test_tc24_cascading_recalculation_on_publication(client: TestClient, db: Session):
    """TC24: Verify publishing a framework raises requirements, updates gaps and generates learning tasks."""
    # Ensure role R001 exists and has Python
    role = db.get(JobRole, "R001")
    assert role is not None

    # Find or create John Doe employee assigned to R001
    john = db.execute(select(Employee).where(Employee.email == "john.doe@testfinedge.com")).scalars().first()
    if not john:
        john = Employee(
            id="EMP-TEST-JOHN",
            company_id=role.company_id,
            department_id=role.department_id,
            role_id=role.id,
            full_name="John Doe",
            email="john.doe@testfinedge.com",
        )
        db.add(john)
        db.flush()

    # Give John a validated assessment for Python at L3
    # Python skill_id in seed is S002
    from datetime import datetime, timezone
    python_assessment = db.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == john.id,
            EmployeeSkillAssessment.skill_id == "S002",
            EmployeeSkillAssessment.provenance == "Validated",
        )
    ).scalars().first()
    if not python_assessment:
        python_assessment = EmployeeSkillAssessment(
            assessment_uid="ESA-TEST-JOHN-001",
            company_id=role.company_id,
            employee_id=john.id,
            skill_id="S002",
            assessed_level=3,
            provenance="Validated",
            source_system="internal",
            assessed_on=datetime.now(timezone.utc).date(),
            evidence="Initial verification",
        )
        db.add(python_assessment)
        db.flush()
    else:
        python_assessment.assessed_level = 3
        db.flush()

    # Active learning plan for John
    plan = db.execute(
        select(LearningPlan).where(
            LearningPlan.employee_id == john.id,
            LearningPlan.status == "in_progress",
        )
    ).scalars().first()
    if not plan:
        plan = LearningPlan(
            plan_uid="PLAN-TEST-JOHN-001",
            employee_id=john.id,
            company_id=role.company_id,
            title="John Doe Development Plan",
            plan_type="role_elevation",
            target_role_id=role.id,
            target_role_title=role.job_title,
            is_active_primary=True,
            status="in_progress",
        )
        db.add(plan)
        db.flush()

    db.commit()

    # Create draft raising Python to L4
    maker = _headers(db, "expert@finedge.demo")
    publisher = _headers(db, "hr@finedge.demo")
    client.post("/api/v1/frameworks/RS0001/draft", headers=maker, json={
        "skills_modified": [
            {"skill_id": "S002", "skill_name": "Python", "field": "required_proficiency", "draft_value": 4}
        ]
    })

    # Publish framework
    assert client.post("/api/v1/frameworks/RS0001/publish").status_code == 401
    assert client.post("/api/v1/frameworks/RS0001/publish", headers=maker).status_code == 403
    pub_res = client.post("/api/v1/frameworks/RS0001/publish", headers=publisher)
    assert pub_res.status_code == 200, pub_res.text
    pub_data = pub_res.json()
    assert pub_data["status"] == "PUBLISHED"
    assert pub_data["snapshot_uid"] is not None

    # Check cascading recalculation results
    plan_item = db.execute(
        select(LearningPlanItem).where(
            LearningPlanItem.plan_id == plan.id,
            LearningPlanItem.skill_id == "S002",
        )
    ).scalars().first()
    assert plan_item is not None
    assert plan_item.target_level == 4
    assert plan_item.current_level == 3
    assert plan_item.gap == 1  # required 4 - validated 3 = 1


def test_tc25_historical_assessment_snapshot_freeze(client: TestClient, db: Session):
    """TC25: Verify historical assessment snapshot is frozen and unaffected by rubric updates."""
    # Find an assessment with questions
    assessment = db.execute(select(Assessment).where(Assessment.status == "active")).scalars().first()
    if not assessment:
        assessment = db.execute(select(Assessment)).scalars().first()
    if not assessment:
        pytest.skip("No assessment available for snapshot testing")

    # Find or create an attempt
    emp = db.execute(select(Employee)).scalars().first()
    attempt = db.execute(
        select(AssessmentAttempt).where(AssessmentAttempt.assessment_id == assessment.id)
    ).scalars().first()

    if not attempt and emp:
        attempt = AssessmentAttempt(
            attempt_uid="ATT-TEST-TC25-001",
            company_id=assessment.company_id,
            assessment_id=assessment.id,
            employee_id=emp.id,
            attempt_number=1,
            status="PASSED",
            score_percent=85.0,
            points_earned=85.0,
            points_possible=100.0,
            passed=True,
        )
        db.add(attempt)
        db.commit()
        db.refresh(attempt)

    # Fetch snapshot with auth token
    from app.auth import create_access_token
    from app.models import User
    test_user = db.execute(select(User).where(User.role.in_(["hr_admin", "super_admin"]))).scalars().first()
    if not test_user:
        test_user = db.execute(select(User)).scalars().first()
    token = create_access_token(test_user)
    headers = {"Authorization": f"Bearer {token}"}

    snap_res = client.get(f"/api/v1/assessments/attempts/{attempt.attempt_uid}/snapshot", headers=headers)
    assert snap_res.status_code == 200, snap_res.text
    snap_data = snap_res.json()
    assert snap_data["is_frozen"] is True
    assert snap_data["snapshot_uid"] is not None
    original_title = snap_data["title"]

    # Now mutate master assessment title / rubric in database
    assessment.title = f"Mutated Future Title {assessment.id}"
    db.commit()

    # Re-fetch attempt snapshot: verify it remains identical to frozen snapshot
    snap_res_2 = client.get(f"/api/v1/assessments/attempts/{attempt.attempt_uid}/snapshot", headers=headers)
    assert snap_res_2.status_code == 200
    snap_data_2 = snap_res_2.json()
    assert snap_data_2["title"] == original_title
    assert snap_data_2["score_percent"] == snap_data["score_percent"]

    # Restore master title so subsequent UAT and UI workflows remain stable
    assessment.title = original_title
    db.commit()
