"""
Role Skill Framework - Workforce Intelligence Tests (Module 13)
PRD v3.0 Sections 17.1-17.6, Section 21.8, Section 27 (Privacy Suppression)
"""

import os
import pytest
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import (
    Base,
    Company,
    Department,
    JobRole,
    Skill,
    RoleSkillMapping,
    Employee,
    EmployeeSkillAssessment,
    EmployeeCareerAspiration,
    CareerPath,
    User,
)
from app.services.workforce_intelligence import (
    get_company_intelligence_summary,
    get_skill_coverage_heatmap,
    get_mobility_pipeline_overview,
)

TEST_DB_URL = os.getenv("TEST_DATABASE_URL", "postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap")


@pytest.fixture(scope="module")
def db_session():
    engine = create_engine(TEST_DB_URL)
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()

    # Setup clean tenant test data
    c_id = "C_INTEL_TEST"
    emp_ids = [f"E_INTEL_{i}" for i in range(1, 7)] + [f"E_INTEL_SP_{i}" for i in range(1, 3)]
    session.query(EmployeeCareerAspiration).filter(EmployeeCareerAspiration.employee_id.in_(emp_ids)).delete(synchronize_session=False)
    session.query(CareerPath).filter(CareerPath.company_id == c_id).delete(synchronize_session=False)
    session.query(EmployeeSkillAssessment).filter(EmployeeSkillAssessment.company_id == c_id).delete(synchronize_session=False)
    session.query(Employee).filter(Employee.company_id == c_id).delete(synchronize_session=False)
    session.query(RoleSkillMapping).filter(RoleSkillMapping.company_id == c_id).delete(synchronize_session=False)
    session.query(JobRole).filter(JobRole.company_id == c_id).delete(synchronize_session=False)
    session.query(Department).filter(Department.company_id == c_id).delete(synchronize_session=False)
    session.query(Company).filter(Company.id == c_id).delete(synchronize_session=False)
    # Synthetic catalog IDs may be referenced by other tenant-isolation fixtures.
    # Reuse those rows rather than deleting shared catalog history.
    session.commit()

    company = Company(id=c_id, name="Intelligence Test Corp", industry="Technology", industry_domain="Technology & Engineering")
    session.add(company)
    session.flush()

    # Departments: D1 (large, >= 5 emps) and D2 (small, < 5 emps for privacy test)
    d1 = Department(id="D_INTEL_LARGE", company_id=c_id, name="Engineering")
    d2 = Department(id="D_INTEL_SMALL", company_id=c_id, name="Special Projects")
    session.add_all([d1, d2])
    session.flush()

    # Roles
    r1 = JobRole(id="R_INTEL_1", company_id=c_id, department_id="D_INTEL_LARGE", job_title="Backend Engineer", job_family="Engineering", career_level="Senior", industry="Technology")
    r2 = JobRole(id="R_INTEL_2", company_id=c_id, department_id="D_INTEL_LARGE", job_title="Lead Architect", job_family="Engineering", career_level="Lead", industry="Technology")
    r3 = JobRole(id="R_INTEL_3", company_id=c_id, department_id="D_INTEL_SMALL", job_title="Research Specialist", job_family="Engineering", career_level="Senior", industry="Technology")
    session.add_all([r1, r2, r3])
    session.flush()

    # Skills
    s_python = Skill(id="S_INTEL_PY", name="Python", category="Technical", definition="Python programming", skill_type="Technical", category_slug="programming_query_languages")
    s_docker = Skill(id="S_INTEL_DOC", name="Docker", category="Technical", definition="Docker containerization", skill_type="Technical", category_slug="tools_applications")
    s_ai = Skill(id="S_INTEL_AI", name="GenAI Engineering", category="Technical", definition="Generative AI LLM", skill_type="Technical", category_slug="technical_methods")
    s_arch = Skill(id="S_INTEL_ARCH", name="Obsolete Tool", category="Technical", definition="Deprecated tech", skill_type="Technical", category_slug="tools_applications")
    for skill in [s_python, s_docker, s_ai, s_arch]:
        if session.get(Skill, skill.id) is None:
            session.add(skill)
    session.flush()

    # Role Skill Mappings (Active + 1 Archived)
    def _mk_map(px_id, r_id, s_id, req_lvl, status, trend):
        return RoleSkillMapping(
            pixel_id=px_id,
            company_id=c_id,
            department_id="D_INTEL_LARGE" if r_id != "R_INTEL_3" else "D_INTEL_SMALL",
            role_id=r_id,
            skill_id=s_id,
            industry="Technology",
            required_level=req_lvl,
            requirement_type="Core",
            importance="High",
            lifecycle_status=status,
            skill_trend=trend,
            demand_direction="Growing" if trend != "Archived" else "Declining",
            observation_period="2026-H1",
            trend_rationale="Market intelligence and enterprise framework requirement",
            confidence_score=0.92,
        )

    m1 = _mk_map("PX_INTEL_1", "R_INTEL_1", "S_INTEL_PY", 4, "Active", "Current")
    m2 = _mk_map("PX_INTEL_2", "R_INTEL_1", "S_INTEL_DOC", 3, "Active", "Current")
    m3 = _mk_map("PX_INTEL_3", "R_INTEL_2", "S_INTEL_PY", 5, "Active", "Current")
    m4 = _mk_map("PX_INTEL_4", "R_INTEL_2", "S_INTEL_AI", 4, "Active", "Emerging")
    m5 = _mk_map("PX_INTEL_5", "R_INTEL_3", "S_INTEL_AI", 3, "Active", "Emerging")
    m_archived = _mk_map("PX_INTEL_6", "R_INTEL_1", "S_INTEL_ARCH", 2, "Archived", "Archived")
    session.add_all([m1, m2, m3, m4, m5, m_archived])
    session.flush()

    # Employees: 6 in Engineering (D1 >= 5), 2 in Special Projects (D2 < 5)
    emps_d1 = [
        Employee(id=f"E_INTEL_{i}", company_id=c_id, department_id="D_INTEL_LARGE", role_id="R_INTEL_1", full_name=f"Engineer {i}", email=f"eng{i}@test.com")
        for i in range(1, 7)
    ]
    emps_d2 = [
        Employee(id=f"E_INTEL_SP_{i}", company_id=c_id, department_id="D_INTEL_SMALL", role_id="R_INTEL_3", full_name=f"Specialist {i}", email=f"spec{i}@test.com")
        for i in range(1, 3)
    ]
    session.add_all(emps_d1 + emps_d2)
    session.flush()

    # Assessments:
    # E_INTEL_1 has Python L4 (meets R1), Docker L3 (meets R1) -> No Gap
    # E_INTEL_2 has Python L3 (gap 1), Docker L2 (gap 1) -> Low Gap (2 pts)
    # E_INTEL_3 has Python L1 (gap 3), Docker L0 (gap 3) -> Low/Mod Gap
    from datetime import date
    a1 = EmployeeSkillAssessment(assessment_uid="UID_INTEL_1", company_id=c_id, employee_id="E_INTEL_1", skill_id="S_INTEL_PY", assessed_level=4, provenance="Validated", assessed_on=date.today(), source_system="manual")
    a2 = EmployeeSkillAssessment(assessment_uid="UID_INTEL_2", company_id=c_id, employee_id="E_INTEL_1", skill_id="S_INTEL_DOC", assessed_level=3, provenance="Validated", assessed_on=date.today(), source_system="manual")
    a3 = EmployeeSkillAssessment(assessment_uid="UID_INTEL_3", company_id=c_id, employee_id="E_INTEL_2", skill_id="S_INTEL_PY", assessed_level=3, provenance="Validated", assessed_on=date.today(), source_system="manual")
    a4 = EmployeeSkillAssessment(assessment_uid="UID_INTEL_4", company_id=c_id, employee_id="E_INTEL_2", skill_id="S_INTEL_DOC", assessed_level=2, provenance="Validated", assessed_on=date.today(), source_system="manual")
    a5 = EmployeeSkillAssessment(assessment_uid="UID_INTEL_5", company_id=c_id, employee_id="E_INTEL_3", skill_id="S_INTEL_PY", assessed_level=1, provenance="Validated", assessed_on=date.today(), source_system="manual")
    session.add_all([a1, a2, a3, a4, a5])
    session.flush()

    # Career Path: R1 -> R2
    p1 = CareerPath(
        id="PATH_INTEL_1",
        company_id=c_id,
        from_role_id="R_INTEL_1",
        to_role_id="R_INTEL_2",
        movement_type="VERTICAL",
        status="Published",
    )
    session.add(p1)

    # Aspiration: E_INTEL_1 aspires to R2
    asp1 = EmployeeCareerAspiration(
        id="ASP_INTEL_1",
        employee_id="E_INTEL_1",
        target_role_id="R_INTEL_2",
        aspiration_type="PRIMARY",
        shared_with_manager=True,
    )
    session.add(asp1)

    session.commit()
    yield session
    session.close()


def test_workforce_intelligence_summary_active_only(db_session):
    """
    Verifies Section 17.2, 17.6:
    - Active mappings only (archived mappings excluded)
    - Active job roles only (archived roles excluded)
    - Total employees, mapped skills, assessment coverage %
    """
    summary = get_company_intelligence_summary(
        db=db_session,
        company_id="C_INTEL_TEST",
        user_role="org_admin",
    )

    assert summary.company_name == "Intelligence Test Corp"
    assert summary.total_employees == 8  # 6 in D1 + 2 in D2
    assert summary.total_roles == 3  # R1, R2, R3 (R_INTEL_ARCH is excluded)
    assert summary.total_mapped_skills == 3  # Python, Docker, GenAI (S_INTEL_ARCH is excluded)
    assert summary.emerging_skills_count == 1  # GenAI Engineering
    assert summary.employees_assessed == 3  # E1, E2, E3
    assert summary.assessment_coverage_pct == round((3 / 8) * 100, 1)  # 37.5%

    # Gap distribution
    assert "No Gap" in summary.gap_distribution
    assert summary.gap_distribution["No Gap"] >= 1  # E_INTEL_1 has no gap
    assert summary.gap_distribution["Low (1-5)"] >= 1  # E_INTEL_2 has 2 gap points


def test_privacy_suppression_under_min_group_size(db_session):
    """
    Verifies Section 17.5 & Section 27:
    - Department with < 5 employees is masked/suppressed for employee or manager.
    - Department with >= 5 employees is unmasked.
    - Admin/super-admin can see unmasked data.
    """
    # 1. As regular employee/manager
    summary_user = get_company_intelligence_summary(
        db=db_session,
        company_id="C_INTEL_TEST",
        min_group_size=5,
        user_role="employee",
    )

    d_large = next(d for d in summary_user.department_breakdown if d.department_id == "D_INTEL_LARGE")
    d_small = next(d for d in summary_user.department_breakdown if d.department_id == "D_INTEL_SMALL")

    assert d_large.is_suppressed is False
    assert d_large.total_employees == 6
    assert d_large.assessed_employees == 3

    # Small department (< 5) must be suppressed for privacy!
    assert d_small.is_suppressed is True
    assert d_small.total_employees == 0
    assert d_small.assessed_employees == 0

    # 2. As hr_admin / super_admin
    summary_admin = get_company_intelligence_summary(
        db=db_session,
        company_id="C_INTEL_TEST",
        min_group_size=5,
        user_role="hr_admin",
    )
    d_small_admin = next(d for d in summary_admin.department_breakdown if d.department_id == "D_INTEL_SMALL")
    assert d_small_admin.is_suppressed is False
    assert d_small_admin.total_employees == 2


def test_skill_coverage_heatmap_and_risk_bands(db_session):
    """
    Verifies Section 17.3 Heatmap:
    - Skill coverage ratio calculation
    - Risk band classification (Low, Moderate, High, Critical)
    """
    heatmap = get_skill_coverage_heatmap(
        db=db_session,
        company_id="C_INTEL_TEST",
    )

    assert len(heatmap) > 0
    py_item = next(item for item in heatmap if item.skill_id == "S_INTEL_PY")
    assert py_item.skill_name == "Python"
    assert py_item.roles_requiring == 2  # R1, R2

    # E1 has L4 (proficient for R1 req 4), E2 has L3 (<4), E3 has L1 (<4), E4-6 have L0 (<4)
    # evaluated count = 6 (in R1)
    # proficient = 1
    # coverage % = 1 / 6 * 100 = 16.7% -> Critical risk
    assert py_item.shortage_risk in ["High", "Critical"]


def test_mobility_pipeline_and_no_pipeline_detection(db_session):
    """
    Verifies Section 21.8:
    - Mobility pipeline role summaries
    - Detection of roles with no internal pipeline
    """
    pipeline = get_mobility_pipeline_overview(
        db=db_session,
        company_id="C_INTEL_TEST",
    )

    assert len(pipeline) == 3
    r2_summary = next(p for p in pipeline if p.role_id == "R_INTEL_2")
    assert r2_summary.role_title == "Lead Architect"
    assert r2_summary.has_incoming_paths is True

    r3_summary = next(p for p in pipeline if p.role_id == "R_INTEL_3")
    assert r3_summary.pipeline_health == "No Pipeline"
    assert r3_summary.has_incoming_paths is False


def test_workforce_intelligence_api_endpoints_and_tenant_isolation(db_session):
    """
    Verifies Section 17.5 & tenant isolation on intelligence API endpoints:
    - /api/v1/intelligence/summary
    - /api/v1/intelligence/heatmap
    - /api/v1/intelligence/pipeline
    - Tenant isolation: User from C001 cannot access C_INTEL_TEST
    """
    from fastapi.testclient import TestClient
    from app.main import app
    from app.auth import get_current_user

    client = TestClient(app)

    # 1. User from C_INTEL_TEST
    intel_user = User(
        id=991,
        email="admin.intel@test.com",
        hashed_password="pw",
        role="org_admin",
        company_id="C_INTEL_TEST",
        employee_id="E_INTEL_1",
    )

    from app.database import get_db

    app.dependency_overrides[get_current_user] = lambda: intel_user
    app.dependency_overrides[get_db] = lambda: db_session

    # Summary
    res = client.get("/api/v1/intelligence/summary")
    assert res.status_code == 200
    data = res.json()
    assert data["company_id"] == "C_INTEL_TEST"
    assert data["total_employees"] == 8
    assert data["total_roles"] == 3
    assert data["total_mapped_skills"] == 3
    assert "Critical (>15)" in data["gap_distribution"]

    # Heatmap
    res_heat = client.get("/api/v1/intelligence/heatmap")
    assert res_heat.status_code == 200
    heat_data = res_heat.json()
    assert len(heat_data) > 0
    assert any(h["skill_name"] == "Python" for h in heat_data)

    # Pipeline
    res_pipe = client.get("/api/v1/intelligence/pipeline")
    assert res_pipe.status_code == 200
    pipe_data = res_pipe.json()
    assert len(pipe_data) == 3

    # 2. Tenant Isolation: Employee from another company trying to access C_INTEL_TEST
    other_user = User(
        id=992,
        email="emp.other@test.com",
        hashed_password="pw",
        role="employee",
        company_id="C001",
        employee_id="E001",
    )
    app.dependency_overrides[get_current_user] = lambda: other_user

    res_forbidden = client.get("/api/v1/intelligence/summary?company_id=C_INTEL_TEST")
    assert res_forbidden.status_code == 403
    assert "permission required" in res_forbidden.json()["detail"]
    other_user.role="hr_admin"
    res_cross=client.get("/api/v1/intelligence/summary?company_id=C_INTEL_TEST")
    assert res_cross.status_code==403
    assert "Cannot access workforce intelligence" in res_cross.json()["detail"]

    # Clear override
    app.dependency_overrides.clear()
