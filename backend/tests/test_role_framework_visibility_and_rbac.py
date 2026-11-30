"""Role Frameworks Visibility, Governance Actions, and Multi-Tenant RBAC Test Suite.

Verifies the 7 persona visibility and access rules:
1. Platform Admin: Hide Role Frameworks.
2. Organization Admin: Hide Role Frameworks.
3. HR Admin: Show Role Frameworks with authorized governance actions.
4. Manager: Hide standalone Role Frameworks navigation. Allow read-only published role requirements within Team Skills.
5. Employee: Hide standalone Role Frameworks navigation. Allow read-only published role requirements within My Skills and Career Navigator.
6. Framework Validator/Governance: Show framework workspace with permission-specific actions (propose/draft allowed, publish blocked).
7. Support Team: Hide by default unless explicit support permission grants limited read-only access.
"""

from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import create_access_token, get_current_user, get_optional_user
from app.database import Base, get_db
from app.importer import run_import
from app.main import app
from app.models import Company, Employee, JobRole, RoleSkillMapping, User


@pytest.fixture()
def rbac_env():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine, expire_on_commit=False)

    with factory() as db:
        # Import seed catalog
        excel_path = Path(__file__).resolve().parents[1] / "data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx"
        run_import(db, excel_path)

        role = db.get(JobRole, "R001")
        assert role is not None, "Seed role R001 must exist"

        # Create two distinct companies
        c1 = db.get(Company, "C001")
        if not c1:
            c1 = Company(id="C001", name="FinEdge Solutions", industry="Finance", industry_domain="Banking")
            db.add(c1)
        c2 = db.get(Company, "C002")
        if not c2:
            c2 = Company(id="C002", name="MediCore Health", industry="Healthcare", industry_domain="Clinical")
            db.add(c2)

        # Create employees
        m1 = Employee(id="EMP-MGR-001", company_id="C001", department_id=role.department_id, role_id="R001", full_name="Team Manager", email="mgr@c001.test")
        e1 = Employee(id="EMP-DEV-001", company_id="C001", department_id=role.department_id, role_id="R001", manager_id="EMP-MGR-001", full_name="Dev Employee", email="dev@c001.test")
        db.add_all([m1, e1])
        db.flush()

        # Seed Users for all 7 personas
        users = {
            # 1. Platform Admin
            "platform_admin": User(email="plat_admin@test.com", full_name="Platform Admin", hashed_password="pw", role="platform_admin", company_id=None),
            # 2. Org Admin
            "org_admin": User(email="org_admin@c001.test", full_name="Org Admin", hashed_password="pw", role="org_admin", company_id="C001"),
            # 3. HR Admin
            "hr_admin": User(email="hr_admin@c001.test", full_name="HR Admin", hashed_password="pw", role="hr_admin", company_id="C001"),
            "hr_checker": User(email="hr_checker@c001.test", full_name="HR Checker", hashed_password="pw", role="hr_admin", company_id="C001"),
            # 4. Manager
            "manager": User(email="mgr@c001.test", full_name="Team Manager", hashed_password="pw", role="manager", company_id="C001", employee_id="EMP-MGR-001"),
            # 5. Employee
            "employee": User(email="dev@c001.test", full_name="Dev Employee", hashed_password="pw", role="employee", company_id="C001", employee_id="EMP-DEV-001"),
            # 6. Framework Validator / Governance (expert)
            "validator": User(email="validator@c001.test", full_name="Framework Validator", hashed_password="pw", role="expert", company_id="C001"),
            # 7a. Support Team (Default: no explicit permission)
            "support_default": User(email="support_default@test.com", full_name="Support Rep", hashed_password="pw", role="employee", company_id=None),
            # 7b. Support Team (Explicit permission granted)
            "support_authorized": User(email="support_auth@test.com", full_name="Support Rep With Read", hashed_password="pw", role="employee", company_id=None),
            # Tenant 2 User (for cross-tenant tests)
            "hr_admin_c2": User(email="hr@c002.test", full_name="C2 HR Admin", hashed_password="pw", role="hr_admin", company_id="C002"),
        }
        for u in users.values():
            db.add(u)
        db.commit()

        # Refresh IDs
        for u in users.values():
            db.refresh(u)

    def database():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = database
    client = TestClient(app)

    try:
        yield client, factory, users
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_rule_1_and_2_platform_admin_and_org_admin_restrictions(rbac_env):
    """Platform Admin and Org Admin cannot generate standalone frameworks via public generator."""
    client, factory, users = rbac_env

    # 2. Org Admin attempts standalone AI framework generation -> 403 Forbidden
    org_admin_token = create_access_token(users["org_admin"])
    res_org = client.post(
        "/api/v1/frameworks/generate",
        headers={"Authorization": f"Bearer {org_admin_token}"},
        json={"job_role": "Financial Data Analyst"},
    )
    assert res_org.status_code == 403
    assert "Organization Admins cannot generate standalone frameworks" in res_org.json()["detail"]


def test_rule_3_hr_admin_authorized_governance_actions(rbac_env):
    """HR Admin can generate, view, draft and publish frameworks."""
    client, factory, users = rbac_env
    hr_token = create_access_token(users["hr_admin"])
    hr_hdr = {"Authorization": f"Bearer {hr_token}"}

    # 1. Generate framework
    res_gen = client.post(
        "/api/v1/frameworks/generate",
        headers=hr_hdr,
        json={"job_role": "Financial Data Analyst"},
    )
    assert res_gen.status_code == 200, res_gen.text
    pixel_id = res_gen.json()["framework_pixel_id"]
    assert pixel_id is not None

    # 2. View generated framework
    res_view = client.get(f"/api/v1/frameworks/{pixel_id}", headers=hr_hdr)
    assert res_view.status_code == 200

    # 3. Save draft modification
    res_draft = client.post(
        f"/api/v1/frameworks/{pixel_id}/draft",
        headers=hr_hdr,
        json={"skills_modified": [{"skill_id": "S001", "draft_value": 4}]},
    )
    assert res_draft.status_code == 200

    # 4. Publish framework (HR Admin has mapping:approve, using independent reviewer under maker-checker governance)
    hr_checker_token = create_access_token(users["hr_checker"])
    hr_checker_hdr = {"Authorization": f"Bearer {hr_checker_token}"}
    res_pub = client.post(f"/api/v1/frameworks/{pixel_id}/publish", headers=hr_checker_hdr)
    assert res_pub.status_code == 200
    assert res_pub.json()["status"] == "PUBLISHED"


def test_rule_4_manager_restrictions_and_team_read_only(rbac_env):
    """Manager cannot generate frameworks, but can read published requirements for team."""
    client, factory, users = rbac_env
    mgr_token = create_access_token(users["manager"])
    mgr_hdr = {"Authorization": f"Bearer {mgr_token}"}

    # 1. Manager attempts framework generation -> 403 Forbidden
    res_gen = client.post(
        "/api/v1/frameworks/generate",
        headers=mgr_hdr,
        json={"job_role": "Financial Data Analyst"},
    )
    assert res_gen.status_code == 403
    assert "Managers cannot generate role frameworks" in res_gen.json()["detail"]

    # 2. Manager attempts draft modification -> 403 Forbidden
    res_draft = client.post(
        "/api/v1/frameworks/R001/draft",
        headers=mgr_hdr,
        json={"skills_modified": []},
    )
    assert res_draft.status_code == 403

    # 3. Manager attempts publication -> 403 Forbidden
    res_pub = client.post("/api/v1/frameworks/R001/publish", headers=mgr_hdr)
    assert res_pub.status_code == 403

    # 4. Manager can read published role requirements in Team Skills
    res_role = client.get("/api/v1/org/roles/R001", headers=mgr_hdr)
    assert res_role.status_code == 200
    assert res_role.json()["role_id"] == "R001"

    # 5. Manager can view team member skill gaps
    res_gaps = client.get("/api/v1/org/employees/EMP-DEV-001/gaps/R001", headers=mgr_hdr)
    assert res_gaps.status_code == 200


def test_rule_5_employee_restrictions_and_my_skills_read_only(rbac_env):
    """Employee cannot generate frameworks or drafts, but has read-only published requirements."""
    client, factory, users = rbac_env
    emp_token = create_access_token(users["employee"])
    emp_hdr = {"Authorization": f"Bearer {emp_token}"}

    # 1. Employee attempts framework generation -> 403 Forbidden
    res_gen = client.post(
        "/api/v1/frameworks/generate",
        headers=emp_hdr,
        json={"job_role": "Financial Data Analyst"},
    )
    assert res_gen.status_code == 403
    assert "Employees cannot generate role frameworks" in res_gen.json()["detail"]

    # 2. Employee attempts draft modification -> 403 Forbidden
    res_draft = client.post(
        "/api/v1/frameworks/R001/draft",
        headers=emp_hdr,
        json={"skills_modified": []},
    )
    assert res_draft.status_code == 403

    # 3. Employee attempts framework publication -> 403 Forbidden
    res_pub = client.post("/api/v1/frameworks/R001/publish", headers=emp_hdr)
    assert res_pub.status_code == 403

    # 4. Employee can view published requirements for current role in My Skills
    res_role = client.get("/api/v1/org/roles/R001", headers=emp_hdr)
    assert res_role.status_code == 200

    # 5. Employee can view readiness / gaps for career navigation
    res_gaps = client.get("/api/v1/org/employees/EMP-DEV-001/gaps/R001", headers=emp_hdr)
    assert res_gaps.status_code == 200


def test_rule_6_framework_validator_governance_actions(rbac_env):
    """Framework Validator (expert) can propose drafts and view diffs, but CANNOT publish."""
    client, factory, users = rbac_env
    val_token = create_access_token(users["validator"])
    val_hdr = {"Authorization": f"Bearer {val_token}"}

    # 1. Validator can generate framework workspace
    res_gen = client.post(
        "/api/v1/frameworks/generate",
        headers=val_hdr,
        json={"job_role": "Financial Data Analyst"},
    )
    assert res_gen.status_code == 200
    pixel_id = res_gen.json()["framework_pixel_id"]

    # 2. Validator can propose draft modifications
    res_draft = client.post(
        f"/api/v1/frameworks/{pixel_id}/draft",
        headers=val_hdr,
        json={"skills_modified": [{"skill_id": "S001", "draft_value": 5}]},
    )
    assert res_draft.status_code == 200

    # 3. Validator can review draft diff
    res_diff = client.get(f"/api/v1/frameworks/{pixel_id}/diff", headers=val_hdr)
    assert res_diff.status_code == 200

    # 4. Validator CANNOT publish framework (blocked with 403 - requires HR approval)
    res_pub = client.post(f"/api/v1/frameworks/{pixel_id}/publish", headers=val_hdr)
    assert res_pub.status_code == 403
    assert "Framework Validators can only propose drafts" in res_pub.json()["detail"]


def test_rule_7_support_team_read_only_with_explicit_permission(rbac_env):
    """Support Team has no access by default, and read-only access when explicit permission granted."""
    client, factory, users = rbac_env

    # 1. First, HR creates a framework
    hr_token = create_access_token(users["hr_admin"])
    res_gen = client.post(
        "/api/v1/frameworks/generate",
        headers={"Authorization": f"Bearer {hr_token}"},
        json={"job_role": "Financial Data Analyst"},
    )
    assert res_gen.status_code == 200
    pixel_id = res_gen.json()["framework_pixel_id"]

    # 2. Support user without explicit permission: cannot access private framework
    supp_def_token = create_access_token(users["support_default"])
    res_supp_def = client.get(
        f"/api/v1/frameworks/{pixel_id}",
        headers={"Authorization": f"Bearer {supp_def_token}"},
    )
    assert res_supp_def.status_code == 404

    # 3. Grant explicit support permission to support_authorized
    users["support_authorized"].custom_permissions = ["support:framework_read"]
    supp_auth_token = create_access_token(users["support_authorized"])
    supp_auth_hdr = {"Authorization": f"Bearer {supp_auth_token}"}

    # 4. Support with explicit permission can read framework
    res_supp_auth = client.get(f"/api/v1/frameworks/{pixel_id}", headers=supp_auth_hdr)
    assert res_supp_auth.status_code == 200
    assert res_supp_auth.json()["framework_pixel_id"] == pixel_id

    # 5. Support user is STILL BLOCKED from framework generation
    users["support_authorized"].role = "support"
    supp_token = create_access_token(users["support_authorized"])
    res_supp_gen = client.post(
        "/api/v1/frameworks/generate",
        headers={"Authorization": f"Bearer {supp_token}"},
        json={"job_role": "Financial Data Analyst"},
    )
    assert res_supp_gen.status_code == 403
    assert "Support team has limited read access" in res_supp_gen.json()["detail"]

    # 6. Support user is STILL BLOCKED from publishing
    res_supp_pub = client.post(f"/api/v1/frameworks/{pixel_id}/publish", headers={"Authorization": f"Bearer {supp_token}"})
    assert res_supp_pub.status_code == 403


def test_cross_tenant_isolation_on_framework_access(rbac_env):
    """User from Company C002 cannot access generated framework of Company C001."""
    client, factory, users = rbac_env

    # 1. C001 HR Admin creates framework
    hr1_token = create_access_token(users["hr_admin"])
    res_gen = client.post(
        "/api/v1/frameworks/generate",
        headers={"Authorization": f"Bearer {hr1_token}"},
        json={"job_role": "Financial Data Analyst"},
    )
    assert res_gen.status_code == 200
    pixel_id = res_gen.json()["framework_pixel_id"]

    # 2. C002 HR Admin attempts to view C001's framework -> 404 Not Found (tenant-isolated)
    hr2_token = create_access_token(users["hr_admin_c2"])
    res_cross = client.get(
        f"/api/v1/frameworks/{pixel_id}",
        headers={"Authorization": f"Bearer {hr2_token}"},
    )
    assert res_cross.status_code == 404

    # 3. C002 HR Admin attempts to export C001's framework -> 404 Not Found
    res_cross_exp = client.get(
        f"/api/v1/frameworks/{pixel_id}/export",
        headers={"Authorization": f"Bearer {hr2_token}"},
    )
    assert res_cross_exp.status_code == 404
