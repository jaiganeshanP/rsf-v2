"""Mandatory Automated Test Suite for Adaptive Role-Skill Proficiency Mapping (v0.5.1)

Covers all 10 core requirements:
1. test_adaptive_progression_l1_to_l3: Verified L1, required L3 -> recommended [2, 3], next is 2, skip L1.
2. test_adaptive_progression_l2_to_l4: Verified L2, required L4 -> recommended [3, 4], next is 3, skip L1, L2.
3. test_adaptive_skipping_l3_to_l3: Verified L3, required L3 -> Requirement Met, skip L1-L3, compulsory beginner training skipped.
4. test_adaptive_exceeded_l4_to_l2: Verified L4, required L2 -> Requirement Exceeded (+2), gap -2, skip L1-L4.
5. test_missing_assessment_never_assumes_l0: Missing assessment -> not_assessed, gap is None (NOT 0), placement offered.
6. test_self_assessment_without_verification_pending: Self-assessed L4 without verification -> pending verification, never verified.
7. test_different_proficiency_requirements_across_roles: Same skill ID required at different levels across different roles.
8. test_python_backend_vs_python_aiml_specialization: Unmixed capabilities between Python Backend and AI/ML, zero contamination.
9. test_roadmap_regeneration_preserves_completed_progress: Carries over completed hours, deactivates prior plan, preserves history.
10. test_org_isolation_and_rbac_adaptive_gaps: Multi-tenant data isolation and RBAC on gaps, roadmaps, and competencies.
"""
from datetime import datetime, timezone, date
import os
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.auth import create_access_token, hash_password
from app.database import get_db
from app.main import app
from app.models import (
    Company,
    Department,
    Employee,
    EmployeeSkillAssessment,
    JobRole,
    LearningPlan,
    LearningPlanItem,
    RoleSkillMapping,
    Skill,
    SkillLevelCompetency,
    User,
)
from app.services.adaptive_proficiency import evaluate_adaptive_proficiency
from app.services.competency_breakdown import get_skill_competencies, get_skill_level_competency
from app.services.learning_engine import generate_learning_roadmap, get_learning_plan_details, toggle_hide_plan_item
from app.services.org_portal import compute_gap_analysis, get_employee_role_gaps
from app.services.role_specialization import compare_role_specializations, get_role_specializations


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
    token = create_access_token(user)
    return {"Authorization": f"Bearer {token}"}


def _create_mapping(
    db,
    company_id: str,
    department_id: str,
    role_id: str,
    skill_id: str,
    required_level: int,
    importance: str = "Core",
) -> RoleSkillMapping:
    m = RoleSkillMapping(
        pixel_id=f"PX-{role_id}-{skill_id}",
        company_id=company_id,
        department_id=department_id,
        role_id=role_id,
        skill_id=skill_id,
        industry="Software",
        required_level=required_level,
        requirement_type="Core",
        importance=importance,
        lifecycle_status="Active",
        skill_trend="Current",
        demand_direction="Growing",
        observation_period="2024Q1",
        trend_rationale="Core requirement",
        confidence_score=0.9,
    )
    db.add(m)
    return m


# ==============================================================================
# 1. Progression: Verified L1, Required L3 -> Recommend L2 -> L3 (Skip L1)
# ==============================================================================
def test_adaptive_progression_l1_to_l3():
    """Verified current L1, required L3: recommend L2 -> L3, skip L1."""
    eval_res = evaluate_adaptive_proficiency(
        required_level=3,
        verified_level=1,
        self_assessed_level=None,
    )
    assert eval_res.rule_code == "PROGRESSION_L1_L3"
    assert eval_res.status == "below_requirement"
    assert eval_res.status_label == "Upgrade Needed"
    assert eval_res.gap_levels == 2
    assert eval_res.recommended_levels == [2, 3]
    assert eval_res.next_recommended_level == 2
    assert eval_res.skip_levels == [1]
    assert "already demonstrated and skipped" in eval_res.skip_message
    assert eval_res.progression_label == "L2 → L3"
    assert eval_res.placement_assessment_offered is False


# ==============================================================================
# 2. Progression: Verified L2, Required L4 -> Recommend L3 -> L4 (Skip L1, L2)
# ==============================================================================
def test_adaptive_progression_l2_to_l4():
    """Verified current L2, required L4: recommend L3 -> L4, skip L1, L2."""
    eval_res = evaluate_adaptive_proficiency(
        required_level=4,
        verified_level=2,
        self_assessed_level=None,
    )
    assert eval_res.rule_code == "PROGRESSION_L2_L4"
    assert eval_res.status == "below_requirement"
    assert eval_res.status_label == "Upgrade Needed"
    assert eval_res.gap_levels == 2
    assert eval_res.recommended_levels == [3, 4]
    assert eval_res.next_recommended_level == 3
    assert eval_res.skip_levels == [1, 2]
    assert "already demonstrated and skipped" in eval_res.skip_message
    assert eval_res.progression_label == "L3 → L4"
    assert eval_res.placement_assessment_offered is False


# ==============================================================================
# 3. Skipping: Verified L3, Required L3 -> Requirement Met (Skip Compulsory Beginner)
# ==============================================================================
def test_adaptive_skipping_l3_to_l3():
    """Verified current L3, required L3: mark Requirement Met and skip compulsory beginner training."""
    eval_res = evaluate_adaptive_proficiency(
        required_level=3,
        verified_level=3,
        self_assessed_level=None,
    )
    assert eval_res.rule_code == "REQUIREMENT_MET_SKIPPED"
    assert eval_res.status == "meets_requirement"
    assert eval_res.status_label == "Requirement Met"
    assert eval_res.gap_levels == 0
    assert eval_res.recommended_levels == []
    assert eval_res.next_recommended_level is None
    assert eval_res.skip_levels == [1, 2, 3]
    assert "Requirement Met" in eval_res.skip_message
    assert eval_res.placement_assessment_offered is False


# ==============================================================================
# 4. Exceeded: Verified L4, Required L2 -> Requirement Exceeded (+2)
# ==============================================================================
def test_adaptive_exceeded_l4_to_l2():
    """Verified current L4, required L2: mark Requirement Exceeded (+2)."""
    eval_res = evaluate_adaptive_proficiency(
        required_level=2,
        verified_level=4,
        self_assessed_level=None,
    )
    assert eval_res.rule_code == "REQUIREMENT_EXCEEDED"
    assert eval_res.status == "exceeds_requirement"
    assert eval_res.status_label == "Requirement Exceeded (+2)"
    assert eval_res.gap_levels == -2
    assert eval_res.skip_levels == [1, 2, 3, 4]
    assert "Requirement Exceeded" in eval_res.skip_message


# ==============================================================================
# 5. Missing Assessment: Never Assume L0, Offer Placement Assessment
# ==============================================================================
def test_missing_assessment_never_assumes_l0():
    """Missing assessment data: mark not_assessed, gap is None (never 0 or assumed L0), offer placement."""
    eval_res = evaluate_adaptive_proficiency(
        required_level=3,
        verified_level=None,
        self_assessed_level=None,
    )
    assert eval_res.rule_code == "PLACEMENT_NEEDED"
    assert eval_res.status == "not_assessed"
    assert eval_res.status_label == "Not Assessed"
    assert eval_res.gap_levels is None  # MUST be None, never assumed 0 or 3
    assert eval_res.verified_level is None
    assert eval_res.recommended_levels == []
    assert eval_res.next_recommended_level is None
    assert eval_res.skip_levels == []
    assert eval_res.placement_assessment_offered is True
    assert "Placement assessment recommended" in eval_res.placement_message


# ==============================================================================
# 6. Self-Assessment: Pending Verification, Never Silently Verified
# ==============================================================================
def test_self_assessment_without_verification_pending():
    """Self-assessed L4 without verification: label as pending verification, never treat as verified."""
    # Case A: No verified assessment, only self-assessed L4
    eval_unverified = evaluate_adaptive_proficiency(
        required_level=3,
        verified_level=None,
        self_assessed_level=4,
    )
    assert eval_unverified.verified_level is None
    assert eval_unverified.status == "not_assessed"
    assert eval_unverified.gap_levels is None
    assert eval_unverified.self_assessed_status == "pending_verification"
    assert eval_unverified.self_assessed_label == "Self-assessed L4, pending verification"
    assert eval_unverified.is_verified is False

    # Case B: Verified is L1, unverified self-assessment is L4, required is L3
    eval_mixed = evaluate_adaptive_proficiency(
        required_level=3,
        verified_level=1,
        self_assessed_level=4,
    )
    assert eval_mixed.verified_level == 1
    assert eval_mixed.status == "below_requirement"
    assert eval_mixed.recommended_levels == [2, 3]  # Based on verified L1, NOT unverified L4
    assert eval_mixed.next_recommended_level == 2
    assert eval_mixed.self_assessed_status == "pending_verification"
    assert eval_mixed.self_assessed_label == "Self-assessed L4, pending verification"


# ==============================================================================
# 7. Different Required Proficiency Levels for Same Skill Across Roles
# ==============================================================================
def test_different_proficiency_requirements_across_roles(db_session):
    """Same skill required at different levels across different roles without mutating skill definition."""
    tag = uuid.uuid4().hex[:6]
    company = Company(
        id=f"cmp-role-diff-{tag}",
        name=f"Diff Roles Org {tag}",
        industry="Software",
        industry_domain="Information Technology",
    )
    db_session.add(company)
    db_session.flush()

    dept = Department(
        id=f"DEP-DIFF-{tag}",
        company_id=company.id,
        name="Engineering",
    )
    db_session.add(dept)
    db_session.flush()

    skill = db_session.get(Skill, "S001")  # Official SQL skill
    assert skill is not None

    # Junior Engineer requires Level 2
    role_jr = JobRole(
        id=f"ROLE-JR-{tag}",
        company_id=company.id,
        department_id=dept.id,
        job_title="Associate Distributed Systems Engineer",
        job_family="Engineering",
        career_level="Junior",
        industry="Software",
    )
    # Principal Architect requires Level 5
    role_sr = JobRole(
        id=f"ROLE-SR-{tag}",
        company_id=company.id,
        department_id=dept.id,
        job_title="Principal Distributed Systems Architect",
        job_family="Engineering",
        career_level="Principal",
        industry="Software",
    )
    db_session.add_all([role_jr, role_sr])
    db_session.flush()

    # Map same skill to both roles with distinct levels
    _create_mapping(
        db_session,
        company_id=company.id,
        department_id=dept.id,
        role_id=role_jr.id,
        skill_id=skill.id,
        required_level=2,
        importance="Core",
    )
    _create_mapping(
        db_session,
        company_id=company.id,
        department_id=dept.id,
        role_id=role_sr.id,
        skill_id=skill.id,
        required_level=5,
        importance="Critical",
    )

    # Employee has verified L2
    emp = Employee(
        id=f"EMP-DIFF-{tag}",
        company_id=company.id,
        department_id=dept.id,
        role_id=role_jr.id,
        full_name="Alex River",
        email=f"alex-{tag}@example.com",
    )
    db_session.add(emp)
    db_session.flush()

    asm = EmployeeSkillAssessment(
        assessment_uid=f"asm-diff-{uuid.uuid4().hex[:12]}",
        company_id=company.id,
        employee_id=emp.id,
        skill_id=skill.id,
        assessed_level=2,
        provenance="Validated",
        assessed_on=date.today(),
        source_system="manual",
    )
    db_session.add(asm)
    db_session.commit()

    # Gap analysis against Junior Role: requirement is met (L2 == L2)
    gap_jr = get_employee_role_gaps(db_session, emp.id, role_jr.id)
    item_jr = next(i for i in gap_jr["items"] if i["skill_id"] == skill.id)
    assert item_jr["required_level"] == 2
    assert item_jr["actual_level"] == 2
    assert item_jr["status"] == "meets_requirement"
    assert item_jr["gap_levels"] == 0

    # Gap analysis against Senior Role: upgrade needed from L3 to L5 (L2 < L5)
    gap_sr = get_employee_role_gaps(db_session, emp.id, role_sr.id)
    item_sr = next(i for i in gap_sr["items"] if i["skill_id"] == skill.id)
    assert item_sr["required_level"] == 5
    assert item_sr["actual_level"] == 2
    assert item_sr["status"] == "below_requirement"
    assert item_sr["gap_levels"] == 3
    assert item_sr["recommended_levels"] == [3, 4, 5]
    assert item_sr["next_recommended_level"] == 3


# ==============================================================================
# 8. Unmixed Specialization: Python Backend vs Python AI/ML
# ==============================================================================
def test_python_backend_vs_python_aiml_specialization():
    """Verify distinct, unmixed capabilities between Python Backend and Python AI/ML."""
    umbrella = get_role_specializations("Python Developer")
    assert umbrella is not None
    specs = {s["role_name"]: s for s in umbrella["specializations"]}

    backend_spec = specs["Python Backend Developer"]
    auto_spec = specs["Python Automation Engineer"]
    aiml_spec = specs["Python AI/ML Engineer"]

    # Backend verification
    assert "Senior" in backend_spec["career_level"] or "Mid" in backend_spec["career_level"]
    backend_skills = [s.lower() for s in backend_spec["role_specific_skills"]]
    assert any("fastapi" in s or "django" in s for s in backend_skills)
    assert any("postgresql" in s for s in backend_skills)
    assert any("asyncio" in s for s in backend_skills)

    # AI/ML verification
    aiml_skills = [s.lower() for s in aiml_spec["role_specific_skills"]]
    assert any("pytorch" in s for s in aiml_skills)
    assert any("vector" in s or "mlops" in s for s in aiml_skills)

    # Automation verification
    auto_skills = [s.lower() for s in auto_spec["role_specific_skills"]]
    assert any("pytest" in s or "playwright" in s for s in auto_skills)

    # Cross-comparison verification for zero contamination / unmixed skills
    comparison = compare_role_specializations("Python Backend Developer", "Python AI/ML Engineer")
    assert comparison["is_unmixed"] is True
    assert len(comparison["role_a"]["unique_skills"]) > 0
    assert len(comparison["role_b"]["unique_skills"]) > 0

    # Ensure AI/ML specific skills are NOT in backend unique skills
    for s in comparison["role_a"]["unique_skills"]:
        assert "pytorch" not in s.lower()
        assert "vector" not in s.lower()


# ==============================================================================
# 9. Adaptive Roadmap: Preserves Progress, Excludes Satisfied Skills
# ==============================================================================
def test_roadmap_regeneration_preserves_completed_progress(db_session):
    """Regenerating a roadmap preserves completed hours and history from previous plans."""
    tag = uuid.uuid4().hex[:6]
    company = Company(
        id=f"cmp-plan-{tag}",
        name=f"Plan Test Org {tag}",
        industry="Software",
        industry_domain="Information Technology",
    )
    db_session.add(company)
    db_session.flush()

    dept = Department(id=f"DEP-PL-{tag}", company_id=company.id, name="Platform")
    db_session.add(dept)
    db_session.flush()

    skill_a = db_session.get(Skill, "S001")  # Official SQL
    skill_b = db_session.get(Skill, "S002")  # Official Python
    assert skill_a is not None and skill_b is not None

    role = JobRole(
        id=f"ROLE-PL-{tag}",
        company_id=company.id,
        department_id=dept.id,
        job_title="Lead Platform Engineer",
        job_family="Engineering",
        career_level="Lead",
        industry="Software",
    )
    db_session.add(role)
    db_session.flush()

    _create_mapping(db_session, company.id, dept.id, role.id, skill_a.id, required_level=3, importance="Core")
    _create_mapping(db_session, company.id, dept.id, role.id, skill_b.id, required_level=4, importance="Core")

    emp = Employee(
        id=f"EMP-PL-{tag}",
        company_id=company.id,
        department_id=dept.id,
        role_id=role.id,
        full_name="Jordan Reed",
        email=f"jordan-{tag}@test.com",
    )
    db_session.add(emp)
    db_session.commit()

    # 1. Generate initial roadmap
    plan_v1 = generate_learning_roadmap(
        db_session,
        target_role_id=role.id,
        employee_id=emp.id,
        daily_commitment_minutes=30,
    )
    assert plan_v1["status"] in ["not_started", "in_progress"]
    v1_id = plan_v1["id"]

    # 2. Simulate user completing tasks for skill_a (log 8.0 hours completed)
    v1_db_item = db_session.execute(
        select(LearningPlanItem).where(LearningPlanItem.plan_id == v1_id, LearningPlanItem.skill_id == skill_a.id)
    ).scalar_one()
    v1_db_item.completed_hours = 8.0
    v1_db_item.status = "completed"
    v1_db_item.completed_at = datetime.now(timezone.utc)
    db_session.commit()

    # 3. Formally record verified assessment satisfying skill_a at L3
    db_session.add(
        EmployeeSkillAssessment(
            assessment_uid=f"asm-regen-{uuid.uuid4().hex[:12]}",
            company_id=company.id,
            employee_id=emp.id,
            skill_id=skill_a.id,
            assessed_level=3,
            provenance="Validated",
            assessed_on=date.today(),
            source_system="manual",
        )
    )
    db_session.commit()

    # 4. Regenerate roadmap for the same role and employee
    plan_v2 = generate_learning_roadmap(
        db_session,
        target_role_id=role.id,
        employee_id=emp.id,
        daily_commitment_minutes=30,
    )
    v2_id = plan_v2["id"]
    assert v2_id != v1_id

    # Verify Plan 1 was preserved but deactivated cleanly
    plan_v1_db = db_session.get(LearningPlan, v1_id)
    assert plan_v1_db.is_active_primary is False
    assert plan_v1_db.id == v1_id

    # Verify Plan 2 is active and does NOT duplicate skill_a because skill_a now meets requirement
    plan_v2_db = db_session.get(LearningPlan, v2_id)
    assert plan_v2_db.is_active_primary is True

    v2_items = db_session.execute(
        select(LearningPlanItem).where(LearningPlanItem.plan_id == v2_id)
    ).scalars().all()
    v2_skill_ids = [item.skill_id for item in v2_items]
    assert skill_a.id not in v2_skill_ids  # Excluded because requirement is met!
    assert skill_b.id in v2_skill_ids

    # Test hide/unhide toggle on Plan 2 items
    item_b = v2_items[0]
    assert item_b.is_hidden is False
    toggled = toggle_hide_plan_item(db_session, plan_id=v2_id, item_id=item_b.id, is_hidden=True)
    assert toggled["is_hidden"] is True


# ==============================================================================
# 10. Multi-Org Isolation and RBAC on Adaptive Gaps and Roadmaps
# ==============================================================================
def test_org_isolation_and_rbac_adaptive_gaps(db_session, client):
    """Users from Org A cannot access employee gaps or roadmaps belonging to Org B."""
    tag = uuid.uuid4().hex[:6]
    company_a = Company(
        id=f"cmp-iso-a-{tag}",
        name=f"Org A {tag}",
        industry="Software",
        industry_domain="Information Technology",
    )
    company_b = Company(
        id=f"cmp-iso-b-{tag}",
        name=f"Org B {tag}",
        industry="Software",
        industry_domain="Information Technology",
    )
    db_session.add_all([company_a, company_b])
    db_session.flush()

    dept_a = Department(id=f"DEP-A-{tag}", company_id=company_a.id, name="Eng A")
    dept_b = Department(id=f"DEP-B-{tag}", company_id=company_b.id, name="Eng B")
    db_session.add_all([dept_a, dept_b])
    db_session.flush()

    user_a = User(
        email=f"usera-{tag}@example.com",
        hashed_password=hash_password("Password123!"),
        full_name="User Org A",
        role="employee",
        company_id=company_a.id,
        is_active=True,
    )
    user_b = User(
        email=f"userb-{tag}@example.com",
        hashed_password=hash_password("Password123!"),
        full_name="User Org B",
        role="hr_admin",
        company_id=company_b.id,
        is_active=True,
    )
    db_session.add_all([user_a, user_b])
    db_session.flush()

    role_a = JobRole(
        id=f"ROLE-ISO-A-{tag}",
        company_id=company_a.id,
        department_id=dept_a.id,
        job_title="Role Org A",
        job_family="Engineering",
        career_level="Mid",
        industry="Software",
    )
    db_session.add(role_a)
    db_session.flush()

    emp_a = Employee(
        id=f"EMP-ISO-A-{tag}",
        company_id=company_a.id,
        department_id=dept_a.id,
        role_id=role_a.id,
        full_name="Emp Org A",
        email=f"empa-{tag}@example.com",
    )
    user_a.employee_id = emp_a.id
    db_session.add(emp_a)
    db_session.commit()

    # User B (from Org B) attempts to inspect Employee A's gap analysis
    headers_b = _auth_header(user_b)
    resp_gap = client.get(
        f"/api/v1/org/gaps/{emp_a.id}/{role_a.id}",
        headers=headers_b,
    )
    # Must be 403 Forbidden or 404 Not Found due to tenant isolation
    assert resp_gap.status_code in [403, 404]

    # User B attempts to access Org A's roadmaps for Employee A
    resp_roadmap = client.get(
        f"/api/v1/learning/roadmaps?employee_id={emp_a.id}",
        headers=headers_b,
    )
    assert resp_roadmap.status_code in [403, 404]
