"""Comprehensive Automated Test Suite for v0.6.0 Competency Validation Engine

Covers all 10 core verification scenarios:
1. test_cv_skill_extraction_and_taxonomy_normalization
2. test_false_or_unsupported_skill_claims_handling
3. test_hr_employment_verification_does_not_certify_technical_skills
4. test_diagnostic_generation_10_questions_and_adaptive_level
5. test_diagnostic_80_percent_pass_threshold_per_skill
6. test_prerequisite_competency_coverage_on_pass
7. test_failure_offers_lower_diagnostic_and_foundation_learning
8. test_existing_higher_proficiency_protection_anti_degradation
9. test_experience_aware_role_gaps_and_roadmap_generation
10. test_tenant_isolation_and_rbac_validation_engine
"""
from datetime import date, datetime, timezone
import os
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, desc
from sqlalchemy.orm import Session, sessionmaker

from app.auth import create_access_token, hash_password
from app.database import get_db
from app.main import app
from app.models import (
    Assessment,
    AssessmentAttempt,
    AssessmentQuestion,
    CompetencyRecognitionAudit,
    Company,
    Department,
    DiagnosticAssessment,
    DiagnosticSkillResult,
    Employee,
    EmployeeEmploymentRecord,
    EmployeeEvidenceSubmission,
    EmployeeSkillAssessment,
    EmployeeSkillClaim,
    JobRole,
    RoleSkillMapping,
    Skill,
    User,
)
from app.services.competency_recognition import (
    compute_experience_aware_role_gaps,
    generate_experience_aware_roadmap,
)
from app.services.diagnostic_engine import (
    evaluate_diagnostic_submission,
    generate_diagnostic_assessment,
)
from app.services.evidence_engine import (
    extract_skills_from_cv,
    record_employee_evidence,
    verify_employment_record,
)


TEST_DB_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap_test",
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


def _auth_header(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user)}"}


def _setup_org_and_employee(db: Session, tag: str):
    company = Company(
        id=f"cmp-v60-{tag}",
        name=f"Validation Org {tag}",
        industry="Software",
        industry_domain="Information Technology",
    )
    db.add(company)
    db.flush()

    dept = Department(
        id=f"DEP-V60-{tag}",
        company_id=company.id,
        name="Platform Engineering",
    )
    db.add(dept)
    db.flush()

    role = JobRole(
        id=f"ROLE-V60-{tag}",
        company_id=company.id,
        department_id=dept.id,
        job_title="Full Stack Software Engineer",
        job_family="Engineering",
        career_level="Mid",
        industry="Software",
    )
    db.add(role)
    db.flush()

    emp = Employee(
        id=f"EMP-V60-{tag}",
        company_id=company.id,
        department_id=dept.id,
        role_id=role.id,
        full_name="Morgan Chase",
        email=f"morgan-{tag}@val.com",
    )
    db.add(emp)
    db.flush()

    user_emp = User(
        email=f"morgan-{tag}@val.com",
        hashed_password=hash_password("Password123!"),
        full_name="Morgan Chase",
        role="employee",
        company_id=company.id,
        employee_id=emp.id,
        is_active=True,
    )
    user_hr = User(
        email=f"hr-{tag}@val.com",
        hashed_password=hash_password("Password123!"),
        full_name="HR Admin Morgan",
        role="hr_admin",
        company_id=company.id,
        is_active=True,
    )
    db.add_all([user_emp, user_hr])
    db.commit()

    return company, dept, role, emp, user_emp, user_hr


# ==============================================================================
# 1. CV Skill Extraction & Taxonomy Normalization
# ==============================================================================
def test_cv_skill_extraction_and_taxonomy_normalization(db_session):
    """CV text containing official skills and aliases is normalized to ABC taxonomy."""
    cv_text = """
    Morgan Chase - Senior Software Engineer (5+ years experience)
    Experienced in designing scalable RESTful APIs with FastAPI and Python 3.
    Proficient with SQL database query optimization and Docker containerization.
    Practicing Automated Testing using pytest.
    """
    extracted = extract_skills_from_cv(cv_text, db_session, ai_consent_granted=False)
    extracted_by_id = {item["skill_id"]: item for item in extracted}

    # Verify official skill IDs are matched
    assert "S002" in extracted_by_id  # Python (from Python 3 / FastAPI)
    assert "S001" in extracted_by_id  # SQL (from PostgreSQL)
    assert "S021" in extracted_by_id  # Docker
    assert "S019" in extracted_by_id  # Automated Testing (from pytest)

    # Inferred level reflects senior 5+ years context
    assert extracted_by_id["S002"]["claimed_level"] >= 3
    assert extracted_by_id["S002"]["extraction_confidence"] >= 0.85


# ==============================================================================
# 2. False or Unsupported Skill Claims Handling
# ==============================================================================
def test_false_or_unsupported_skill_claims_handling(db_session):
    """Unsupported / invented skills are filtered out and unverified claims don't grant proficiency."""
    tag = uuid.uuid4().hex[:6]
    company, dept, role, emp, user_emp, user_hr = _setup_org_and_employee(db_session, tag)

    cv_text = "Expert in QuantumFluxScript and HyperTeleportationDB."
    extracted = extract_skills_from_cv(cv_text, db_session, ai_consent_granted=False)
    assert len(extracted) == 0  # Zero hallucinated skills recognized!

    # Record submission with an explicit valid claim
    sub_res = record_employee_evidence(
        db_session,
        company_id=company.id,
        employee_id=emp.id,
        declared_skills=[{"skill_id": "S002", "claimed_level": 4, "notes": "Self claim"}],
    )
    assert sub_res["claims_count"] == 1
    claim = sub_res["claims"][0]
    assert claim["validation_status"] == "unverified"

    # Verify NO official assessment was granted by claim alone
    official = db_session.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == emp.id,
            EmployeeSkillAssessment.skill_id == "S002",
        )
    ).scalars().all()
    assert len(official) == 0


# ==============================================================================
# 3. HR Employment Verification Does NOT Certify Technical Skills
# ==============================================================================
def test_hr_employment_verification_does_not_certify_technical_skills(db_session):
    """HR verifying 5 years tenure validates authenticity, but technical skills remain unverified."""
    tag = uuid.uuid4().hex[:6]
    company, dept, role, emp, user_emp, user_hr = _setup_org_and_employee(db_session, tag)

    sub_res = record_employee_evidence(
        db_session,
        company_id=company.id,
        employee_id=emp.id,
        employment_history=[
            {
                "company_name": "Apex Global Inc.",
                "job_title": "Senior Backend Architect",
                "start_date": "2019-01-01",
                "end_date": "2024-01-01",
                "duration_months": 60,
                "technologies_used": ["Python", "PostgreSQL", "Docker"],
            }
        ],
    )
    rec_uid = db_session.execute(
        select(EmployeeEmploymentRecord.id).where(EmployeeEmploymentRecord.employee_id == emp.id)
    ).scalar_one()

    # HR verifies the employment record
    hr_res = verify_employment_record(
        db_session,
        record_id=rec_uid,
        company_id=company.id,
        status="verified",
        hr_user=user_hr,
        notes="Verified against official reference letter.",
    )
    assert hr_res["hr_verification_status"] == "verified"
    assert "Employment duration does not certify technical skill levels" in hr_res["policy_notice"]

    # Verify that NO verified technical skill assessment was created
    official_asms = db_session.execute(
        select(EmployeeSkillAssessment).where(EmployeeSkillAssessment.employee_id == emp.id)
    ).scalars().all()
    assert len(official_asms) == 0


# ==============================================================================
# 4. Diagnostic Generation: 10 Questions Per Declared Skill & L1–L5 Alignment
# ==============================================================================
def test_diagnostic_generation_10_questions_and_adaptive_level(db_session):
    """Exactly 10 questions per declared skill mapped to claimed level; L3+ has practical questions."""
    tag = uuid.uuid4().hex[:6]
    company, dept, role, emp, user_emp, user_hr = _setup_org_and_employee(db_session, tag)

    diag_data = generate_diagnostic_assessment(
        db_session,
        employee_id=emp.id,
        company_id=company.id,
        skill_targets=[("S002", 3), ("S001", 2)],  # Python L3, SQL L2
        target_role_id=role.id,
        passing_threshold_percent=80.0,
    )
    assert diag_data["total_questions"] == 20  # 10 + 10
    assert diag_data["passing_threshold_percent"] == 80.0

    # Inspect Python L3 questions
    py_questions = db_session.execute(
        select(AssessmentQuestion).where(
            AssessmentQuestion.assessment_id == diag_data["assessment_id"],
            AssessmentQuestion.skill_id == "S002",
        ).order_by(AssessmentQuestion.sequence_order)
    ).scalars().all()

    assert len(py_questions) == 10
    # Questions 9 and 10 should be practical coding / open-ended tasks with rubrics
    q10 = py_questions[-1]
    assert q10.question_type in ["coding", "open_ended"]
    assert q10.rubric_json is not None
    assert "criteria" in q10.rubric_json


# ==============================================================================
# 5. Diagnostic 80% Passing Threshold Enforced Per Skill
# ==============================================================================
def test_diagnostic_80_percent_pass_threshold_per_skill(db_session):
    """80% pass threshold per skill: 8/10 passes, 7/10 fails."""
    tag = uuid.uuid4().hex[:6]
    company, dept, role, emp, user_emp, user_hr = _setup_org_and_employee(db_session, tag)

    diag_data = generate_diagnostic_assessment(
        db_session,
        employee_id=emp.id,
        company_id=company.id,
        skill_targets=[("S002", 3), ("S001", 2)],
        passing_threshold_percent=80.0,
    )

    # Create mock attempt
    attempt = AssessmentAttempt(
        attempt_uid=f"ATT-{uuid.uuid4().hex[:8]}",
        company_id=company.id,
        assessment_id=diag_data["assessment_id"],
        employee_id=emp.id,
        status="SUBMITTED",
        started_at=datetime.now(timezone.utc),
        submitted_at=datetime.now(timezone.utc),
    )
    db_session.add(attempt)
    db_session.flush()

    # Query questions
    py_questions = db_session.execute(
        select(AssessmentQuestion).where(
            AssessmentQuestion.assessment_id == diag_data["assessment_id"],
            AssessmentQuestion.skill_id == "S002",
        )
    ).scalars().all()
    sql_questions = db_session.execute(
        select(AssessmentQuestion).where(
            AssessmentQuestion.assessment_id == diag_data["assessment_id"],
            AssessmentQuestion.skill_id == "S001",
        )
    ).scalars().all()

    # Simulate: Python 8/10 correct (80.0% -> PASS), SQL 7/10 correct (70.0% -> FAIL)
    answers_dict = {}
    for idx, q in enumerate(py_questions):
        answers_dict[str(q.id)] = {"correct": idx < 8, "awarded_points": 10.0 if idx < 8 else 0.0}
    for idx, q in enumerate(sql_questions):
        answers_dict[str(q.id)] = {"correct": idx < 7, "awarded_points": 10.0 if idx < 7 else 0.0}

    attempt.answers_json = answers_dict
    db_session.commit()

    eval_res = evaluate_diagnostic_submission(
        db_session,
        diagnostic_uid=diag_data["diagnostic_uid"],
        attempt_id=attempt.id,
        evaluator_user=user_hr,
    )
    breakdown = {b["skill_id"]: b for b in eval_res["skills_breakdown"]}

    assert breakdown["S002"]["score_percent"] == 80.0
    assert breakdown["S002"]["passed"] is True
    assert breakdown["S001"]["score_percent"] == 70.0
    assert breakdown["S001"]["passed"] is False


# ==============================================================================
# 6. Prerequisite Competency Coverage on Diagnostic Pass
# ==============================================================================
def test_prerequisite_competency_coverage_on_pass(db_session):
    """Passing Level 3 diagnostic marks prerequisites L1 and L2 satisfied and records official proficiency."""
    tag = uuid.uuid4().hex[:6]
    company, dept, role, emp, user_emp, user_hr = _setup_org_and_employee(db_session, tag)

    diag_data = generate_diagnostic_assessment(
        db_session,
        employee_id=emp.id,
        company_id=company.id,
        skill_targets=[("S002", 3)],
        passing_threshold_percent=80.0,
    )

    attempt = AssessmentAttempt(
        attempt_uid=f"ATT-PASS-{uuid.uuid4().hex[:8]}",
        company_id=company.id,
        assessment_id=diag_data["assessment_id"],
        employee_id=emp.id,
        status="SUBMITTED",
    )
    db_session.add(attempt)
    db_session.flush()

    questions = db_session.execute(
        select(AssessmentQuestion).where(AssessmentQuestion.assessment_id == diag_data["assessment_id"])
    ).scalars().all()
    # 9 out of 10 correct = 90% PASS
    attempt.answers_json = {str(q.id): {"correct": idx < 9, "awarded_points": 10.0 if idx < 9 else 0.0} for idx, q in enumerate(questions)}
    db_session.commit()

    eval_res = evaluate_diagnostic_submission(
        db_session,
        diagnostic_uid=diag_data["diagnostic_uid"],
        attempt_id=attempt.id,
    )
    s_result = eval_res["skills_breakdown"][0]
    assert s_result["passed"] is True
    assert s_result["prerequisites_satisfied"] == [1, 2]

    # Official verified assessment recorded at Level 3
    official = db_session.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == emp.id,
            EmployeeSkillAssessment.skill_id == "S002",
        )
    ).scalar_one()
    assert official.assessed_level == 3
    assert official.provenance == "Validated"


# ==============================================================================
# 7. Failure Offers Lower Diagnostic & Targeted Foundation Learning
# ==============================================================================
def test_failure_offers_lower_diagnostic_and_foundation_learning(db_session):
    """Failing Level 3 diagnostic identifies failed subskills and offers Level 2 diagnostic."""
    tag = uuid.uuid4().hex[:6]
    company, dept, role, emp, user_emp, user_hr = _setup_org_and_employee(db_session, tag)

    diag_data = generate_diagnostic_assessment(
        db_session,
        employee_id=emp.id,
        company_id=company.id,
        skill_targets=[("S002", 3)],
        passing_threshold_percent=80.0,
    )

    attempt = AssessmentAttempt(
        attempt_uid=f"ATT-FAIL-{uuid.uuid4().hex[:8]}",
        company_id=company.id,
        assessment_id=diag_data["assessment_id"],
        employee_id=emp.id,
        status="SUBMITTED",
    )
    db_session.add(attempt)
    db_session.flush()

    questions = db_session.execute(
        select(AssessmentQuestion).where(AssessmentQuestion.assessment_id == diag_data["assessment_id"])
    ).scalars().all()
    # 5 out of 10 correct = 50% FAIL
    attempt.answers_json = {str(q.id): {"correct": idx < 5, "awarded_points": 10.0 if idx < 5 else 0.0} for idx, q in enumerate(questions)}
    db_session.commit()

    eval_res = evaluate_diagnostic_submission(
        db_session,
        diagnostic_uid=diag_data["diagnostic_uid"],
        attempt_id=attempt.id,
    )
    s_result = eval_res["skills_breakdown"][0]
    assert s_result["passed"] is False
    assert s_result["recommended_action"] == "offer_lower_diagnostic"
    assert s_result["lower_diagnostic_offered_level"] == 2


# ==============================================================================
# 8. INVIOLABLE ANTI-DEGRADATION: Existing Higher Proficiency Protection
# ==============================================================================
def test_existing_higher_proficiency_protection_anti_degradation(db_session):
    """Employee verified at L4 failing an L5 diagnostic is NEVER downgraded to L0 or overwritten."""
    tag = uuid.uuid4().hex[:6]
    company, dept, role, emp, user_emp, user_hr = _setup_org_and_employee(db_session, tag)

    # 1. Pre-existing verified Level 4 proficiency
    prior_asm = EmployeeSkillAssessment(
        assessment_uid=f"ASM-PRIOR-{tag}",
        company_id=company.id,
        employee_id=emp.id,
        skill_id="S001",
        assessed_level=4,
        provenance="Validated",
        assessed_on=date(2025, 1, 1),
        source_system="prior_certification",
    )
    db_session.add(prior_asm)
    db_session.commit()

    # 2. Takes Level 5 diagnostic and fails (scores 30%)
    diag_data = generate_diagnostic_assessment(
        db_session,
        employee_id=emp.id,
        company_id=company.id,
        skill_targets=[("S001", 5)],
        passing_threshold_percent=80.0,
    )
    attempt = AssessmentAttempt(
        attempt_uid=f"ATT-FAIL5-{tag}",
        company_id=company.id,
        assessment_id=diag_data["assessment_id"],
        employee_id=emp.id,
        status="SUBMITTED",
    )
    db_session.add(attempt)
    db_session.flush()

    questions = db_session.execute(
        select(AssessmentQuestion).where(AssessmentQuestion.assessment_id == diag_data["assessment_id"])
    ).scalars().all()
    attempt.answers_json = {str(q.id): {"correct": idx < 3, "awarded_points": 10.0 if idx < 3 else 0.0} for idx, q in enumerate(questions)}
    db_session.commit()

    eval_res = evaluate_diagnostic_submission(
        db_session,
        diagnostic_uid=diag_data["diagnostic_uid"],
        attempt_id=attempt.id,
    )

    # Verify highest verified proficiency remains Level 4!
    latest_asm = db_session.execute(
        select(EmployeeSkillAssessment)
        .where(
            EmployeeSkillAssessment.employee_id == emp.id,
            EmployeeSkillAssessment.skill_id == "S001",
            EmployeeSkillAssessment.provenance == "Validated",
        )
        .order_by(desc(EmployeeSkillAssessment.assessed_level))
    ).scalars().first()

    assert latest_asm.assessed_level == 4

    # Verify audit log recorded protection
    audit = db_session.execute(
        select(CompetencyRecognitionAudit).where(
            CompetencyRecognitionAudit.employee_id == emp.id,
            CompetencyRecognitionAudit.skill_id == "S001",
            CompetencyRecognitionAudit.action_type == "DIAGNOSTIC_FAIL_PROTECTED",
        )
    ).scalar_one()
    assert audit.was_downgrade_prevented is True
    assert "PROTECTED and NOT downgraded" in audit.justification


# ==============================================================================
# 9. Experience-Aware Role Gaps & Roadmap Generation
# ==============================================================================
def test_experience_aware_role_gaps_and_roadmap_generation(db_session):
    """Categorizes demonstrated vs unvalidated skills and generates personalized roadmap."""
    tag = uuid.uuid4().hex[:6]
    company, dept, role, emp, user_emp, user_hr = _setup_org_and_employee(db_session, tag)

    # Map S001 (SQL, L3) and S002 (Python, L3) to role
    db_session.add(
        RoleSkillMapping(
            pixel_id=f"PX-EXP-1-{tag}",
            company_id=company.id,
            department_id=dept.id,
            role_id=role.id,
            skill_id="S001",
            industry="Software",
            required_level=3,
            requirement_type="Core",
            importance="Core",
            lifecycle_status="Active",
            skill_trend="Current",
            demand_direction="Growing",
            observation_period="2024Q1",
            trend_rationale="Core SQL",
            confidence_score=0.9,
        )
    )
    db_session.add(
        RoleSkillMapping(
            pixel_id=f"PX-EXP-2-{tag}",
            company_id=company.id,
            department_id=dept.id,
            role_id=role.id,
            skill_id="S002",
            industry="Software",
            required_level=3,
            requirement_type="Core",
            importance="Core",
            lifecycle_status="Active",
            skill_trend="Current",
            demand_direction="Growing",
            observation_period="2024Q1",
            trend_rationale="Core Python",
            confidence_score=0.9,
        )
    )

    # Employee already has verified S001 at L3
    db_session.add(
        EmployeeSkillAssessment(
            assessment_uid=f"ASM-VER-{tag}",
            company_id=company.id,
            employee_id=emp.id,
            skill_id="S001",
            assessed_level=3,
            provenance="Validated",
            assessed_on=date.today(),
            source_system="manual",
        )
    )

    # Employee claims S002 at L3 but unverified
    db_session.add(
        EmployeeSkillClaim(
            claim_uid=f"CLM-EXP-{tag}",
            company_id=company.id,
            employee_id=emp.id,
            skill_id="S002",
            claimed_level=3,
            evidence_source="self_declaration",
            validation_status="unverified",
        )
    )
    db_session.commit()

    gaps = compute_experience_aware_role_gaps(
        db_session,
        employee_id=emp.id,
        target_role_id=role.id,
    )

    demonstrated_ids = [s["skill_id"] for s in gaps["skills_already_demonstrated"]]
    unvalidated_ids = [s["skill_id"] for s in gaps["skills_needing_validation"]]

    assert "S001" in demonstrated_ids
    assert "S002" in unvalidated_ids

    # Generate roadmap
    roadmap = generate_experience_aware_roadmap(
        db_session,
        employee_id=emp.id,
        target_role_id=role.id,
        daily_commitment_minutes=30,
    )
    assert roadmap["target_role_id"] == role.id
    assert "experience_context" in roadmap
    assert "S002" in roadmap["experience_context"]["recommended_diagnostic_skills"]


# ==============================================================================
# 10. Multi-Tenant Isolation & RBAC on Validation Engine
# ==============================================================================
def test_tenant_isolation_and_rbac_validation_engine(db_session, client):
    """Cross-tenant access is blocked with 403 Forbidden; employee cannot verify HR records."""
    tag = uuid.uuid4().hex[:6]
    company_a, dept_a, role_a, emp_a, user_emp_a, user_hr_a = _setup_org_and_employee(db_session, f"a-{tag}")
    company_b, dept_b, role_b, emp_b, user_emp_b, user_hr_b = _setup_org_and_employee(db_session, f"b-{tag}")

    # 1. User from Org B attempts to access Org A employee's claims
    headers_b = _auth_header(user_emp_b)
    resp_claims = client.get(
        f"/api/v1/validation/employees/{emp_a.id}/claims",
        headers=headers_b,
    )
    assert resp_claims.status_code == 403

    # 2. Employee attempt to call HR employment verification -> 403 Forbidden
    headers_emp_a = _auth_header(user_emp_a)
    resp_hr = client.patch(
        "/api/v1/validation/employment/99999/verify",
        json={"status": "verified"},
        headers=headers_emp_a,
    )
    assert resp_hr.status_code == 403
