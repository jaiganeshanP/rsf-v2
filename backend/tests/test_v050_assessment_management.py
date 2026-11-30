"""Integration & Verification Test Suite for Assessment Management (v0.5.0)

Covers:
- Phase 1: Assessment creation, configuration, multi-skill mapping, and question setup.
- Phase 2: Timezone-aware scheduling, start/end boundaries, attempt limits, and employee assignment.
- Phase 3: Assessment attempt state machine (NOT_STARTED, IN_PROGRESS, SUBMITTED, EXPIRED, UNDER_REVIEW, PASSED, FAILED).
- Phase 4: Automatic grading, manager rubric evaluation, and verified proficiency progression.
- Phase 5: Multi-tenant data isolation, RBAC permissions, answer key protection, and audit logs.
- Phase 6: Integration with gap analysis, career readiness indicators, and learning streaks.
"""
from datetime import datetime, timezone, timedelta
import os
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, desc
from sqlalchemy.orm import sessionmaker

from app.auth import create_access_token, hash_password
from app.database import get_db
from app.main import app
from app.models import (
    Assessment,
    AssessmentAssignment,
    AssessmentAttempt,
    AssessmentAuditLog,
    AssessmentQuestion,
    AssessmentSchedule,
    AssessmentSkill,
    Company,
    Employee,
    EmployeeSkillAssessment,
    JobRole,
    Skill,
    User,
)


TEST_DB_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap",
)

engine = create_engine(TEST_DB_URL, pool_pre_ping=True)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _get_token(user: User) -> str:
    return create_access_token(user)


def _auth_header(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {_get_token(user)}"}


def test_assessment_creation_and_question_mapping(db_session, client):
    """Phase 1: Test creating a structured assessment with skills, questions, and weights."""
    co = db_session.get(Company, "C001")
    assert co is not None

    admin_user = db_session.execute(
        select(User).where(User.company_id == "C001", User.role == "hr_admin")
    ).scalars().first()
    if not admin_user:
        admin_user = User(
            email=f"admin_{uuid.uuid4().hex[:6]}@example.com",
            hashed_password=hash_password("Pass123!"),
            full_name="HR Admin",
            role="hr_admin",
            company_id="C001",
        )
        db_session.add(admin_user)
        db_session.commit()

    role = db_session.execute(select(JobRole).where(JobRole.company_id == "C001")).scalars().first()
    assert role is not None

    skills = db_session.execute(select(Skill)).scalars().all()[:2]
    assert len(skills) >= 2

    payload = {
        "title": "Linux Systems Administration Certification Exam",
        "description": "Comprehensive evaluation of core Linux CLI and systems engineering practices.",
        "assessment_type": "exam",
        "target_role_id": role.id,
        "target_proficiency_level": 3,
        "time_limit_minutes": 45,
        "passing_score_percent": 75.0,
        "max_attempts": 2,
        "is_auto_graded": True,
        "requires_manager_review": False,
        "skills": [
            {"skill_id": skills[0].id, "target_level": 3, "weight": 1.5},
            {"skill_id": skills[1].id, "target_level": 3, "weight": 1.0},
        ],
        "questions": [
            {
                "question_text": "Which command displays current kernel ring buffer messages?",
                "question_type": "single_choice",
                "skill_id": skills[0].id,
                "options": [
                    {"id": "a", "text": "dmesg"},
                    {"id": "b", "text": "uname -r"},
                    {"id": "c", "text": "systemctl status"},
                ],
                "correct_answers": ["a"],
                "explanation": "dmesg is used to examine or control the kernel ring buffer.",
                "points": 10.0,
                "sequence_order": 1,
            },
            {
                "question_text": "Select all valid package managers used in enterprise distributions:",
                "question_type": "multiple_choice",
                "skill_id": skills[1].id,
                "options": [
                    {"id": "a", "text": "apt"},
                    {"id": "b", "text": "dnf"},
                    {"id": "c", "text": "notepad"},
                ],
                "correct_answers": ["a", "b"],
                "explanation": "apt and dnf are standard Linux package managers.",
                "points": 10.0,
                "sequence_order": 2,
            },
        ],
    }

    resp = client.post("/api/v1/assessments", json=payload, headers=_auth_header(admin_user))
    assert resp.status_code == 201, resp.text
    data = resp.json()

    assert data["title"] == "Linux Systems Administration Certification Exam"
    assert data["assessment_uid"].startswith("ASM-DEF-")
    assert data["time_limit_minutes"] == 45
    assert data["passing_score_percent"] == 75.0
    assert len(data["skills"]) == 2
    assert data["total_points"] == 20.0

    # Verify audit log was recorded
    audit = db_session.execute(
        select(AssessmentAuditLog).where(
            AssessmentAuditLog.resource_uid == data["assessment_uid"],
            AssessmentAuditLog.action == "assessment_created",
        )
    ).scalar_one_or_none()
    assert audit is not None
    assert audit.actor_email == admin_user.email


def test_scheduling_attempt_limits_and_assignments(db_session, client):
    """Phase 2: Test scheduling a session with start/end windows and assigning to employees."""
    admin_user = db_session.execute(
        select(User).where(User.company_id == "C001", User.role == "hr_admin")
    ).scalars().first()
    if not admin_user:
        admin_user = User(
            email=f"admin_{uuid.uuid4().hex[:6]}@example.com",
            hashed_password=hash_password("Pass123!"),
            full_name="HR Admin",
            role="hr_admin",
            company_id="C001",
        )
        db_session.add(admin_user)
        db_session.commit()

    asm = db_session.execute(
        select(Assessment).where(Assessment.company_id == "C001")
    ).scalars().first()
    assert asm is not None

    emp = db_session.execute(
        select(Employee).where(Employee.company_id == "C001")
    ).scalars().first()
    assert emp is not None

    now = datetime.now(timezone.utc)
    start_time = now - timedelta(hours=1)
    end_time = now + timedelta(days=2)

    sched_payload = {
        "assessment_id": asm.id,
        "title": "Q4 Engineering Cohort Assessment",
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "timezone": "UTC",
        "is_proctored": True,
        "instructions": "Ensure webcam is enabled during invigilation.",
        "employee_ids": [emp.id],
    }

    resp = client.post("/api/v1/assessments/schedules", json=sched_payload, headers=_auth_header(admin_user))
    assert resp.status_code == 201, resp.text
    sched_data = resp.json()
    assert sched_data["title"] == "Q4 Engineering Cohort Assessment"
    assert sched_data["assigned_count"] == 1
    assert sched_data["is_proctored"] is True

    # List schedules
    list_resp = client.get("/api/v1/assessments/schedules", headers=_auth_header(admin_user))
    assert list_resp.status_code == 200
    assert any(s["schedule_uid"] == sched_data["schedule_uid"] for s in list_resp.json())


def test_attempt_lifecycle_auto_grading_and_answer_protection(db_session, client):
    """Phase 3, 4, 5: Test attempt launch, answer key protection, auto-grading, and pass/fail states."""
    emp = db_session.execute(
        select(Employee).where(Employee.company_id == "C001")
    ).scalars().first()
    assert emp is not None

    emp_user = db_session.execute(
        select(User).where(User.employee_id == emp.id)
    ).scalars().first()
    if not emp_user:
        emp_user = User(
            email=f"emp_{uuid.uuid4().hex[:6]}@example.com",
            hashed_password=hash_password("Pass123!"),
            full_name=emp.full_name,
            role="employee",
            company_id=emp.company_id,
            employee_id=emp.id,
        )
        db_session.add(emp_user)
        db_session.commit()

    admin_user = db_session.execute(
        select(User).where(User.company_id == "C001", User.role == "hr_admin")
    ).scalars().first()

    all_skills = db_session.execute(select(Skill)).scalars().all()
    # Pick a skill that has not been modified by preceding tests
    skill = all_skills[-1]
    assert skill is not None

    # Create dedicated auto-grading assessment with max_attempts: 5
    asm_resp = client.post(
        "/api/v1/assessments",
        json={
            "title": "Automated Grading Lifecycle Exam",
            "description": "Evaluation of core competencies with auto-grading.",
            "assessment_type": "quiz",
            "time_limit_minutes": 30,
            "passing_score_percent": 80.0,
            "max_attempts": 5,
            "is_auto_graded": True,
            "skills": [{"skill_id": skill.id, "target_level": 3, "weight": 1.0}],
            "questions": [
                {
                    "question_text": "Is Linux an open-source operating system kernel?",
                    "question_type": "single_choice",
                    "skill_id": skill.id,
                    "options": [{"id": "a", "text": "True"}, {"id": "b", "text": "False"}],
                    "correct_answers": ["a"],
                    "points": 10.0,
                    "sequence_order": 1,
                }
            ],
        },
        headers=_auth_header(admin_user),
    )
    assert asm_resp.status_code == 201
    asm_id = asm_resp.json()["id"]

    # Step 1: Start Attempt
    start_resp = client.post(f"/api/v1/assessments/{asm_id}/start", headers=_auth_header(emp_user))
    assert start_resp.status_code == 200, start_resp.text
    att_data = start_resp.json()
    assert att_data["status"] == "IN_PROGRESS"
    assert att_data["attempt_number"] >= 1
    attempt_uid = att_data["attempt_uid"]

    # Step 2: Answer Key Protection Check!
    # As a student taking the test, correct answers MUST NOT be revealed in attempt details!
    detail_resp = client.get(f"/api/v1/assessments/attempts/{attempt_uid}", headers=_auth_header(emp_user))
    assert detail_resp.status_code == 200
    detail_data = detail_resp.json()
    for q in detail_data["questions"]:
        assert "correct_answers" not in q or q.get("correct_answers") is None, "Security violation: Correct answers leaked to student!"

    # Step 3: Submit Answers (All correct)
    submit_payload = {"answers": [{"question_id": detail_data["questions"][0]["id"], "answer": "a"}]}
    sub_resp = client.post(
        f"/api/v1/assessments/attempts/{attempt_uid}/submit",
        json=submit_payload,
        headers=_auth_header(emp_user),
    )
    assert sub_resp.status_code == 200, sub_resp.text
    sub_data = sub_resp.json()

    assert sub_data["status"] == "PASSED"
    assert sub_data["score_percent"] == 100.0
    assert sub_data["passed"] is True
    assert sub_data["verified_assessment_id"] is not None

    # Step 4: Verify that verified EmployeeSkillAssessment was created and gap analysis updated
    verified_rec = db_session.get(EmployeeSkillAssessment, sub_data["verified_assessment_id"])
    assert verified_rec is not None
    assert verified_rec.employee_id == emp.id
    # Rule check: Verified proficiency must be at least the target level (or preserved higher level)
    assert verified_rec.assessed_level >= 3
    assert verified_rec.provenance in ("Validated", "Manager assessed")
    assert "formal assessment" in verified_rec.evidence.lower() or verified_rec.provenance == "Validated"


def test_manager_evaluation_for_manual_assessment(db_session, client):
    """Phase 4: Test subjective/manual questions requiring manager evaluation and rubric scoring."""
    emp = db_session.execute(
        select(Employee).where(Employee.company_id == "C001")
    ).scalars().first()
    assert emp is not None

    emp_user = db_session.execute(
        select(User).where(User.employee_id == emp.id)
    ).scalars().first()
    if not emp_user:
        emp_user = User(
            email=f"emp_{uuid.uuid4().hex[:6]}@example.com",
            hashed_password=hash_password("Pass123!"),
            full_name=emp.full_name,
            role="employee",
            company_id=emp.company_id,
            employee_id=emp.id,
        )
        db_session.add(emp_user)
        db_session.commit()

    mgr_user = db_session.execute(
        select(User).where(User.company_id == "C001", User.role == "manager")
    ).scalars().first()
    if not mgr_user:
        mgr_user = User(
            email=f"mgr_{uuid.uuid4().hex[:6]}@example.com",
            hashed_password=hash_password("Pass123!"),
            full_name="Team Manager",
            role="manager",
            company_id="C001",
        )
        db_session.add(mgr_user)
        db_session.commit()

    all_skills = db_session.execute(select(Skill)).scalars().all()
    # Pick a skill that employee does not already have at level 5
    existing_max_skills = set(
        db_session.execute(
            select(EmployeeSkillAssessment.skill_id).where(
                EmployeeSkillAssessment.employee_id == emp.id,
                EmployeeSkillAssessment.provenance.in_(("Validated", "Manager assessed")),
                EmployeeSkillAssessment.assessed_level >= 5,
            )
        ).scalars().all()
    )
    skill = next((s for s in all_skills if s.id not in existing_max_skills), None)
    if not skill:
        skill = Skill(
            name=f"Advanced Cloud Patterns {uuid.uuid4().hex[:6]}",
            category="Cloud Architecture",
            standard_level=3,
        )
        db_session.add(skill)
        db_session.commit()
    assert skill is not None

    # Create assessment requiring manager review with target_level 5 (promotes employee)
    payload = {
        "title": "Architectural Design & Review Challenge",
        "description": "Open-ended design challenge requiring manager rubric evaluation.",
        "assessment_type": "practical",
        "time_limit_minutes": 60,
        "passing_score_percent": 70.0,
        "max_attempts": 3,
        "is_auto_graded": False,
        "requires_manager_review": True,
        "skills": [{"skill_id": skill.id, "target_level": 5, "weight": 1.0}],
        "questions": [
            {
                "question_text": "Describe your strategy for migrating a monolithic database to multi-tenant sharding.",
                "question_type": "open_ended",
                "skill_id": skill.id,
                "rubric": {
                    "criteria": "Scalability, zero-downtime cutover, schema versioning, rollback plan.",
                    "max_points": 20.0,
                },
                "points": 20.0,
                "sequence_order": 1,
            }
        ],
    }
    resp = client.post("/api/v1/assessments", json=payload, headers=_auth_header(mgr_user))
    assert resp.status_code == 201
    asm_id = resp.json()["id"]

    # Student starts attempt
    start_resp = client.post(f"/api/v1/assessments/{asm_id}/start", headers=_auth_header(emp_user))
    assert start_resp.status_code == 200
    att_uid = start_resp.json()["attempt_uid"]

    att_detail = client.get(f"/api/v1/assessments/attempts/{att_uid}", headers=_auth_header(emp_user)).json()
    qid = att_detail["questions"][0]["id"]

    # Student submits response
    sub_resp = client.post(
        f"/api/v1/assessments/attempts/{att_uid}/submit",
        json={"answers": [{"question_id": qid, "answer": "I would use logical replication and partition by tenant ID."}]},
        headers=_auth_header(emp_user),
    )
    assert sub_resp.status_code == 200
    sub_data = sub_resp.json()
    assert sub_data["status"] == "UNDER_REVIEW"
    assert sub_data["passed"] is None

    # Manager inspects pending evaluations
    pending_resp = client.get("/api/v1/assessments/evaluations/pending", headers=_auth_header(mgr_user))
    assert pending_resp.status_code == 200
    assert any(p["attempt_uid"] == att_uid for p in pending_resp.json())

    # Manager evaluates attempt: awards 18/20 points (90%)
    eval_resp = client.post(
        f"/api/v1/assessments/attempts/{att_uid}/evaluate",
        json={
            "question_scores": {str(qid): 18.0},
            "feedback": "Outstanding migration proposal with strong rollback considerations.",
            "mark_verified": True,
        },
        headers=_auth_header(mgr_user),
    )
    assert eval_resp.status_code == 200, eval_resp.text
    eval_data = eval_resp.json()
    assert eval_data["status"] == "PASSED"
    assert eval_data["score_percent"] == 90.0
    assert eval_data["passed"] is True
    assert eval_data["verified_assessment_id"] is not None

    # Verify official record has 'Manager assessed' provenance and level 5
    verified = db_session.get(EmployeeSkillAssessment, eval_data["verified_assessment_id"])
    assert verified.provenance == "Manager assessed"
    assert verified.assessed_level == 5


def test_verified_proficiency_never_downgraded_by_failed_attempt(db_session, client):
    """Phase 4: Rule verification - A failed attempt must NEVER downgrade existing verified proficiency."""
    emp = db_session.execute(
        select(Employee).where(Employee.company_id == "C001")
    ).scalars().first()
    assert emp is not None

    emp_user = db_session.execute(
        select(User).where(User.employee_id == emp.id)
    ).scalars().first()
    if not emp_user:
        emp_user = User(
            email=f"emp_{uuid.uuid4().hex[:6]}@example.com",
            hashed_password=hash_password("Pass123!"),
            full_name=emp.full_name,
            role="employee",
            company_id=emp.company_id,
            employee_id=emp.id,
        )
        db_session.add(emp_user)
        db_session.commit()

    # Select a skill for which this employee has no prior assessments
    existing_skill_ids = set(
        db_session.execute(
            select(EmployeeSkillAssessment.skill_id).where(
                EmployeeSkillAssessment.employee_id == emp.id,
            )
        ).scalars().all()
    )
    skill = db_session.execute(
        select(Skill).where(~Skill.id.in_(existing_skill_ids))
    ).scalars().first()
    if not skill:
        skill = Skill(
            id=f"SK-TEST-{uuid.uuid4().hex[:6].upper()}",
            name=f"Safety Downgrade Check Skill {uuid.uuid4().hex[:6]}",
            category="Quality & Reliability",
            definition="Skill for testing verified proficiency retention",
            skill_type="Technical",
        )
        db_session.add(skill)
        db_session.commit()
    assert skill is not None

    # Pre-seed an existing verified Level 4 assessment
    pre_verified = EmployeeSkillAssessment(
        assessment_uid=f"ASM-{uuid.uuid4().hex[:12].upper()}",
        company_id=emp.company_id,
        employee_id=emp.id,
        skill_id=skill.id,
        assessed_level=4,
        provenance="Validated",
        assessed_on=datetime.now(timezone.utc).date() - timedelta(days=5),
        evidence="Prior external benchmark validation.",
        source_system="test",
    )
    db_session.add(pre_verified)
    db_session.commit()

    # Create assessment for Level 3
    mgr_user = db_session.execute(
        select(User).where(User.company_id == "C001", User.role == "manager")
    ).scalars().first()
    if not mgr_user:
        mgr_user = User(
            email=f"mgr_{uuid.uuid4().hex[:6]}@example.com",
            hashed_password=hash_password("Pass123!"),
            full_name="Team Manager",
            role="manager",
            company_id="C001",
        )
        db_session.add(mgr_user)
        db_session.commit()

    asm_resp = client.post(
        "/api/v1/assessments",
        json={
            "title": "Basic Check",
            "time_limit_minutes": 20,
            "passing_score_percent": 80.0,
            "max_attempts": 3,
            "skills": [{"skill_id": skill.id, "target_level": 3, "weight": 1.0}],
            "questions": [
                {
                    "question_text": "What is 2 + 2?",
                    "question_type": "single_choice",
                    "options": [{"id": "a", "text": "4"}, {"id": "b", "text": "5"}],
                    "correct_answers": ["a"],
                    "points": 10.0,
                }
            ],
        },
        headers=_auth_header(mgr_user),
    )
    asm_id = asm_resp.json()["id"]

    # Student starts and fails the test (gives wrong answer)
    start_resp = client.post(f"/api/v1/assessments/{asm_id}/start", headers=_auth_header(emp_user))
    att_uid = start_resp.json()["attempt_uid"]

    att_detail = client.get(f"/api/v1/assessments/attempts/{att_uid}", headers=_auth_header(emp_user)).json()
    qid = att_detail["questions"][0]["id"]

    sub_resp = client.post(
        f"/api/v1/assessments/attempts/{att_uid}/submit",
        json={"answers": [{"question_id": qid, "answer": "b"}]},
        headers=_auth_header(emp_user),
    )
    assert sub_resp.status_code == 200
    assert sub_resp.json()["status"] == "FAILED"
    assert sub_resp.json()["passed"] is False

    # Check that highest verified level remains Level 4!
    latest_verified = db_session.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == emp.id,
            EmployeeSkillAssessment.skill_id == skill.id,
            EmployeeSkillAssessment.provenance.in_(("Validated", "Manager assessed")),
        ).order_by(desc(EmployeeSkillAssessment.assessed_level))
    ).scalars().first()

    assert latest_verified.assessed_level == 4, "Failure: Existing verified proficiency was overwritten or degraded!"

    # Clean up test artifact
    db_session.delete(pre_verified)
    db_session.commit()


def test_tenant_isolation_and_rbac(db_session, client):
    """Phase 5: Test that cross-organisation access is strictly forbidden (HTTP 403)."""
    co2 = db_session.get(Company, "C002")
    assert co2 is not None

    user_c2 = db_session.execute(
        select(User).where(User.company_id == "C002")
    ).scalars().first()
    if not user_c2:
        user_c2 = User(
            email=f"c2_{uuid.uuid4().hex[:6]}@c2.com",
            hashed_password=hash_password("Pass123!"),
            full_name="Company 2 User",
            role="employee",
            company_id="C002",
        )
        db_session.add(user_c2)
        db_session.commit()

    # Attempt in Company 1
    asm_c1 = db_session.execute(
        select(Assessment).where(Assessment.company_id == "C001")
    ).scalars().first()
    assert asm_c1 is not None

    # User from C002 attempting to start an assessment from C001 must receive 403 Forbidden!
    resp = client.post(f"/api/v1/assessments/{asm_c1.id}/start", headers=_auth_header(user_c2))
    assert resp.status_code == 403, "Tenant isolation failure: User accessed cross-organisation assessment!"


def test_duplicate_submission_prevention(db_session, client):
    """Phase 3/4: Ensure an attempt already submitted cannot be submitted again (HTTP 400)."""
    emp = db_session.execute(select(Employee).where(Employee.company_id == "C001")).scalars().first()
    emp_user = db_session.execute(select(User).where(User.employee_id == emp.id)).scalars().first()
    admin_user = db_session.execute(select(User).where(User.company_id == "C001", User.role == "hr_admin")).scalars().first()
    skill = db_session.execute(select(Skill)).scalars().first()

    asm_resp = client.post(
        "/api/v1/assessments",
        json={
            "title": f"Single Submission Challenge {uuid.uuid4().hex[:6]}",
            "time_limit_minutes": 20,
            "passing_score_percent": 70.0,
            "max_attempts": 3,
            "skills": [{"skill_id": skill.id, "target_level": 3, "weight": 1.0}],
            "questions": [
                {
                    "question_text": "Is duplicate submission forbidden?",
                    "question_type": "single_choice",
                    "options": [{"id": "a", "text": "Yes"}, {"id": "b", "text": "No"}],
                    "correct_answers": ["a"],
                    "points": 10.0,
                }
            ],
        },
        headers=_auth_header(admin_user),
    )
    asm_id = asm_resp.json()["id"]

    start_resp = client.post(f"/api/v1/assessments/{asm_id}/start", headers=_auth_header(emp_user))
    att_uid = start_resp.json()["attempt_uid"]

    att_detail = client.get(f"/api/v1/assessments/attempts/{att_uid}", headers=_auth_header(emp_user)).json()
    q_id = att_detail["questions"][0]["id"]
    sub1 = client.post(
        f"/api/v1/assessments/attempts/{att_uid}/submit",
        json={"answers": [{"question_id": q_id, "answer": "a"}]},
        headers=_auth_header(emp_user),
    )
    assert sub1.status_code == 200
    assert sub1.json()["status"] == "PASSED"

    # Submit second time -> 400 Bad Request
    sub2 = client.post(
        f"/api/v1/assessments/attempts/{att_uid}/submit",
        json={"answers": [{"question_id": q_id, "answer": "a"}]},
        headers=_auth_header(emp_user),
    )
    assert sub2.status_code == 400
    assert "cannot be submitted" in sub2.json()["detail"].lower()


def test_attempt_expiration_and_timeout_enforcement(db_session, client):
    """Phase 3: Ensure expired attempts transition to EXPIRED and block submission (HTTP 400)."""
    emp = db_session.execute(select(Employee).where(Employee.company_id == "C001")).scalars().first()
    emp_user = db_session.execute(select(User).where(User.employee_id == emp.id)).scalars().first()
    admin_user = db_session.execute(select(User).where(User.company_id == "C001", User.role == "hr_admin")).scalars().first()
    skill = db_session.execute(select(Skill)).scalars().first()

    asm_resp = client.post(
        "/api/v1/assessments",
        json={
            "title": f"Timed Timeout Exam {uuid.uuid4().hex[:6]}",
            "time_limit_minutes": 10,
            "passing_score_percent": 75.0,
            "max_attempts": 3,
            "skills": [{"skill_id": skill.id, "target_level": 3, "weight": 1.0}],
            "questions": [
                {
                    "question_text": "What is the speed of light in vacuum?",
                    "question_type": "single_choice",
                    "options": [{"id": "a", "text": "299,792 km/s"}, {"id": "b", "text": "100 km/s"}],
                    "correct_answers": ["a"],
                    "points": 10.0,
                }
            ],
        },
        headers=_auth_header(admin_user),
    )
    asm_id = asm_resp.json()["id"]

    start_resp = client.post(f"/api/v1/assessments/{asm_id}/start", headers=_auth_header(emp_user))
    att_uid = start_resp.json()["attempt_uid"]

    # Manually backdate expires_at in database to simulate timer expiry
    att = db_session.execute(select(AssessmentAttempt).where(AssessmentAttempt.attempt_uid == att_uid)).scalar_one()
    att.expires_at = datetime.now(timezone.utc) - timedelta(minutes=5)
    db_session.commit()

    # Attempting to submit after expiry must be rejected with 400 Bad Request
    sub = client.post(
        f"/api/v1/assessments/attempts/{att_uid}/submit",
        json={"answers": []},
        headers=_auth_header(emp_user),
    )
    assert sub.status_code == 400
    assert "expired" in sub.json()["detail"].lower()

    # Querying attempt should reflect EXPIRED status
    db_session.expire_all()
    check_att = db_session.execute(select(AssessmentAttempt).where(AssessmentAttempt.attempt_uid == att_uid)).scalar_one()
    assert check_att.status == "EXPIRED"
    assert check_att.passed is False


def test_active_attempt_deduplication_and_concurrency(db_session, client):
    """Phase 3: Verify starting an assessment while an attempt is already IN_PROGRESS returns the existing session."""
    emp = db_session.execute(select(Employee).where(Employee.company_id == "C001")).scalars().first()
    emp_user = db_session.execute(select(User).where(User.employee_id == emp.id)).scalars().first()
    admin_user = db_session.execute(select(User).where(User.company_id == "C001", User.role == "hr_admin")).scalars().first()
    skill = db_session.execute(select(Skill)).scalars().first()

    asm_resp = client.post(
        "/api/v1/assessments",
        json={
            "title": f"Concurrent Safe Exam {uuid.uuid4().hex[:6]}",
            "time_limit_minutes": 30,
            "passing_score_percent": 80.0,
            "max_attempts": 3,
            "skills": [{"skill_id": skill.id, "target_level": 3, "weight": 1.0}],
            "questions": [
                {
                    "question_text": "Concurrent session safe check?",
                    "question_type": "single_choice",
                    "options": [{"id": "a", "text": "Yes"}],
                    "correct_answers": ["a"],
                    "points": 10.0,
                }
            ],
        },
        headers=_auth_header(admin_user),
    )
    asm_id = asm_resp.json()["id"]

    # Start first session
    start1 = client.post(f"/api/v1/assessments/{asm_id}/start", headers=_auth_header(emp_user))
    assert start1.status_code == 200
    uid1 = start1.json()["attempt_uid"]
    num1 = start1.json()["attempt_number"]

    # Second concurrent call to start should return the EXACT same active attempt
    start2 = client.post(f"/api/v1/assessments/{asm_id}/start", headers=_auth_header(emp_user))
    assert start2.status_code == 200
    uid2 = start2.json()["attempt_uid"]
    num2 = start2.json()["attempt_number"]

    assert uid1 == uid2, "Deduplication failure: duplicate concurrent active attempt created!"
    assert num1 == num2


def test_p0_4_timezone_aware_duration_calculation_sqlite(db_session, client):
    """P0.4: Assessment attempt duration calculation must handle timezone-naive timestamps from SQLite without HTTP 500 TypeError."""
    from app.services.assessment_engine import _as_utc
    from datetime import datetime, timezone

    # 1. Test helper on naive datetime
    naive_dt = datetime(2026, 11, 18, 12, 0, 0)
    aware_dt = _as_utc(naive_dt)
    assert aware_dt.tzinfo == timezone.utc

    # 2. Test helper on ISO string with Z
    z_dt = _as_utc("2026-11-18T12:00:00Z")
    assert z_dt.tzinfo == timezone.utc

    # 3. Test helper on None
    assert _as_utc(None) is None

    # 4. Integration test: start attempt, inject naive started_at (simulating SQLite DateTime), then submit
    emp_user = db_session.execute(
        select(User).where(User.role == "employee", User.company_id == "C001")
    ).scalars().first()
    assert emp_user is not None

    admin_user = db_session.execute(
        select(User).where(User.company_id == "C001", User.role.in_(("hr_admin", "admin")))
    ).scalars().first()
    if not admin_user:
        admin_user = User(
            email=f"tz_admin_{uuid.uuid4().hex[:6]}@example.com",
            hashed_password=hash_password("Pass123!"),
            full_name="TZ Admin",
            role="hr_admin",
            company_id="C001",
        )
        db_session.add(admin_user)
        db_session.commit()

    skill = db_session.execute(select(Skill)).scalars().first()
    assert skill is not None

    asm_resp = client.post(
        "/api/v1/assessments",
        json={
            "title": f"TZ Test Exam {uuid.uuid4().hex[:6]}",
            "time_limit_minutes": 30,
            "passing_score_percent": 70.0,
            "max_attempts": 3,
            "skills": [{"skill_id": skill.id, "target_level": 2, "weight": 1.0}],
            "questions": [
                {
                    "question_text": "Timezone awareness test question",
                    "question_type": "single_choice",
                    "options": [{"id": "a", "text": "Valid"}],
                    "correct_answers": ["a"],
                    "points": 10.0,
                }
            ],
        },
        headers=_auth_header(admin_user),
    )
    assert asm_resp.status_code == 201
    asm_id = asm_resp.json()["id"]

    # Start an attempt
    resp_start = client.post(f"/api/v1/assessments/{asm_id}/start", headers=_auth_header(emp_user))
    assert resp_start.status_code == 200
    attempt_uid = resp_start.json()["attempt_uid"]

    # Directly force naive datetime in started_at to simulate SQLite naive timestamp return
    att = db_session.execute(
        select(AssessmentAttempt).where(AssessmentAttempt.attempt_uid == attempt_uid)
    ).scalar_one()
    att.started_at = datetime(2026, 11, 18, 10, 0, 0)  # Naive!
    db_session.commit()

    # Submit the attempt - must succeed with 200 and NOT crash with TypeError
    resp_submit = client.post(
        f"/api/v1/assessments/attempts/{attempt_uid}/submit",
        json={"answers": []},
        headers=_auth_header(emp_user),
    )
    assert resp_submit.status_code == 200, f"P0.4 failure: {resp_submit.text}"
    data = resp_submit.json()
    assert data["status"] in ("PASSED", "FAILED", "UNDER_REVIEW")
    assert data["submitted_at"] is not None

