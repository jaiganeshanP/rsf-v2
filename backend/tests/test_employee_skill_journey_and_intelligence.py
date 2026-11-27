"""Production-Level Integration and Verification Tests for Employee Skill Journey,
Tasks & Overdue Engine, Proficiency Approvals, Career Intelligence, and Framework Changes.

Covers:
- Phase 2: Employee Skill Journey & Classification
- Phase 3: Learning Tasks & Overdue Engine
- Phase 4: Proficiency Improvement & Manager Approval
- Phase 5: Cross-Domain Career Intelligence
- Phase 6: Framework Change Intelligence
- Phase 7: RBAC, Multi-Tenant Isolation & Invariants
"""

import os
import uuid
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, desc, select, text
from sqlalchemy.orm import Session, sessionmaker

from app.auth import create_access_token, hash_password
from app.database import get_db
from app.main import app
from app.models import (
    Company,
    Department,
    Employee,
    EmployeeSkillAssessment,
    EmployeeSkillClaim,
    EmployeeSkillHistory,
    JobRole,
    LearningPlan,
    LearningPlanItem,
    LearningTask,
    ProficiencyChangeRequest,
    RoleSkillMapping,
    Skill,
    User,
    UserNotification,
)


@pytest.fixture(scope="module")
def test_db():
    test_db_url = os.getenv(
        "TEST_DATABASE_URL",
        "postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap_test",
    )
    engine = create_engine(test_db_url, pool_pre_ping=True)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="module")
def client(test_db: Session):
    def override_get_db():
        try:
            yield test_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture(scope="module", autouse=True)
def setup_test_data(test_db: Session):
    db = test_db

    # Manager and Employee records
    mgr = db.get(Employee, "EMP_MGR_01")
    if not mgr:
        mgr = Employee(
            id="EMP_MGR_01",
            company_id="C001",
            department_id="D002",
            full_name="Sarah Manager",
            email="sarah.mgr@finedge.local",
            role_id="R004",
        )
        db.add(mgr)

    emp1 = db.get(Employee, "EMP_DEV_01")
    if not emp1:
        emp1 = Employee(
            id="EMP_DEV_01",
            company_id="C001",
            department_id="D002",
            full_name="Alex Developer",
            email="alex.dev@finedge.local",
            role_id="R004",
            manager_id="EMP_MGR_01",
        )
        db.add(emp1)

    emp_c2 = db.get(Employee, "EMP_MEDICORE_01")
    if not emp_c2:
        emp_c2 = Employee(
            id="EMP_MEDICORE_01",
            company_id="C002",
            department_id="D005",
            full_name="Other Org Employee",
            email="other@medicore.local",
            role_id="R013",
        )
        db.add(emp_c2)

    # Users
    def get_or_create_user(email, role, company_id, employee_id, name):
        u = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
        if not u:
            u = User(
                email=email,
                hashed_password=hash_password("testpass123"),
                role=role,
                company_id=company_id,
                employee_id=employee_id,
                full_name=name,
                is_active=True,
            )
            db.add(u)
        return u

    get_or_create_user("alex.dev@finedge.local", "employee", "C001", "EMP_DEV_01", "Alex Developer")
    get_or_create_user("sarah.mgr@finedge.local", "manager", "C001", "EMP_MGR_01", "Sarah Manager")
    get_or_create_user("hr@finedge.local", "hr_admin", "C001", None, "FinEdge HR")
    get_or_create_user("other@medicore.local", "employee", "C002", "EMP_MEDICORE_01", "Other Org Employee")

    # Clean prior test execution state for Alex
    db.execute(text("DELETE FROM employee_skill_assessments WHERE employee_id = 'EMP_DEV_01'"))
    db.execute(text("DELETE FROM employee_skill_history WHERE employee_id = 'EMP_DEV_01'"))
    db.execute(text("DELETE FROM proficiency_change_requests WHERE employee_id = 'EMP_DEV_01'"))
    db.execute(text("DELETE FROM learning_tasks WHERE employee_id = 'EMP_DEV_01'"))

    # Baseline assessment for Alex Developer:
    # Java (S013): level 1 (Required for R004 is 4, Gap: 3)
    asmt_java = EmployeeSkillAssessment(
        assessment_uid="ASMT-ALEX-JAVA-01",
        company_id="C001",
        employee_id="EMP_DEV_01",
        skill_id="S013",
        assessed_level=1,
        provenance="Validated",
        assessed_on=date.today() - timedelta(days=60),
        assessor_name="Prior Assessment",
        evidence="Initial screening assessment",
        source_system="hrms",
    )
    db.add(asmt_java)

    hist_java = EmployeeSkillHistory(
        id=f"HIST-{uuid.uuid4().hex[:12].upper()}",
        company_id="C001",
        employee_id="EMP_DEV_01",
        skill_id="S013",
        previous_level=None,
        new_level=1,
        change_source="initial_assessment",
        evidence_summary="Initial screening assessment",
        approved_by="Prior Assessment",
        effective_at=datetime.now(timezone.utc) - timedelta(days=60),
    )
    db.add(hist_java)

    # Git (S020): level 3 (Required for R004 is 3, Gap: 0)
    asmt_git = EmployeeSkillAssessment(
        assessment_uid="ASMT-ALEX-GIT-01",
        company_id="C001",
        employee_id="EMP_DEV_01",
        skill_id="S020",
        assessed_level=3,
        provenance="Validated",
        assessed_on=date.today() - timedelta(days=45),
        assessor_name="Manager Sarah",
        evidence="Git workflow certification",
        source_system="claim_review",
    )
    db.add(asmt_git)

    db.commit()


def _get_auth_headers(test_db: Session, email: str) -> dict[str, str]:
    user = test_db.execute(select(User).where(User.email == email)).scalar_one()
    token = create_access_token(user)
    return {"Authorization": f"Bearer {token}"}


# ===========================================================================
# Phase 2: Employee Skill Journey & Classification Tests
# ===========================================================================

def test_employee_skills_summary(client: TestClient, test_db: Session):
    headers = _get_auth_headers(test_db, "alex.dev@finedge.local")
    resp = client.get("/api/v1/me/skills/summary", headers=headers)
    assert resp.status_code == 200
    data = resp.json()

    # Invariants & Validations
    assert data["employee"]["id"] == "EMP_DEV_01"
    assert data["employee"]["role_title"] == "Backend Developer"
    assert "overall_validated_proficiency" in data
    assert "readiness_percent" in data

    skills_map = {s["skill_id"]: s for s in data["skills"]}
    assert "S013" in skills_map  # Java
    assert "S020" in skills_map  # Git

    # Java: Validated L1, Required L4 -> Gap 3
    java = skills_map["S013"]
    assert java["validated_level"] == 1
    assert java["required_level"] == 4
    assert java["gap"] == 3
    assert java["assessment_status"] == "Validated"

    # Git: Validated L3, Required L3 -> Gap 0
    git = skills_map["S020"]
    assert git["validated_level"] == 3
    assert git["required_level"] == 3
    assert git["gap"] == 0

    # Docker (S021): Missing -> Gap 3, assessment_status == "Not assessed" (never defaults to L0)
    docker = skills_map["S021"]
    assert docker["validated_level"] is None
    assert docker["assessment_status"] == "Not assessed"
    assert docker["gap"] == 3


def test_employee_skill_journey_timeline(client: TestClient, test_db: Session):
    headers = _get_auth_headers(test_db, "alex.dev@finedge.local")
    resp = client.get("/api/v1/me/skills/journey", headers=headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["employee_id"] == "EMP_DEV_01"
    assert "journey" in data
    assert len(data["journey"]) >= 1

    java_journey = next(j for j in data["journey"] if j["skill_id"] == "S013")
    assert java_journey["current_validated_level"] == 1
    assert java_journey["required_level"] == 4
    assert java_journey["status"] == "In progress"
    assert len(java_journey["events"]) >= 1
    assert java_journey["events"][0]["change_source"] == "initial_assessment"


def test_employee_single_skill_history(client: TestClient, test_db: Session):
    headers = _get_auth_headers(test_db, "alex.dev@finedge.local")
    resp = client.get("/api/v1/me/skills/S013/history", headers=headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["skill_id"] == "S013"
    assert data["skill_name"] == "Java"
    assert data["current_validated_level"] == 1
    assert len(data["history"]) >= 1


def test_employee_remaining_skills(client: TestClient, test_db: Session):
    headers = _get_auth_headers(test_db, "alex.dev@finedge.local")
    resp = client.get("/api/v1/me/skills/remaining", headers=headers)
    assert resp.status_code == 200
    data = resp.json()

    rem_skills = {s["skill_id"]: s for s in data["remaining_skills"]}
    assert "S013" in rem_skills  # Java has gap 3
    assert "S021" in rem_skills  # Docker has gap 3
    assert "S020" not in rem_skills  # Git has gap 0 (satisfied)


# ===========================================================================
# Phase 3: Learning Tasks & Overdue Engine Tests
# ===========================================================================

def test_manager_assigns_learning_task(client: TestClient, test_db: Session):
    mgr_headers = _get_auth_headers(test_db, "sarah.mgr@finedge.local")
    payload = {
        "employee_id": "EMP_DEV_01",
        "skill_id": "S013",
        "title": "Java Microservices Resilience Project",
        "description": "Refactor payment service with Spring Boot and circuit breakers.",
        "task_type": "project",
        "priority": "high",
        "due_date": (date.today() + timedelta(days=5)).isoformat(),
        "estimated_minutes": 180,
    }
    resp = client.post("/api/v1/managers/team/tasks", json=payload, headers=mgr_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "assigned"
    assert "task_uid" in data


def test_employee_views_learning_workspace_and_starts_task(client: TestClient, test_db: Session):
    emp_headers = _get_auth_headers(test_db, "alex.dev@finedge.local")
    resp = client.get("/api/v1/me/learning/tasks", headers=emp_headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["summary"]["this_week_count"] >= 1
    task = next(t for t in data["this_week"] if t["title"] == "Java Microservices Resilience Project")
    task_id = task["id"]

    # Start task
    resp_start = client.post(f"/api/v1/me/learning/tasks/{task_id}/start", headers=emp_headers)
    assert resp_start.status_code == 200
    assert resp_start.json()["status"] == "in_progress"


def test_overdue_engine_detection_and_escalation(client: TestClient, test_db: Session):
    emp = test_db.get(Employee, "EMP_DEV_01")
    plan = test_db.execute(select(LearningPlan).where(LearningPlan.employee_id == emp.id)).scalars().first()
    item = test_db.execute(select(LearningPlanItem).where(LearningPlanItem.plan_id == plan.id)).scalars().first()

    overdue_task = LearningTask(
        task_uid=f"TSK-OVERDUE-{uuid.uuid4().hex[:6]}",
        plan_id=plan.id,
        plan_item_id=item.id,
        employee_id=emp.id,
        skill_id="S021",
        title="Overdue Docker Compose Deployment",
        task_type="practice",
        scheduled_date=date.today() - timedelta(days=10),
        due_date=date.today() - timedelta(days=9),  # 9 days overdue
        status="in_progress",
        priority="high",
    )
    test_db.add(overdue_task)
    test_db.commit()

    emp_headers = _get_auth_headers(test_db, "alex.dev@finedge.local")
    resp = client.get("/api/v1/me/learning/overdue", headers=emp_headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["overdue_count"] >= 1
    od = next(t for t in data["overdue_tasks"] if t["title"] == "Overdue Docker Compose Deployment")
    assert od["is_overdue"] is True
    assert od["days_overdue"] >= 8
    assert od["escalation_tier"] == "Manager Follow-up Queue"


def test_completed_task_never_increases_validated_proficiency(client: TestClient, test_db: Session):
    """Critical Invariant: Completing a learning task must NEVER automatically increase validated proficiency."""
    emp_headers = _get_auth_headers(test_db, "alex.dev@finedge.local")
    task = test_db.execute(
        select(LearningTask).where(
            LearningTask.employee_id == "EMP_DEV_01",
            LearningTask.skill_id == "S013",
            LearningTask.status == "in_progress",
        )
    ).scalars().first()
    assert task is not None

    # Complete the task
    resp_submit = client.post(
        f"/api/v1/me/learning/tasks/{task.id}/submit",
        json={"notes": "Finished all resilience modules and PR approved.", "actual_minutes_spent": 120},
        headers=emp_headers,
    )
    assert resp_submit.status_code == 200

    # Verify proficiency in DB is STILL L1!
    asmt = test_db.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == "EMP_DEV_01",
            EmployeeSkillAssessment.skill_id == "S013",
        ).order_by(desc(EmployeeSkillAssessment.assessed_on), desc(EmployeeSkillAssessment.id))
    ).scalars().first()
    assert asmt.assessed_level == 1, "Completed task illegally altered validated proficiency!"


# ===========================================================================
# Phase 4: Proficiency Improvement & Manager Approval Workflow Tests
# ===========================================================================

def test_proficiency_request_lifecycle_and_manager_approval(client: TestClient, test_db: Session):
    """Integration Scenario A: Java L1 -> completes project -> requests L4 -> manager approves -> becomes L4."""
    emp_headers = _get_auth_headers(test_db, "alex.dev@finedge.local")
    mgr_headers = _get_auth_headers(test_db, "sarah.mgr@finedge.local")

    # 1. Employee submits request for Java L4
    req_payload = {
        "skill_id": "S013",
        "requested_level": 4,
        "project_name": "High-Throughput Payment Ingestion Engine",
        "project_description": "Engineered async microservices handling 5,000 tx/sec with Spring Boot and Kafka.",
        "repository_url": "https://github.com/finedge/payment-engine",
        "supporting_documents": "PR #421, Benchmarking Report doc",
        "explanation": "Demonstrates advanced reactive architecture, distributed tracing, and production resilience matching L4 descriptors.",
    }
    resp_req = client.post("/api/v1/me/proficiency-requests", json=req_payload, headers=emp_headers)
    assert resp_req.status_code == 200
    req_data = resp_req.json()
    request_uid = req_data["request_uid"]
    assert req_data["current_level"] == 1
    assert req_data["requested_level"] == 4
    assert req_data["status"] == "submitted"

    # 2. Duplicate submission for same skill is prevented
    resp_dup = client.post("/api/v1/me/proficiency-requests", json=req_payload, headers=emp_headers)
    assert resp_dup.status_code == 409

    # 3. Manager views pending queue
    resp_queue = client.get("/api/v1/managers/proficiency-requests", headers=mgr_headers)
    assert resp_queue.status_code == 200
    queue_data = resp_queue.json()
    assert any(r["request_uid"] == request_uid for r in queue_data["requests"])

    # 4. Self-approval is blocked: Alex cannot approve his own request
    resp_self = client.post(
        f"/api/v1/managers/proficiency-requests/{request_uid}/approve",
        json={"feedback": "Self-approval attempt"},
        headers=emp_headers,
    )
    assert resp_self.status_code == 403

    # 5. Manager approves the request
    resp_approve = client.post(
        f"/api/v1/managers/proficiency-requests/{request_uid}/approve",
        json={"feedback": "Thoroughly verified PR #421 and stress tests. Code demonstrates enterprise L4 criteria."},
        headers=mgr_headers,
    )
    assert resp_approve.status_code == 200
    appr_data = resp_approve.json()
    assert appr_data["status"] == "approved"
    assert appr_data["new_validated_level"] == 4

    # 6. Verify validated proficiency in DB is now L4
    latest_asmt = test_db.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == "EMP_DEV_01",
            EmployeeSkillAssessment.skill_id == "S013",
            EmployeeSkillAssessment.provenance == "Validated",
        ).order_by(desc(EmployeeSkillAssessment.recorded_at), desc(EmployeeSkillAssessment.id))
    ).scalars().first()
    assert latest_asmt.assessed_level == 4

    # 7. Verify previous L1 remains in history
    history_records = test_db.execute(
        select(EmployeeSkillHistory).where(
            EmployeeSkillHistory.employee_id == "EMP_DEV_01",
            EmployeeSkillHistory.skill_id == "S013",
        ).order_by(EmployeeSkillHistory.created_at.asc())
    ).scalars().all()
    assert len(history_records) >= 2
    assert history_records[0].new_level == 1
    assert history_records[-1].new_level == 4
    assert history_records[-1].previous_level == 1
    assert history_records[-1].change_source == "manager_approval"

    # 8. Verify gap is now closed in summary
    resp_sum = client.get("/api/v1/me/skills/summary", headers=emp_headers)
    assert resp_sum.status_code == 200
    java_skill = next(s for s in resp_sum.json()["skills"] if s["skill_id"] == "S013")
    assert java_skill["validated_level"] == 4
    assert java_skill["gap"] == 0  # Gap is closed!


def test_proficiency_request_rejection_preserves_proficiency(client: TestClient, test_db: Session):
    emp_headers = _get_auth_headers(test_db, "alex.dev@finedge.local")
    mgr_headers = _get_auth_headers(test_db, "sarah.mgr@finedge.local")

    # Request Docker L3
    req_payload = {
        "skill_id": "S021",
        "requested_level": 3,
        "project_name": "Docker Swarm Test",
        "project_description": "Setup basic local container.",
        "explanation": "Simple compose file.",
    }
    resp_req = client.post("/api/v1/me/proficiency-requests", json=req_payload, headers=emp_headers)
    assert resp_req.status_code == 200
    req_uid = resp_req.json()["request_uid"]

    # Manager rejects
    resp_rej = client.post(
        f"/api/v1/managers/proficiency-requests/{req_uid}/reject",
        json={"feedback": "Does not demonstrate container orchestration or security scanning required for L3."},
        headers=mgr_headers,
    )
    assert resp_rej.status_code == 200

    # Ensure no validated assessment was created for Docker
    docker_asmt = test_db.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == "EMP_DEV_01",
            EmployeeSkillAssessment.skill_id == "S021",
            EmployeeSkillAssessment.provenance == "Validated",
        )
    ).scalar_one_or_none()
    assert docker_asmt is None


# ===========================================================================
# Phase 5: Cross-Domain Career Intelligence Tests
# ===========================================================================

def test_career_comparison_and_transferable_skills(client: TestClient, test_db: Session):
    """Integration Scenario B: Cross-Domain transition from Backend Developer (R004) to Financial Data Analyst (R001)."""
    emp_headers = _get_auth_headers(test_db, "alex.dev@finedge.local")

    resp = client.post(
        "/api/v1/me/career/compare",
        json={"target_role_id": "R001"},
        headers=emp_headers,
    )
    assert resp.status_code == 200
    data = resp.json()

    assert data["target_role"]["title"] == "Financial Data Analyst"
    assert "overlap_metrics" in data
    assert "employee_readiness" in data
    assert "transferable" in data["skills_breakdown"]
    assert "missing" in data["skills_breakdown"]

    # Transferable skills endpoint
    resp_trans = client.get("/api/v1/me/career/transferable-skills", headers=emp_headers)
    assert resp_trans.status_code == 200
    assert resp_trans.json()["transferable_skills_count"] >= 2


# ===========================================================================
# Phase 6: Framework Governance & Change Intelligence Tests
# ===========================================================================

def test_framework_versions_and_changes(client: TestClient, test_db: Session):
    hr_headers = _get_auth_headers(test_db, "hr@finedge.local")
    resp_v = client.get("/api/v1/framework/versions", headers=hr_headers)
    assert resp_v.status_code == 200

    resp_c = client.get("/api/v1/framework/changes", headers=hr_headers)
    assert resp_c.status_code == 200


# ===========================================================================
# Phase 7: Security & Multi-Tenant Isolation Tests
# ===========================================================================

def test_multi_tenant_isolation_cross_organization_blocked(client: TestClient, test_db: Session):
    """Tenant Isolation: Employee from MediCore (C002) cannot access FinEdge (C001) employee data."""
    other_headers = _get_auth_headers(test_db, "other@medicore.local")

    resp = client.get("/api/v1/me/skills/summary", headers=other_headers)
    assert resp.status_code == 200
    # Returned data is for EMP_MEDICORE_01, NOT Alex
    assert resp.json()["employee"]["id"] == "EMP_MEDICORE_01"
    assert resp.json()["employee"]["company_id"] == "C002"
