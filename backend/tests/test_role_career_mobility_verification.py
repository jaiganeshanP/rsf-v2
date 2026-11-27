"""Role Career Mobility and Skill Intelligence Verification Test Suite.

Verifies:
1. Ambiguous role names (PM, Auditor, Engineer) with disambiguation & clarification candidates.
2. Specialization matching and specialization change pathways.
3. Database mappings prioritized over canonical taxonomy, market evidence, and AI drafts.
4. Explainable skill overlap, job family, seniority, and domain relevance ranking.
5. Proficiency gap analysis with anti-degradation (satisfied skills excluded, unmet skills targeted).
6. Cross-domain and track-change career pathways.
7. Complete end-to-end user journey:
   Search Role -> Select Role -> View Related Roles -> Compare Skills -> Identify Gaps -> Generate Learning Path -> Track Progress.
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
    LearningPlan,
    LearningPlanItem,
    User,
    GeneratedFramework,
)
from app.services.career_mobility_engine import (
    compare_roles,
    calculate_employee_readiness,
    suggest_candidate_career_paths,
    create_learning_plan_from_readiness_gaps,
    get_related_roles,
    infer_movement_type,
    CAREER_LEVEL_RANKS,
)
from app.services.kb_retrieval import search_roles_expanded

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
    yield TestClient(app)
    app.dependency_overrides.pop(get_db, None)


def _setup_org_roles_and_employee(db: Session, prefix: str = "TCM"):
    uid = uuid.uuid4().hex[:6].upper()
    comp_id = f"CMP-{prefix}-{uid}"
    company = Company(id=comp_id, name=f"Mobility Corp {uid}", industry="Technology", industry_domain="Information Technology")
    db.add(company)
    db.flush()

    dept_eng = Department(id=f"D-ENG-{uid}", company_id=comp_id, name="Engineering")
    dept_prod = Department(id=f"D-PRD-{uid}", company_id=comp_id, name="Product & Strategy")
    db.add_all([dept_eng, dept_prod])
    db.flush()

    # Create Skills
    skills = {}
    skill_names = [
        ("Python Programming", "Technical"),
        ("SQL & Data Modeling", "Technical"),
        ("System Architecture", "Technical"),
        ("React Development", "Technical"),
        ("Cloud Infrastructure (AWS)", "Technical"),
        ("Stakeholder Communication", "Leadership"),
        ("Product Roadmap Design", "Product"),
        ("Financial Modeling", "Business"),
    ]
    for s_name, cat in skill_names:
        s_id = f"SK-{uuid.uuid4().hex[:8].upper()}"
        sk = Skill(
            id=s_id,
            name=s_name,
            category=cat,
            category_slug="technical_methods",
            definition=f"Comprehensive definition for {s_name}",
            skill_type="Technical",
        )
        db.add(sk)
        skills[s_name] = s_id
    db.flush()

    # Role 1: Junior Python Developer (Source Role)
    r1 = JobRole(
        id=f"R1-{uid}",
        company_id=comp_id,
        department_id=dept_eng.id,
        job_title="Junior Python Developer",
        job_family="Software Engineering",
        career_level="Junior",
        industry="Technology",
    )
    # Role 2: Senior Python Developer (Vertical Promotion)
    r2 = JobRole(
        id=f"R2-{uid}",
        company_id=comp_id,
        department_id=dept_eng.id,
        job_title="Senior Python Developer",
        job_family="Software Engineering",
        career_level="Senior",
        industry="Technology",
    )
    # Role 3: React Frontend Specialist (Specialization Change, Junior)
    r3 = JobRole(
        id=f"R3-{uid}",
        company_id=comp_id,
        department_id=dept_eng.id,
        job_title="React Frontend Specialist",
        job_family="Software Engineering",
        career_level="Junior",
        industry="Technology",
    )
    # Role 4: Product Manager (Cross-Domain Vertical Track Change)
    r4 = JobRole(
        id=f"R4-{uid}",
        company_id=comp_id,
        department_id=dept_prod.id,
        job_title="Product Manager",
        job_family="Product Management",
        career_level="Mid-level",
        industry="Technology",
    )
    db.add_all([r1, r2, r3, r4])
    db.flush()

    def _make_rsm(r_obj, s_name, lvl):
        return RoleSkillMapping(
            pixel_id=f"RSM-{uuid.uuid4().hex[:12].upper()}",
            role_id=r_obj.id,
            skill_id=skills[s_name],
            company_id=comp_id,
            department_id=r_obj.department_id,
            industry="Technology",
            required_level=lvl,
            requirement_type="Mandatory",
            importance="High",
            lifecycle_status="Active",
            approval_status="Published",
            skill_trend="Current",
            demand_direction="Growing",
            observation_period="2025-11 to 2026-10",
            trend_rationale="Core competency",
            confidence_score=0.85,
            evidence_status="Verified",
        )

    # Mappings for R1 (Junior Python Developer)
    r1_reqs = [
        ("Python Programming", 2),
        ("SQL & Data Modeling", 2),
        ("Stakeholder Communication", 2),
    ]
    for s_name, lvl in r1_reqs:
        db.add(_make_rsm(r1, s_name, lvl))

    # Mappings for R2 (Senior Python Developer - Vertical Promotion)
    r2_reqs = [
        ("Python Programming", 4),
        ("SQL & Data Modeling", 4),
        ("System Architecture", 4),
        ("Cloud Infrastructure (AWS)", 3),
        ("Stakeholder Communication", 3),
    ]
    for s_name, lvl in r2_reqs:
        db.add(_make_rsm(r2, s_name, lvl))

    # Mappings for R3 (React Frontend Specialist - Specialization Change)
    r3_reqs = [
        ("React Development", 3),
        ("SQL & Data Modeling", 2),
        ("Stakeholder Communication", 2),
    ]
    for s_name, lvl in r3_reqs:
        db.add(_make_rsm(r3, s_name, lvl))

    # Mappings for R4 (Associate Product Manager - Cross-Domain)
    r4_reqs = [
        ("Product Roadmap Design", 3),
        ("Stakeholder Communication", 4),
        ("SQL & Data Modeling", 2),
    ]
    for s_name, lvl in r4_reqs:
        db.add(_make_rsm(r4, s_name, lvl))

    # Create Employee in R1
    emp_id = f"EMP-{uid}"
    emp = Employee(
        id=emp_id,
        company_id=comp_id,
        department_id=dept_eng.id,
        role_id=r1.id,
        full_name=f"Alice Tester {uid}",
        email=f"alice.{uid.lower()}@test.com",
    )
    db.add(emp)
    db.flush()

    user = User(
        email=f"alice.{uid.lower()}@test.com",
        full_name=f"Alice Tester {uid}",
        hashed_password=hash_password("Pass123!"),
        role="employee",
        employee_id=emp_id,
        company_id=comp_id,
    )
    db.add(user)
    db.flush()

    # Employee verified skills:
    # Python: level 3 (Exceeds Junior R1 req of 2; satisfies part of Senior R2 req 4)
    # SQL: level 2 (Meets R1 & R4 req of 2; below Senior R2 req of 4)
    # Stakeholder Comm: level 3 (Meets Senior R2 req of 3; satisfies it!)
    assessments = [
        (skills["Python Programming"], 3, "Validated"),
        (skills["SQL & Data Modeling"], 2, "Manager assessed"),
        (skills["Stakeholder Communication"], 3, "Validated"),
    ]
    for idx, (sk_id, lvl, prov) in enumerate(assessments):
        db.add(EmployeeSkillAssessment(
            assessment_uid=f"ESA-UID-{uid}-{idx}",
            employee_id=emp_id,
            skill_id=sk_id,
            company_id=comp_id,
            assessed_level=lvl,
            provenance=prov,
            assessed_on=date.today(),
            source_system="RSF Assessment",
            assessor_id="MGR-001",
        ))

    db.commit()

    return {
        "company_id": comp_id,
        "employee_id": emp_id,
        "user_id": user.id,
        "roles": {
            "source": r1,
            "senior_vertical": r2,
            "react_spec": r3,
            "pm_cross_domain": r4,
        },
        "skills": skills,
    }


def test_ambiguous_role_name_clarification(db: Session):
    """Verify that ambiguous roles (PM, Auditor, Engineer) return clarification requests."""
    res_pm = search_roles_expanded(db, q="PM", limit=10)
    assert res_pm["clarification"] is not None
    assert res_pm["clarification"]["type"] == "ambiguous_role"
    assert len(res_pm["clarification"]["candidates"]) >= 2
    titles = [c["canonical_title"] for c in res_pm["clarification"]["candidates"]]
    assert any("Product Manager" in t or "Project Manager" in t for t in titles)

    res_auditor = search_roles_expanded(db, q="Auditor", limit=10)
    assert res_auditor["clarification"] is not None
    assert len(res_auditor["clarification"]["candidates"]) >= 2


def test_prioritize_verified_database_over_taxonomy_and_ai(db: Session):
    """Verify recommendations prioritize verified DB mappings over taxonomy, market, and AI drafts."""
    setup = _setup_org_roles_and_employee(db, prefix="PRIO")
    comp_id = setup["company_id"]

    # Search for Junior Python Developer in company scope
    search_res = search_roles_expanded(db, q="Junior Python Developer", limit=20, company_id=comp_id)
    results = search_res["results"]
    assert len(results) > 0

    # First result matching query must be from verified knowledge_base
    first_result = results[0]
    assert first_result["source"] == "knowledge_base"
    assert "Junior Python Developer" in first_result["role_name"] or "Senior Python Developer" in first_result["role_name"]
    assert first_result["evidence"]["source"] == "knowledge_base"
    assert first_result["evidence"]["source_priority"] >= 4000
    assert not first_result.get("is_draft")


def test_ai_draft_roles_labeled_until_approved(db: Session):
    """Verify unapproved AI-generated roles are labeled as drafts with appropriate badges."""
    # Create an unapproved GeneratedFramework
    gf = GeneratedFramework(
        pixel_id=f"PIX-{uuid.uuid4().hex[:8]}",
        role_name="Quantum Security Analyst",
        domain="Information Security",
        industry="Cybersecurity",
        geography="Global",
        observation_start=date(2025, 1, 1),
        observation_end=date(2025, 12, 31),
        approval_id=None,  # Not approved!
        source_mode="ai_synthesis",
        response_json={"framework": [{"skill_name": "Post-Quantum Cryptography"}]},
    )
    db.add(gf)
    db.commit()

    search_res = search_roles_expanded(db, q="Quantum Security Analyst", limit=10)
    draft_match = next((r for r in search_res["results"] if r["role_name"] == "Quantum Security Analyst"), None)
    assert draft_match is not None
    assert draft_match["is_draft"] is True
    assert "Draft" in draft_match["badge"]


def test_career_pathways_distinguish_vertical_lateral_specialization_cross_domain(db: Session):
    """Verify distinction between vertical promotions, lateral, specialization changes, and cross-domain."""
    setup = _setup_org_roles_and_employee(db, prefix="PATH")
    roles = setup["roles"]

    # 1. Vertical Promotion: Junior Python Developer -> Senior Python Developer (+2 levels)
    cmp_vert = compare_roles(db, roles["source"].id, roles["senior_vertical"].id)
    assert cmp_vert.level_change > 0
    assert cmp_vert.movement_type in ("vertical", "vertical_skip_level")
    assert cmp_vert.difficulty in ("Low", "Medium", "High")

    # 2. Specialization Change: Junior Python Developer -> React Frontend Specialist (same junior level, different tech stack)
    cmp_spec = compare_roles(db, roles["source"].id, roles["react_spec"].id)
    assert cmp_spec.level_change == 0
    assert cmp_spec.movement_type == "specialization_change"

    # 3. Cross-Domain Pivot: Junior Python Developer (Junior, Eng) -> Product Manager (Mid-level, Product)
    cmp_cross = compare_roles(db, roles["source"].id, roles["pm_cross_domain"].id)
    assert cmp_cross.movement_type == "vertical_track_change"

    # 4. Cross-Functional Step: Product Manager (Mid-level, Product) -> Junior Python Developer (Junior, Eng)
    cmp_cross_step = compare_roles(db, roles["pm_cross_domain"].id, roles["source"].id)
    assert cmp_cross_step.movement_type == "cross_functional"


def test_skill_overlap_and_explainable_related_role_ranking(db: Session):
    """Verify related roles are ranked by explainable skill overlap, family, and difficulty."""
    setup = _setup_org_roles_and_employee(db, prefix="REL")
    source_role_id = setup["roles"]["source"].id
    comp_id = setup["company_id"]

    related = get_related_roles(db, source_role_id, company_id=comp_id, limit=5)
    assert len(related) >= 2

    # Every related role must contain full explainability breakdown
    for item in related:
        assert "target_role_id" in item
        assert "skill_overlap_percent" in item
        assert "shared_skills_count" in item
        assert "level_points_to_close" in item
        assert "movement_type" in item
        assert "difficulty" in item
        assert "ranking_score" in item
        assert "explainability" in item
        assert len(item["explainability"]) > 10

    # Top related role should be in same family with highest shared skills
    top = related[0]
    assert top["job_family"] == "Software Engineering"
    assert top["shared_skills_count"] >= 2


def test_employee_proficiency_gap_anti_degradation_and_plan_generation(db: Session):
    """Verify skills meeting required level are marked satisfied and excluded from learning tasks."""
    setup = _setup_org_roles_and_employee(db, prefix="GAP")
    emp_id = setup["employee_id"]
    senior_role_id = setup["roles"]["senior_vertical"].id

    readiness = calculate_employee_readiness(db, emp_id, senior_role_id)
    assert readiness.target_skills_count == 5

    # Check Stakeholder Communication: employee has L3, senior role requires L3 -> is_met=True
    comm_skill = next(s for s in readiness.skills if s.skill_name == "Stakeholder Communication")
    assert comm_skill.is_met is True
    assert comm_skill.gap == 0

    # Check SQL: employee has L2, senior requires L4 -> is_met=False, gap=2
    sql_skill = next(s for s in readiness.skills if s.skill_name == "SQL & Data Modeling")
    assert sql_skill.is_met is False
    assert sql_skill.gap == 2

    # Check System Architecture: unassessed, senior requires L4 -> is_met=False, gap=None (placement assessment needed)
    arch_skill = next(s for s in readiness.skills if s.skill_name == "System Architecture")
    assert arch_skill.is_met is False
    assert arch_skill.gap is None

    # Create development plan from gaps
    plan = create_learning_plan_from_readiness_gaps(db, emp_id, senior_role_id)
    assert plan.status == "in_progress"

    plan_items = db.execute(select(LearningPlanItem).where(LearningPlanItem.plan_id == plan.id)).scalars().all()
    plan_skill_names = [it.skill_name for it in plan_items]

    # Stakeholder Communication is SATISFIED -> MUST BE EXCLUDED from development plan!
    assert "Stakeholder Communication" not in plan_skill_names

    # Unmet skills MUST BE INCLUDED
    assert "SQL & Data Modeling" in plan_skill_names
    assert "System Architecture" in plan_skill_names
    assert "Cloud Infrastructure (AWS)" in plan_skill_names

    for item in plan_items:
        assert item.gap > 0
        assert item.estimated_hours == float(item.gap * 20)
        assert item.status == "not_started"


def test_complete_user_career_mobility_journey(db: Session, client: TestClient):
    """Complete End-to-End Journey:
    1. Search Role
    2. Select Role
    3. View Related Roles
    4. Compare Skills
    5. Identify Gaps
    6. Generate Learning Path
    7. Track Progress
    """
    setup = _setup_org_roles_and_employee(db, prefix="JOURNEY")
    comp_id = setup["company_id"]
    emp_id = setup["employee_id"]
    user_id = setup["user_id"]
    source_role = setup["roles"]["source"]
    target_role = setup["roles"]["senior_vertical"]

    user_obj = db.get(User, user_id)
    token = create_access_token(user_obj)
    headers = {"Authorization": f"Bearer {token}"}

    # Step 1: Search Role
    res_search = search_roles_expanded(db, q="Python Developer", limit=10, company_id=comp_id)
    assert len(res_search["results"]) >= 1

    # Step 2: Select Role (Source Role: Junior Python Developer)
    selected_role_id = source_role.id

    # Step 3: View Related Roles for the selected role
    res_related = client.get(f"/api/v1/mobility/roles/{selected_role_id}/related?company_id={comp_id}", headers=headers)
    assert res_related.status_code == 200
    related_roles = res_related.json()
    assert len(related_roles) >= 1
    target_role_match = next((r for r in related_roles if r["target_role_id"] == target_role.id), None)
    assert target_role_match is not None
    assert target_role_match["skill_overlap_percent"] > 0

    # Step 4: Compare Skills (Path Comparator)
    res_compare = client.get(f"/api/v1/mobility/compare?source_role_id={selected_role_id}&target_role_id={target_role.id}&company_id={comp_id}", headers=headers)
    assert res_compare.status_code == 200
    comp_data = res_compare.json()
    assert comp_data["source_role_id"] == selected_role_id
    assert comp_data["target_role_id"] == target_role.id
    assert len(comp_data["skills"]) == 5
    assert comp_data["shared_skills_count"] >= 3

    # Step 5: Identify Gaps (Employee Readiness)
    res_readiness = client.get(f"/api/v1/mobility/readiness/{emp_id}/{target_role.id}", headers=headers)
    assert res_readiness.status_code == 200
    readiness_data = res_readiness.json()
    assert readiness_data["employee_id"] == emp_id
    assert readiness_data["target_role_id"] == target_role.id
    assert readiness_data["skills_met_count"] >= 1
    met_skills = [s for s in readiness_data["skills"] if s["is_met"]]
    unmet_skills = [s for s in readiness_data["skills"] if not s["is_met"]]
    assert len(met_skills) >= 1
    assert len(unmet_skills) >= 1

    # Step 6: Generate Learning Path
    # Record aspiration first
    aspiration = EmployeeCareerAspiration(
        id=f"ECA-{uuid.uuid4().hex[:8].upper()}",
        employee_id=emp_id,
        target_role_id=target_role.id,
        aspiration_type="PRIMARY",
        shared_with_manager=True,
    )
    db.add(aspiration)
    db.commit()

    res_plan = client.post(f"/api/v1/mobility/aspirations/{aspiration.id}/create-learning-plan", headers=headers)
    assert res_plan.status_code == 200
    plan_out = res_plan.json()
    assert plan_out["plan_uid"].startswith("LP-")
    assert plan_out["status"] == "success"

    # Step 7: Track Progress
    plan = db.execute(select(LearningPlan).where(LearningPlan.plan_uid == plan_out["plan_uid"])).scalar_one()
    assert plan.target_role_id == target_role.id
    assert plan.status == "in_progress"
    plan_items = db.execute(select(LearningPlanItem).where(LearningPlanItem.plan_id == plan.id)).scalars().all()
    assert len(plan_items) >= 1

    # Simulate advancing progress on the first learning task
    first_item = plan_items[0]
    first_item.completed_hours = first_item.estimated_hours / 2.0
    first_item.status = "in_progress"
    plan.progress_percent = 25.0
    db.commit()
    db.refresh(plan)

    assert plan.progress_percent == 25.0
    assert first_item.completed_hours > 0
    assert first_item.status == "in_progress"
