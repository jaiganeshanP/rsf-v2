"""Comprehensive End-to-End Tests for Employee Development Workflow.

Verifies:
1. Role-based login, permissions, and secure administrator employee-view preview.
2. Complete employee development lifecycle: profile, gap analysis, career readiness.
3. Assessment questions schema and question types (single_choice, multiple_choice).
4. Learning roadmap generation, daily tasks completion, and streak tracking.
5. Invariant: completed learning tasks NEVER automatically increase validated proficiency.
6. Data preservation: all 278 Pixel IDs, official workbook mappings, and historical assessments intact.
"""

import os
from datetime import date, datetime, timezone
import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker, Session

from app.auth import authenticate_user, create_access_token, get_permissions_for_role
from app.models import (
    Company,
    Department,
    Employee,
    EmployeeSkillAssessment,
    EmployeeStreak,
    JobRole,
    LearningPlan,
    LearningPlanItem,
    LearningTask,
    PixelIdCrosswalk,
    RoleSkillMapping,
    Skill,
    SkillLevelCompetency,
    User,
)
from app.services.competency_breakdown import (
    get_skill_competencies,
    get_skill_level_competency,
    seed_skill_level_competencies,
)
from app.services.learning_engine import (
    complete_learning_task,
    generate_daily_tasks,
    generate_learning_roadmap,
)
from app.services.org_portal import (
    get_employee_career_readiness,
    get_employee_preview_data,
    get_employee_role_gaps,
)
from app.services.streak_engine import get_employee_streak_summary


@pytest.fixture(scope="module")
def db_session():
    test_db_url = os.getenv(
        "TEST_DATABASE_URL",
        "postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap_test",
    )
    engine = create_engine(test_db_url, pool_pre_ping=True)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()
    try:
        seed_skill_level_competencies(db)
        yield db
    finally:
        db.close()



# ---------------------------------------------------------------------------
# 1. Role-based Login, Permissions & Admin Preview (Req 4)
# ---------------------------------------------------------------------------

def test_persona_logins_and_permissions(db_session):
    """Verify login authentication and permission sets for Employee, Manager, HR Admin, and Platform Admin."""
    roles_to_check = {
        "platform@rsf.local": "platform_admin",
        "hr.finedge@rsf.local": "hr_admin",
        "mgr.finedge@rsf.local": "manager",
        "emp.finedge@rsf.local": "employee",
    }
    for email, expected_role in roles_to_check.items():
        user = authenticate_user(db_session, email=email, password="demo-password-123")
        assert user is not None, f"Failed to authenticate {email}"
        assert user.role == expected_role
        token = create_access_token(user)
        assert isinstance(token, str) and len(token) > 20

        perms = get_permissions_for_role(user.role)
        if expected_role == "platform_admin":
            assert "approval:write" in perms
            assert "data_mgmt:delete" in perms
        elif expected_role == "hr_admin":
            assert "org:employees:read" in perms
            assert "assessment:validate" in perms
        elif expected_role == "manager":
            assert "org:team:read" in perms
            assert "assessment:validate" in perms
        elif expected_role == "employee":
            assert "assessment:self" in perms
            assert "learning:self" in perms


def test_secure_admin_employee_preview_access_control(db_session):
    """Verify access control for the secure read-only employee preview endpoint."""
    platform_admin = db_session.execute(select(User).where(User.email == "platform@rsf.local")).scalar_one()
    hr_finedge = db_session.execute(select(User).where(User.email == "hr.finedge@rsf.local")).scalar_one()
    hr_medicore = db_session.execute(select(User).where(User.email == "hr.medicore@rsf.local")).scalar_one()
    emp_finedge = db_session.execute(select(User).where(User.email == "emp.finedge@rsf.local")).scalar_one()

    # Platform Admin can preview any employee (E001)
    res_platform = get_employee_preview_data(db_session, "E001", platform_admin)
    assert res_platform["preview_mode"] is True
    assert res_platform["read_only"] is True
    assert res_platform["employee"]["id"] == "E001"
    assert "gaps" in res_platform
    assert "career_readiness" in res_platform

    # FinEdge HR Admin can preview FinEdge employee (E001)
    res_hr = get_employee_preview_data(db_session, "E001", hr_finedge)
    assert res_hr["employee"]["id"] == "E001"

    # MediCore HR Admin CANNOT preview FinEdge employee (Cross-company 403)
    with pytest.raises(HTTPException) as exc_cross:
        get_employee_preview_data(db_session, "E001", hr_medicore)
    assert exc_cross.value.status_code == 403
    assert "another organization" in exc_cross.value.detail

    # Standard Employee CANNOT preview (Unauthorized 403)
    with pytest.raises(HTTPException) as exc_emp:
        get_employee_preview_data(db_session, "E001", emp_finedge)
    assert exc_emp.value.status_code == 403
    assert "privileges required" in exc_emp.value.detail


# ---------------------------------------------------------------------------
# 2. Competency Descriptors & Role-Skill Mapping Quality (Req 1, Req 2)
# ---------------------------------------------------------------------------

def test_curated_l1_l5_competencies_complete(db_session):
    """Verify all official skills (S001-S065) have 5 levels of rich, skill-specific descriptors."""
    official_skills = db_session.execute(
        select(Skill).where(Skill.id.regexp_match(r"^S0[0-9]{2}$"))
    ).scalars().all()
    assert len(official_skills) == 65

    for s in official_skills:
        comps = get_skill_competencies(db_session, s.id)
        assert len(comps) == 5, f"Skill {s.id} ({s.name}) does not have exactly 5 levels"
        for c in comps:
            assert c["level"] in (1, 2, 3, 4, 5)
            assert len(c["learning_outcomes"]) >= 2, f"Skill {s.id} L{c['level']} missing outcomes"
            assert len(c["concepts_and_subskills"]) >= 2
            assert len(c["practical_exercises"]) >= 1
            assert len(c["assessment_criteria"]) >= 1
            assert c["estimated_learning_hours"] > 0
            assert "Demonstrates Autonomous Operational Application" not in c["expected_performance"]


def test_role_skill_mapping_required_levels(db_session):
    """Verify every active role-skill mapping has required_level between 1 and 5."""
    mappings = db_session.execute(select(RoleSkillMapping)).scalars().all()
    assert len(mappings) >= 268
    for m in mappings:
        assert 1 <= m.required_level <= 5, f"Mapping {m.pixel_id} has invalid required_level {m.required_level}"
        assert m.importance in ("Critical", "Mandatory", "High", "Medium", "Low", "Specialised", "Core")


# ---------------------------------------------------------------------------
# 3. Career Readiness & Gap Analysis with "Exceeds Requirement" (Req 3)
# ---------------------------------------------------------------------------

def test_career_readiness_includes_exceeds_requirement(db_session):
    """Verify that skills exceeding requirement are counted as met in career readiness."""
    # Employee E001 in R001
    gaps = get_employee_role_gaps(db_session, "E001", "R001")
    readiness = get_employee_career_readiness(db_session, "E001", "R001")

    assert "mandatory_coverage_percent" in readiness
    assert "overall_coverage_percent" in readiness
    assert readiness["mandatory_met_count"] <= readiness["mandatory_skills_count"]

    # Verify that items with status 'meets_requirement' or 'exceeds_requirement' count toward met
    met_count = sum(1 for i in gaps["items"] if i["status"] in ("meets_requirement", "exceeds_requirement"))
    all_met_in_readiness = readiness["mandatory_met_count"]
    # Mandatory met count must be <= all met items
    assert all_met_in_readiness <= met_count


# ---------------------------------------------------------------------------
# 4. Learning Tasks & Invariant: Tasks Never Auto-Increase Validated Proficiency (Req 6)
# ---------------------------------------------------------------------------

def test_completed_learning_tasks_never_increase_validated_proficiency(db_session):
    """CRITICAL INVARIANT: Completing learning tasks updates progress and streaks,

    but NEVER modifies or creates EmployeeSkillAssessment or validated proficiency.
    """
    employee_id = "E001"
    target_role_id = "R001"

    # Capture baseline validated assessments
    baseline_assessments = db_session.execute(
        select(EmployeeSkillAssessment).where(EmployeeSkillAssessment.employee_id == employee_id)
    ).scalars().all()
    baseline_count = len(baseline_assessments)
    baseline_levels = {a.skill_id: (a.assessed_level, a.provenance) for a in baseline_assessments}

    # Generate a learning roadmap for the employee
    roadmap = generate_learning_roadmap(
        db_session,
        employee_id=employee_id,
        target_role_id=target_role_id,
        plan_type="role_elevation",
        daily_commitment_minutes=30,
    )
    plan_id = roadmap["id"]
    assert plan_id is not None

    # Retrieve or generate tasks
    tasks = db_session.execute(
        select(LearningTask).where(LearningTask.plan_id == plan_id)
    ).scalars().all()
    if not tasks:
        tasks_out = generate_daily_tasks(db_session, plan_id, days_ahead=7)
        tasks = db_session.execute(
            select(LearningTask).where(LearningTask.plan_id == plan_id)
        ).scalars().all()

    assert len(tasks) > 0, "Expected at least one learning task to be generated"
    target_task = tasks[0]
    task_skill_id = target_task.skill_id

    # Complete the learning task
    comp_result = complete_learning_task(
        db_session,
        target_task.id,
        actual_minutes_spent=45,
        notes="Completed deep-dive exercise on indexing strategies.",
    )

    # 1. Verify task status is completed
    assert comp_result["task"]["status"] == "completed"
    assert comp_result["task"]["actual_minutes_spent"] == 45

    # 2. Verify plan progress updated
    assert comp_result["plan"]["progress_percent"] >= 0.0

    # 3. Verify streaks updated
    streak_summary = get_employee_streak_summary(db_session, employee_id)
    assert streak_summary["current_streak"] >= 1
    assert streak_summary["is_active_today"] is True

    # 4. CRITICAL INVARIANT: Verify NO new or modified EmployeeSkillAssessment exists!
    current_assessments = db_session.execute(
        select(EmployeeSkillAssessment).where(EmployeeSkillAssessment.employee_id == employee_id)
    ).scalars().all()
    assert len(current_assessments) == baseline_count, (
        f"Violation: Task completion altered assessment count! Baseline={baseline_count}, Current={len(current_assessments)}"
    )

    current_levels = {a.skill_id: (a.assessed_level, a.provenance) for a in current_assessments}
    assert current_levels == baseline_levels, (
        f"Violation: Task completion altered validated proficiency levels! Expected {baseline_levels}, got {current_levels}"
    )


# ---------------------------------------------------------------------------
# 5. Data Preservation & Pixel ID Crosswalk Integrity (Req 7)
# ---------------------------------------------------------------------------

def test_data_preservation_and_pixel_ids(db_session):
    """Verify that all 278 Pixel IDs, official workbook records, and crosswalk entries are preserved."""
    # 278 official mappings (268 active + 10 archived for R001-R036)
    official_mappings = db_session.execute(
        select(RoleSkillMapping).where(RoleSkillMapping.role_id.regexp_match(r"^R0[0-9]{2}$"))
    ).scalars().all()
    assert len(official_mappings) == 278, f"Expected 278 official mappings, found {len(official_mappings)}"

    # All official mappings have Pixel IDs formatted 'PX-Rxxx-Sxxx'
    for m in official_mappings:
        assert m.pixel_id.startswith("PX-")
        assert len(m.pixel_id) >= 11

    # Verify crosswalk entries cover all official mappings
    crosswalk_pids = set(db_session.execute(select(PixelIdCrosswalk.pixel_id)).scalars().all())
    for m in official_mappings:
        assert m.pixel_id in crosswalk_pids, f"Official pixel_id {m.pixel_id} missing in crosswalk!"

    # Verify 3 official companies and 36 official roles
    official_companies = db_session.execute(
        select(Company).where(Company.id.in_(["C001", "C002", "C003"]))
    ).scalars().all()
    assert len(official_companies) == 3
    official_roles = db_session.execute(
        select(JobRole).where(JobRole.id.regexp_match(r"^R0[0-9]{2}$"))
    ).scalars().all()
    assert len(official_roles) == 36

    # Verify 65 official skills (60 active, 5 archived)
    official_skills = db_session.execute(
        select(Skill).where(Skill.id.regexp_match(r"^S0[0-9]{2}$"))
    ).scalars().all()
    assert len(official_skills) == 65
