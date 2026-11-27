"""Regression and verification tests for Maker-Checker governance, Executive role, and Fresher onboarding."""
from datetime import date
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import (
    Company,
    Department,
    JobRole,
    Skill,
    ProficiencyLevel,
    RoleSkillMapping,
    MappingChangeProposal,
    User,
    Employee,
)
from app.auth import create_access_token, hash_password, get_current_user


@pytest.fixture()
def setup_governance():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine, expire_on_commit=False)

    with Session() as db:
        for lvl, name in [(1, "Awareness"), (2, "Novice"), (3, "Proficient"), (4, "Advanced"), (5, "Expert")]:
            db.add(ProficiencyLevel(level=lvl, name=name, descriptor=f"Level {lvl}"))

        c1 = Company(id="CORP-X", name="Corp X", industry="Technology", industry_domain="Software")
        db.add(c1)

        d1 = Department(id="DEPT-1", company_id="CORP-X", name="Eng")
        db.add(d1)

        r1 = JobRole(id="R-TEST", company_id="CORP-X", department_id="DEPT-1", job_title="Dev", job_family="Tech", career_level="L2", industry="Tech")
        s1 = Skill(id="S-TEST", name="Python", category="Backend", category_slug="technical_methods", definition="Python programming", skill_type="Technical")
        db.add_all([r1, s1])
        db.flush()

        m1 = RoleSkillMapping(
            pixel_id="PX-RTEST-STEST",
            company_id="CORP-X",
            department_id="DEPT-1",
            role_id="R-TEST",
            skill_id="S-TEST",
            industry="Technology",
            required_level=3,
            requirement_type="Mandatory",
            importance="High",
            lifecycle_status="Active",
            skill_trend="Current",
            demand_direction="Growing",
            observation_period="2024-2026",
            trend_rationale="Core competency",
            confidence_score=0.95,
        )
        db.add(m1)

        u_hr1 = User(id=10, email="hr1@corpx.com", full_name="HR Maker", hashed_password=hash_password("pw"), role="hr_admin", company_id="CORP-X", is_active=True)
        u_hr2 = User(id=11, email="hr2@corpx.com", full_name="HR Checker", hashed_password=hash_password("pw"), role="hr_admin", company_id="CORP-X", is_active=True)
        u_exec = User(id=12, email="exec@corpx.com", full_name="Executive", hashed_password=hash_password("pw"), role="executive", company_id="CORP-X", is_active=True)
        u_fresher = User(id=13, email="fresher@corpx.com", full_name="Fresher Dev", hashed_password=hash_password("pw"), role="employee", company_id="CORP-X", employee_id=None, is_active=True)
        db.add_all([u_hr1, u_hr2, u_exec, u_fresher])
        db.commit()

    def override_db():
        with Session() as s:
            yield s

    app.dependency_overrides[get_db] = override_db
    try:
        yield TestClient(app), Session, {"hr1": u_hr1, "hr2": u_hr2, "exec": u_exec, "fresher": u_fresher}
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_maker_checker_prohibits_self_approval(setup_governance):
    client, Session, users = setup_governance
    hr1_token = create_access_token(users["hr1"])
    hr2_token = create_access_token(users["hr2"])

    # 1. HR Maker creates change proposal
    res_prop = client.post(
        "/api/v1/org/mappings/PX-RTEST-STEST/proposals",
        json={
            "required_level": 4,
            "requirement_type": "Mandatory",
            "importance": "High",
            "reason": "Upgrade requirement to level 4",
        },
        headers={"Authorization": f"Bearer {hr1_token}"},
    )
    assert res_prop.status_code == 200, res_prop.text
    prop_id = res_prop.json()["id"]

    # 2. Self-approval by HR Maker MUST BE REJECTED with 403
    res_self = client.post(
        f"/api/v1/org/mapping-proposals/{prop_id}/review",
        json={"approve": True, "reason": "Self-approving my proposal"},
        headers={"Authorization": f"Bearer {hr1_token}"},
    )
    assert res_self.status_code == 403
    assert "Maker-checker governance" in res_self.json()["detail"]

    # 3. Independent review by HR Checker succeeds
    res_checker = client.post(
        f"/api/v1/org/mapping-proposals/{prop_id}/review",
        json={"approve": True, "reason": "Verified and approved by independent reviewer"},
        headers={"Authorization": f"Bearer {hr2_token}"},
    )
    assert res_checker.status_code == 200
    assert res_checker.json()["status"] == "Published"

    # Verify database was updated
    with Session() as db:
        mapping = db.get(RoleSkillMapping, "PX-RTEST-STEST")
        assert mapping.required_level == 4


def test_executive_role_permissions_and_mutation_rejection(setup_governance):
    client, Session, users = setup_governance
    exec_token = create_access_token(users["exec"])
    exec_hdr = {"Authorization": f"Bearer {exec_token}"}

    # 1. Executive can query workforce intelligence
    res_int = client.get("/api/v1/intelligence/summary", headers=exec_hdr)
    assert res_int.status_code == 200

    # 2. Executive cannot propose mapping changes
    res_prop = client.post(
        "/api/v1/org/mappings/PX-RTEST-STEST/proposals",
        json={"required_level": 5, "requirement_type": "Mandatory", "importance": "High", "reason": "Exec edit"},
        headers=exec_hdr,
    )
    assert res_prop.status_code == 403

    # 3. Executive cannot manage org structure
    res_org = client.post(
        "/api/v1/org/departments",
        json={"company_id": "CORP-X", "name": "New Dept"},
        headers=exec_hdr,
    )
    assert res_org.status_code == 403


def test_fresher_without_employee_id_can_access_company_framework(setup_governance):
    client, Session, users = setup_governance
    fresher_token = create_access_token(users["fresher"])
    fresher_hdr = {"Authorization": f"Bearer {fresher_token}"}

    # Fresher without employee_id can query roles and role details of their organization
    res_roles = client.get("/api/v1/org/roles", headers=fresher_hdr)
    assert res_roles.status_code == 200

    res_role_detail = client.get("/api/v1/org/roles/R-TEST", headers=fresher_hdr)
    assert res_role_detail.status_code == 200


def test_provision_new_organisation_api_success(setup_governance):
    client, Session, users = setup_governance
    # Platform admin / super admin / org admin can provision an organization
    with Session() as db:
        admin = User(
            id=99,
            email="platform.admin@rsf.local",
            full_name="Platform Admin",
            hashed_password=hash_password("adminpass"),
            role="platform_admin",
            is_active=True,
        )
        db.add(admin)
        db.commit()
    admin_token = create_access_token(admin)
    admin_hdr = {"Authorization": f"Bearer {admin_token}"}

    payload = {
        "name": "A2z",
        "industry": "Technology",
        "industry_domain": "enterprise_software",
        "admin_full_name": "mithin",
        "admin_email": "mithina2z@gmail.com",
        "admin_password": "TempPassword123!",
    }

    res = client.post("/api/v1/org/companies", json=payload, headers=admin_hdr)
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["name"] == "A2z"
    assert data["industry"] == "Technology"
    assert data["industry_domain"] == "enterprise_software"
    assert data["department_count"] == 3
    assert len(data["departments"]) == 3

    # Verify persisted in database
    with Session() as db:
        company = db.scalar(select(Company).where(Company.name == "A2z"))
        assert company is not None
        assert company.industry == "Technology"

        # Check departments
        depts = db.scalars(select(Department).where(Department.company_id == company.id)).all()
        assert len(depts) == 3

        # Check provisioned admin user
        admin_user = db.scalar(select(User).where(User.email == "mithina2z@gmail.com"))
        assert admin_user is not None
        assert admin_user.company_id == company.id
        assert admin_user.role in ("org_admin", "hr_admin")
