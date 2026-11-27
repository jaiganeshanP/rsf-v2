from __future__ import annotations

import os
import uuid
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.ai.provider import (
    OpenAICompatibleLLMProvider,
    RoleGenerationInput,
    StubLLMProvider,
    get_llm_provider,
)
from app.auth import create_access_token
from app.database import get_db
from app.main import app
from app.models import Employee, EmployeeSkillAssessment, JobRole, User
from app.services.org_portal import (
    get_employee_all_assessments,
    get_employee_career_readiness,
    record_assessment,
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


def test_record_assessments_and_provenance(test_db_session: Session):
    db = test_db_session
    emp_id = "E001"
    skill_id = "S017"  # Node.js

    # 1. Self assessment by employee
    rec_self = record_assessment(
        db,
        employee_id=emp_id,
        skill_id=skill_id,
        assessed_level=2,
        provenance="Self-assessed",
        assessed_on=date(2025, 2, 1),
        assessor_name="Rahul Sharma",
        evidence="Completed personal pet project with Express.js",
        source_system="self_service",
        source_key=f"self_{uuid.uuid4().hex[:8]}",
        actor_user_id=1,
        actor_role="employee",
        actor_company_id="C001",
        actor_employee_id="E001",
    )
    assert rec_self.provenance == "Self-assessed"
    assert rec_self.assessed_level == 2

    # 2. Manager assessment by manager
    rec_mgr = record_assessment(
        db,
        employee_id=emp_id,
        skill_id=skill_id,
        assessed_level=3,
        provenance="Manager assessed",
        assessed_on=date(2025, 2, 10),
        assessor_name="Manager Dave",
        evidence="Delivered production backend service in Q1 sprint",
        source_system="annual_review",
        source_key=f"mgr_{uuid.uuid4().hex[:8]}",
        actor_user_id=2,
        actor_role="manager",
        actor_company_id="C001",
        actor_employee_id=db.get(Employee, emp_id).manager_id,
    )
    assert rec_mgr.provenance == "Manager assessed"
    assert rec_mgr.assessed_level == 3

    # 3. Duplicate source_key returns existing record idempotently
    dup_key = f"cert_{uuid.uuid4().hex[:8]}"
    rec_cert = record_assessment(
        db,
        employee_id=emp_id,
        skill_id=skill_id,
        assessed_level=4,
        provenance="Validated",
        assessed_on=date(2025, 2, 15),
        assessor_name="Cloud Certifier",
        evidence="Node.js Certified Developer Exam Certificate",
        source_system="certification",
        source_key=dup_key,
        actor_user_id=3,
        actor_role="hr_admin",
        actor_company_id="C001",
        actor_employee_id=None,
    )
    # Re-submitting the exact same source_key returns existing
    rec_dup = record_assessment(
        db,
        employee_id=emp_id,
        skill_id=skill_id,
        assessed_level=4,
        provenance="Validated",
        assessed_on=date(2025, 2, 15),
        assessor_name="Cloud Certifier",
        evidence="Duplicate attempt",
        source_system="certification",
        source_key=dup_key,
        actor_user_id=3,
        actor_role="hr_admin",
        actor_company_id="C001",
        actor_employee_id=None,
    )
    assert rec_dup.id == rec_cert.id

    # 4. Assessment history endpoint
    history = get_employee_all_assessments(db, emp_id, skill_id=skill_id, limit=200)
    assert history["total"] >= 3
    provenances = [item["provenance"] for item in history["items"]]
    assert "Validated" in provenances
    assert "Manager assessed" in provenances
    assert "Self-assessed" in provenances


def test_career_readiness_calculation(test_db_session: Session):
    db = test_db_session
    emp_id = "E001"
    role_id = "R004"  # Backend Developer

    readiness = get_employee_career_readiness(db, emp_id, role_id)

    assert readiness["employee_id"] == emp_id
    assert readiness["role_id"] == role_id
    assert readiness["mandatory_skills_count"] > 0
    assert 0.0 <= readiness["mandatory_coverage_percent"] <= 100.0
    assert 0.0 <= readiness["overall_coverage_percent"] <= 100.0
    assert 0.0 <= readiness["assessment_coverage_percent"] <= 100.0
    assert readiness["readiness_level"] in (
        "Job-Ready",
        "High Potential",
        "Development Required",
        "Assessment Incomplete",
    )
    assert readiness["recommended_action"] != ""

    # Verify that unassessed skills are clearly listed and NOT assumed to be 0
    for unassessed in readiness["unassessed_skills"]:
        assert unassessed["actual_level"] is None
        assert unassessed["gap_levels"] is None
        assert unassessed["status"] == "not_assessed"


def test_ai_provider_abstraction_and_graceful_fallback():
    # 1. Stub Provider
    stub = StubLLMProvider()
    framework_out = stub.generate_role_framework(
        RoleGenerationInput(job_role="Python Developer", domain="Software Engineering")
    )
    assert framework_out.canonical_role != ""
    assert len(framework_out.skills) > 0
    assert framework_out.provider_name in ("stub", "curated_catalog")

    # Study recommendations
    gaps = [
        {"skill_name": "Apache Spark", "required_level": 4, "actual_level": 2, "gap_levels": 2},
        {"skill_name": "Kafka", "required_level": 3, "actual_level": None, "gap_levels": 3},
    ]
    recs = stub.generate_study_recommendations("Alice", "Data Engineer", gaps)
    assert len(recs) == 2
    assert recs[0]["skill_name"] == "Apache Spark"
    assert recs[0]["estimated_hours"] > 0
    assert "action_items" in recs[0]

    # 2. OpenAI Compatible Provider with unreachable URL -> Graceful Fallback
    resilient_provider = OpenAICompatibleLLMProvider(
        api_key="sk-test-mock",
        base_url="http://127.0.0.1:59999/v1",  # Unreachable local port
        model="gpt-4o-mini",
        timeout=1.0,
        max_retries=1,
    )
    # Provider failures stay explicit. Catalog fallback is chosen before AI by the generator.
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as error:
        resilient_provider.generate_role_framework(RoleGenerationInput(job_role="Python Developer", domain="Software Engineering"))
    assert error.value.status_code == 503

    fallback_recs = resilient_provider.generate_study_recommendations("Alice", "Data Engineer", gaps)
    assert len(fallback_recs) == 2


def test_career_readiness_api_endpoint(client: TestClient, test_db_session: Session):
    db = test_db_session
    user_e001 = db.query(User).filter(User.email == "emp.finedge@rsf.local").first()
    token = create_access_token(user_e001)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Career readiness endpoint
    resp = client.get("/api/v1/org/employees/E001/career-readiness/R004", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["employee_id"] == "E001"
    assert data["role_id"] == "R004"
    assert "readiness_level" in data
    assert "mandatory_coverage_percent" in data

    # 2. Employee all assessments endpoint
    resp_asmts = client.get("/api/v1/org/employees/E001/assessments", headers=headers)
    assert resp_asmts.status_code == 200
    asmts = resp_asmts.json()
    assert asmts["total"] >= 1
    assert "items" in asmts

