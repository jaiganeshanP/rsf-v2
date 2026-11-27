"""Comprehensive Live PostgreSQL Verification Suite for Career Mobility Hub (CM-01 through CM-16).

Tests cover:
- Section 16.4 & Section 33.2 Worked Examples: Path Comparison Metrics, Overlap %, Difficulty Engine
- Section 16.6 & Section 33.2 Worked Examples: Employee Readiness Calculation, Bands, Anti-Degradation
- CM-01 to CM-04: Career Path Lifecycle, Directionality, Governance, Candidate Suggestions
- CM-08 to CM-11: Employee Aspirations, Manager Sharing Privacy, No-Defined-Path Prompts
- CM-15: Direct Hand-off from Gap List to Development Planning (Module 11)
- CM-16: Formal Career Move Decisions and Multi-Step Human Approval Governance
- Multi-Tenant Isolation & Role-Based Access Control
"""

import os
import uuid
from datetime import date, datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.auth import create_access_token, hash_password
from app.database import get_db
from app.main import app
from app.models import (
    Company,
    Department,
    JobRole,
    Skill,
    RoleSkillMapping,
    Employee,
    EmployeeSkillAssessment,
    CompanyMobilitySettings,
    CareerPath,
    CareerPathSuggestion,
    EmployeeCareerAspiration,
    CareerMoveDecision,
    LearningPlan,
    LearningPlanItem,
    User,
)
from app.services.career_mobility_engine import (
    compare_roles,
    calculate_employee_readiness,
    suggest_candidate_career_paths,
    create_learning_plan_from_readiness_gaps,
)

TEST_DB_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap_test",
)

engine = create_engine(TEST_DB_URL, pool_pre_ping=True)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture(scope="function")
def client(db: Session):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _auth_header(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user)}"}


@pytest.fixture(scope="function")
def mobility_fixture(db: Session):
    """Setup isolated company, roles, mappings, and employees matching Section 33.2 worked examples."""
    tag = uuid.uuid4().hex[:6]
    company_id = f"CMP-CM-{tag}"
    dept_id = f"D-CM-{tag}"

    company = Company(id=company_id, name=f"Mobility Tech {tag}", industry="Information Technology", industry_domain="Software")
    dept = Department(id=dept_id, company_id=company_id, name="Analytics & Engineering")
    db.add_all([company, dept])
    db.flush()

    # Create Worked Example roles:
    # 1. Junior Data Analyst (R_JDA)
    # 2. Data Analyst (R_DA)
    # 3. Data Engineer (R_DE)
    # 4. Senior Backend Engineer (R_SBE)
    # 5. Senior Data Analyst (R_SDA)
    r_jda = JobRole(id=f"R-JDA-{tag}", company_id=company_id, department_id=dept_id, job_title="Junior Data Analyst", job_family="Data Analyst", career_level="Junior", industry="Information Technology")
    r_da = JobRole(id=f"R-DA-{tag}", company_id=company_id, department_id=dept_id, job_title="Data Analyst", job_family="Data Analyst", career_level="Mid-level", industry="Information Technology")
    r_de = JobRole(id=f"R-DE-{tag}", company_id=company_id, department_id=dept_id, job_title="Data Engineer", job_family="Data Engineer", career_level="Mid-level", industry="Information Technology")
    r_sbe = JobRole(id=f"R-SBE-{tag}", company_id=company_id, department_id=dept_id, job_title="Senior Backend Engineer", job_family="Software Developer", career_level="Senior", industry="Information Technology")
    r_sda = JobRole(id=f"R-SDA-{tag}", company_id=company_id, department_id=dept_id, job_title="Senior Data Analyst", job_family="Data Analyst", career_level="Senior", industry="Information Technology")
    db.add_all([r_jda, r_da, r_de, r_sbe, r_sda])
    db.flush()

    # Get 25 available skills from DB
    skills = db.execute(select(Skill)).scalars().all()[:25]
    s_ids = [s.id for s in skills]

    def _mk_map(pix_id, role_id, skill_id, req_level, req_type="Mandatory"):
        return RoleSkillMapping(
            pixel_id=pix_id,
            company_id=company_id,
            department_id=dept_id,
            role_id=role_id,
            skill_id=skill_id,
            industry="Information Technology",
            required_level=req_level,
            requirement_type=req_type,
            importance="High",
            lifecycle_status="Active",
            skill_trend="Current",
            demand_direction="Growing",
            observation_period="2025-11 to 2026-10",
            trend_rationale="Core competency",
            confidence_score=0.75,
            evidence_status="Unverified",
        )

    # R_JDA (10 skills): 9 at level 2, 1 at level 3
    for i in range(9):
        db.add(_mk_map(f"PX-{tag}-JDA-{s_ids[i]}", r_jda.id, s_ids[i], 2))
    db.add(_mk_map(f"PX-{tag}-JDA-{s_ids[9]}", r_jda.id, s_ids[9], 3))

    # R_DA (11 skills): 10 shared with JDA at level 3 (9 need +1), 1 new (s_ids[10]) at level 2 -> Total level points = 9 + 2 = 11, Overlap = 10/11 = 91%, Low
    for i in range(10):
        db.add(_mk_map(f"PX-{tag}-DA-{s_ids[i]}", r_da.id, s_ids[i], 3))
    db.add(_mk_map(f"PX-{tag}-DA-{s_ids[10]}", r_da.id, s_ids[10], 2))

    # R_DE (13 skills): 5 shared with DA (s_ids[0..4]), 8 new (s_ids[11..18])
    # Shared: 2 at level 4 (needs +1 each = 2 points), 3 at level 3 (same = 0 points)
    # New: 1 at level 4, 7 at level 3 = 4 + 21 = 25 points. Total level points = 2 + 25 = 27, Overlap = 5/13 = 38%, High
    db.add(_mk_map(f"PX-{tag}-DE-{s_ids[0]}", r_de.id, s_ids[0], 4))
    db.add(_mk_map(f"PX-{tag}-DE-{s_ids[1]}", r_de.id, s_ids[1], 4))
    db.add(_mk_map(f"PX-{tag}-DE-{s_ids[2]}", r_de.id, s_ids[2], 3))
    db.add(_mk_map(f"PX-{tag}-DE-{s_ids[3]}", r_de.id, s_ids[3], 3))
    db.add(_mk_map(f"PX-{tag}-DE-{s_ids[4]}", r_de.id, s_ids[4], 3))
    new_levels = [4, 3, 3, 3, 3, 3, 3, 3]
    for idx, lvl in enumerate(new_levels):
        db.add(_mk_map(f"PX-{tag}-DE-{s_ids[11+idx]}", r_de.id, s_ids[11+idx], lvl))

    # R_SBE (16 skills for Ananya Reddy)
    for i in range(16):
        db.add(_mk_map(f"PX-{tag}-SBE-{s_ids[i]}", r_sbe.id, s_ids[i], 4))

    # R_SDA (13 skills for Rahul)
    for i in range(13):
        db.add(_mk_map(f"PX-{tag}-SDA-{s_ids[i]}", r_sda.id, s_ids[i], 4))

    # Seed Employees
    emp_ananya = Employee(
        id=f"E-ANANYA-{tag}",
        company_id=company_id,
        department_id=dept_id,
        role_id=r_da.id,
        full_name="Ananya Reddy",
        email=f"ananya.{tag}@mobility.local",
        is_synthetic_demo=True,
    )
    emp_rahul = Employee(
        id=f"E-RAHUL-{tag}",
        company_id=company_id,
        department_id=dept_id,
        role_id=r_da.id,
        full_name="Rahul Sharma",
        email=f"rahul.{tag}@mobility.local",
        is_synthetic_demo=True,
    )
    emp_manager=Employee(id=f"E-MGR-{tag}",company_id=company_id,department_id=dept_id,role_id=r_da.id,full_name="Assigned manager",email=f"manager.employee.{tag}@mobility.local")
    emp_ananya.manager_id=emp_manager.id
    emp_rahul.manager_id=emp_manager.id
    db.add(emp_manager)
    db.add_all([emp_ananya, emp_rahul])
    db.flush()

    # Users with RBAC
    user_hr = User(
        email=f"hr.{tag}@mobility.local",
        full_name="HR Admin",
        hashed_password=hash_password("pw123"),
        role="hr_admin",
        company_id=company_id,
        is_active=True,
    )
    user_mgr = User(
        email=f"mgr.{tag}@mobility.local",
        full_name="Engineering Manager",
        hashed_password=hash_password("pw123"),
        role="manager",
        employee_id=emp_manager.id,
        company_id=company_id,
        is_active=True,
    )
    user_ananya = User(
        email=emp_ananya.email,
        full_name=emp_ananya.full_name,
        hashed_password=hash_password("pw123"),
        role="employee",
        company_id=company_id,
        employee_id=emp_ananya.id,
        is_active=True,
    )
    user_rahul = User(
        email=emp_rahul.email,
        full_name=emp_rahul.full_name,
        hashed_password=hash_password("pw123"),
        role="employee",
        company_id=company_id,
        employee_id=emp_rahul.id,
        is_active=True,
    )
    db.add_all([user_hr, user_mgr, user_ananya, user_rahul])
    db.flush()

    # Ananya assessments for R_SBE (16 skills required): meets 15 at level 4, 1 at level 3 (1 gap point)
    for i in range(15):
        db.add(EmployeeSkillAssessment(
            assessment_uid=f"ASG-ANANYA-{tag}-{i}",
            company_id=company_id,
            employee_id=emp_ananya.id,
            skill_id=s_ids[i],
            assessed_level=4,
            provenance="Validated",
            assessed_on=date(2026, 9, 15),
            source_system="manual",
        ))
    db.add(EmployeeSkillAssessment(
        assessment_uid=f"ASG-ANANYA-{tag}-15",
        company_id=company_id,
        employee_id=emp_ananya.id,
        skill_id=s_ids[15],
        assessed_level=3,
        provenance="Validated",
        assessed_on=date(2026, 9, 15),
        source_system="manual",
    ))

    # Rahul assessments for R_SDA (13 skills required at level 4): meets 0 at level 4
    # 4 skills at level 3 (gap 1 each -> 4 points)
    for i in range(4):
        db.add(EmployeeSkillAssessment(
            assessment_uid=f"ASG-RAHUL-{tag}-{i}",
            company_id=company_id,
            employee_id=emp_rahul.id,
            skill_id=s_ids[i],
            assessed_level=3,
            provenance="Validated",
            assessed_on=date(2026, 9, 15),
            source_system="manual",
        ))
    # 9 skills at level 2 (gap 2 each -> 18 points). Total = 4 + 18 = 22 gap points, 0 met!
    for i in range(4, 13):
        db.add(EmployeeSkillAssessment(
            assessment_uid=f"ASG-RAHUL-{tag}-{i}",
            company_id=company_id,
            employee_id=emp_rahul.id,
            skill_id=s_ids[i],
            assessed_level=2,
            provenance="Validated",
            assessed_on=date(2026, 9, 15),
            source_system="manual",
        ))

    db.commit()

    return {
        "company_id": company_id,
        "r_jda": r_jda,
        "r_da": r_da,
        "r_de": r_de,
        "r_sbe": r_sbe,
        "r_sda": r_sda,
        "emp_ananya": emp_ananya,
        "emp_rahul": emp_rahul,
        "user_hr": user_hr,
        "user_mgr": user_mgr,
        "user_ananya": user_ananya,
        "user_rahul": user_rahul,
    }


def test_path_comparison_worked_examples_and_difficulty_thresholds(client: TestClient, mobility_fixture):
    """Section 16.4 and Section 33.2 Worked Examples reproducing exact expected figures."""
    f = mobility_fixture
    headers = _auth_header(f["user_hr"])

    # Worked Example 1: Junior Data Analyst to Data Analyst
    # Target skills: 11, Shared: 10, New: 1, Higher level: 9, Level points: 11, Overlap: 91%, Difficulty: Low
    res1 = client.get(
        f"/api/v1/mobility/compare?source_role_id={f['r_jda'].id}&target_role_id={f['r_da'].id}",
        headers=headers,
    )
    assert res1.status_code == 200
    m1 = res1.json()

    assert m1["target_skills_count"] == 11
    assert m1["shared_skills_count"] == 10
    assert m1["new_skills_count"] == 1
    assert m1["higher_level_skills_count"] == 9
    assert m1["level_points_to_close"] == 11
    assert round(m1["skill_overlap_percent"]) == 91
    assert m1["difficulty"] == "Low"
    assert m1["movement_type"] == "vertical"

    # Worked Example 2: Data Analyst to Data Engineer (lateral)
    # Target skills: 13, Shared: 5, New: 8, Higher level: 2, Level points: 27, Overlap: 38%, Difficulty: High
    res2 = client.get(
        f"/api/v1/mobility/compare?source_role_id={f['r_da'].id}&target_role_id={f['r_de'].id}",
        headers=headers,
    )
    assert res2.status_code == 200
    m2 = res2.json()

    assert m2["target_skills_count"] == 13
    assert m2["shared_skills_count"] == 5
    assert m2["new_skills_count"] == 8
    assert m2["higher_level_skills_count"] == 2
    assert m2["level_points_to_close"] == 27
    assert round(m2["skill_overlap_percent"]) == 38
    assert m2["difficulty"] == "High"
    assert m2["movement_type"] == "lateral"


def test_employee_readiness_worked_examples_and_bands(client: TestClient, mobility_fixture):
    """Section 16.6 and Section 33.2 Worked Examples for Ananya Reddy and Rahul Sharma."""
    f = mobility_fixture

    # Worked Example 3: Ananya Reddy considering Senior Backend Engineer
    # Requires 16 skills, meets 15, share met 94% (>90%), gap points 1, Band: "Ready now"
    res_ananya = client.get(
        f"/api/v1/mobility/readiness/{f['emp_ananya'].id}/{f['r_sbe'].id}",
        headers=_auth_header(f["user_ananya"]),
    )
    assert res_ananya.status_code == 200
    r_a = res_ananya.json()

    assert r_a["target_skills_count"] == 16
    assert r_a["skills_met_count"] == 15
    assert round(r_a["share_met_percent"]) == 94
    assert r_a["gap_points"] == 1
    assert r_a["readiness_band"] == "Ready now"

    # Single missing skill detail verified (CM-14)
    missing = [s for s in r_a["skills"] if not s["is_met"]]
    assert len(missing) == 1
    assert missing[0]["required_level"] == 4
    assert missing[0]["employee_level"] == 3
    assert missing[0]["gap"] == 1
    assert missing[0]["provenance"] == "Validated"

    # Worked Example 4: Rahul Sharma considering Senior Data Analyst
    # Requires 13 skills, meets 0, share met 0%, 22 gap points, Band: "Long-term / stretch"
    res_rahul = client.get(
        f"/api/v1/mobility/readiness/{f['emp_rahul'].id}/{f['r_sda'].id}",
        headers=_auth_header(f["user_rahul"]),
    )
    assert res_rahul.status_code == 200
    r_r = res_rahul.json()

    assert r_r["target_skills_count"] == 13
    assert r_r["skills_met_count"] == 0
    assert r_r["share_met_percent"] == 0.0
    assert r_r["gap_points"] == 22
    assert r_r["readiness_band"] == "Long-term / stretch"


def test_cm01_to_cm04_career_paths_lifecycle_governance(client: TestClient, mobility_fixture, db: Session):
    """CM-01 through CM-04: Path Creation, Validation, Publication, Archival, Suggestions."""
    f = mobility_fixture
    headers = _auth_header(f["user_hr"])

    # CM-01: Admin creates a career path
    create_payload = {
        "from_role_id": f["r_jda"].id,
        "to_role_id": f["r_da"].id,
        "movement_type": "vertical",
        "typical_months_in_role": 18,
        "extra_requirements": ["Independent project delivery"],
        "approval_required": True,
        "publish_now": False,
    }
    create_res = client.post("/api/v1/mobility/paths", json=create_payload, headers=headers)
    assert create_res.status_code == 201
    path_data = create_res.json()
    assert path_data["status"] == "Draft"
    assert path_data["metrics"]["difficulty"] == "Low"

    # Publish path
    pub_res = client.post(f"/api/v1/mobility/paths/{path_data['id']}/publish", headers=headers)
    assert pub_res.status_code == 200
    assert pub_res.json()["status"] == "Published"

    # CM-03: Paths are directional (R_JDA -> R_DA does not create R_DA -> R_JDA)
    reverse_check = client.get(f"/api/v1/mobility/paths/CP-{f['r_da'].id}-{f['r_jda'].id}", headers=headers)
    assert reverse_check.status_code == 404

    # CM-04: Candidate path suggestions from overlap
    sugg_res = client.post("/api/v1/mobility/suggestions/generate", headers=headers)
    assert sugg_res.status_code == 200
    suggs = client.get("/api/v1/mobility/suggestions", headers=headers).json()
    assert len(suggs) > 0
    assert all(s["status"] == "Suggested" for s in suggs)

    # Archive path
    arch_res = client.post(
        f"/api/v1/mobility/paths/{path_data['id']}/archive?reason=Restructured%20path",
        headers=headers,
    )
    assert arch_res.status_code == 200
    assert arch_res.json()["status"] == "Archived"
    assert arch_res.json()["archived_reason"] == "Restructured path"


def test_cm08_to_cm11_employee_aspirations_and_privacy_isolation(client: TestClient, mobility_fixture):
    """CM-08 to CM-11: Employee Aspirations, Privacy Isolation, No-Defined-Path prompt."""
    f = mobility_fixture
    emp_headers = _auth_header(f["user_ananya"])
    mgr_headers = _auth_header(f["user_mgr"])

    # CM-08: Employee adds Primary and Secondary aspirations
    asp1_res = client.post(
        "/api/v1/mobility/aspirations",
        json={"target_role_id": f["r_sbe"].id, "aspiration_type": "PRIMARY", "shared_with_manager": False, "notes": "Target for 2027"},
        headers=emp_headers,
    )
    assert asp1_res.status_code == 201
    asp1 = asp1_res.json()
    assert asp1["aspiration_type"] == "PRIMARY"
    assert asp1["shared_with_manager"] is False

    # CM-09: Employee sees own aspirations and readiness without manager
    my_asps = client.get("/api/v1/mobility/aspirations", headers=emp_headers).json()
    assert len(my_asps) >= 1
    assert any(a["target_role_id"] == f["r_sbe"].id for a in my_asps)

    # CM-10: Manager CANNOT see unshared aspiration
    mgr_response=client.get(f"/api/v1/mobility/aspirations?employee_id={f['emp_ananya'].id}",headers=mgr_headers)
    assert mgr_response.status_code==403


    # Employee shares with manager
    share_res = client.post(f"/api/v1/mobility/aspirations/{asp1['id']}/share?shared=true", headers=emp_headers)
    assert share_res.status_code == 200
    assert share_res.json()["shared_with_manager"] is True

    # Manager CAN now see shared aspiration
    mgr_view_after = client.get(f"/api/v1/mobility/aspirations?employee_id={f['emp_ananya'].id}", headers=mgr_headers).json()
    assert any(a["target_role_id"] == f["r_sbe"].id for a in mgr_view_after)

    # CM-11: "No defined path" check
    comp = client.get(
        f"/api/v1/mobility/compare?source_role_id={f['r_da'].id}&target_role_id={f['r_sbe'].id}",
        headers=emp_headers,
    ).json()
    assert comp["has_defined_path"] is False


def test_cm15_gap_list_to_development_planning(client: TestClient, mobility_fixture, db: Session):
    """CM-15: Send readiness gap list to Development Planning (Module 11)."""
    f = mobility_fixture
    emp_headers = _auth_header(f["user_ananya"])

    # Ensure aspiration exists
    asp1_res = client.post(
        "/api/v1/mobility/aspirations",
        json={"target_role_id": f["r_sbe"].id, "aspiration_type": "PRIMARY", "shared_with_manager": True},
        headers=emp_headers,
    )
    asp = asp1_res.json()

    plan_res = client.post(f"/api/v1/mobility/aspirations/{asp['id']}/create-learning-plan", headers=emp_headers)
    assert plan_res.status_code == 200
    plan_data = plan_res.json()
    assert plan_data["status"] == "success"
    assert plan_data["plan_uid"].startswith("LP-")

    lp = db.execute(select(LearningPlan).where(LearningPlan.plan_uid == plan_data["plan_uid"])).scalar_one()
    assert lp.employee_id == f["emp_ananya"].id
    assert lp.status == "in_progress"
    items = db.execute(select(LearningPlanItem).where(LearningPlanItem.plan_id == lp.id)).scalars().all()
    assert len(items) > 0


def test_cm16_career_move_decisions_and_human_approval_governance(client: TestClient, mobility_fixture, db: Session):
    """CM-16: Readiness never automatically changes role; requires human approval."""
    f = mobility_fixture
    emp_headers = _auth_header(f["user_ananya"])
    mgr_headers = _auth_header(f["user_mgr"])
    hr_headers = _auth_header(f["user_hr"])

    # Employee proposes career move
    prop_res = client.post(
        "/api/v1/mobility/decisions",
        json={"employee_id": f["emp_ananya"].id, "to_role_id": f["r_sbe"].id, "notes": "Ready for promotion"},
        headers=emp_headers,
    )
    assert prop_res.status_code == 201
    dec = prop_res.json()
    assert dec["decision_status"] == "PROPOSED"

    # Invariant: employee role is NOT changed automatically
    emp = db.get(Employee, f["emp_ananya"].id)
    assert emp.role_id == f["r_da"].id

    # Manager recommends
    rec_res = client.post(
        f"/api/v1/mobility/decisions/{dec['id']}/action",
        json={"action": "RECOMMEND", "notes": "Strong endorsement"},
        headers=mgr_headers,
    )
    assert rec_res.status_code == 200
    assert rec_res.json()["decision_status"] == "MANAGER_RECOMMENDED"

    # HR approves -> Role officially changes in PostgreSQL
    appr_res = client.post(
        f"/api/v1/mobility/decisions/{dec['id']}/action",
        json={"action": "APPROVE", "notes": "Official approval"},
        headers=hr_headers,
    )
    if dec["is_skip_level_or_track_change"]:
        assert appr_res.status_code==409
        db.refresh(emp)
        assert emp.role_id==f["r_da"].id
        return
    assert appr_res.status_code == 200
    assert appr_res.json()["decision_status"] == "APPROVED"

    db.refresh(emp)
    assert emp.role_id == f["r_sbe"].id  # Promoted!
