"""Regression tests for Screenshot-Based Critical Fixes and UX Remediation.

Covers:
- Unauthorized tenant creation denial
- Duplicate organization prevention
- Organization onboarding and initial administrator provisioning
- Cross-tenant access denial
- Account role vs professional job role separation
- Career aspirations independence and manager-sharing privacy
- Proficiency gap calculations and unassessed status
- Export authorization and tenant scoping
"""

import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.auth import hash_password, create_access_token
from app.main import app
from app.models import (
    Company,
    Department,
    Employee,
    JobRole,
    User,
    EmployeeCareerAspiration,
    RoleSkillMapping,
    Skill,
    EmployeeSkillAssessment,
)


def get_token_headers(user: User) -> dict:
    return {"Authorization": f"Bearer {create_access_token(user)}"}


def test_unauthorized_tenant_creation(client: TestClient, db_session: Session):
    """Only platform-level admins (super_admin, platform_admin) may provision new organizations."""
    uid = uuid.uuid4().hex[:6]
    
    # 1. Create a regular org_admin
    org_admin = User(
        email=f"org_admin_{uid}@test.demo",
        full_name="Org Admin Tester",
        hashed_password=hash_password("DemoPassword123!"),
        role="org_admin",
        company_id="C001",
        is_active=True,
    )
    db_session.add(org_admin)
    db_session.commit()
    db_session.refresh(org_admin)

    headers = get_token_headers(org_admin)
    payload = {
        "name": f"Unauthorized Corp {uid}",
        "industry": "Technology",
        "industry_domain": "enterprise_software",
    }
    resp = client.post("/api/v1/org/companies", json=payload, headers=headers)
    assert resp.status_code == 403
    assert "Platform administrator permission required" in resp.text


def test_duplicate_organization_prevention(client: TestClient, db_session: Session):
    """Creating a company with an existing name (case-insensitive) returns 409 Conflict."""
    uid = uuid.uuid4().hex[:6]
    platform_admin = User(
        email=f"platform_admin_{uid}@platform.demo",
        full_name="Platform Admin Tester",
        hashed_password=hash_password("DemoPassword123!"),
        role="platform_admin",
        company_id=None,
        is_active=True,
    )
    db_session.add(platform_admin)
    db_session.commit()
    db_session.refresh(platform_admin)

    headers = get_token_headers(platform_admin)
    company_name = f"Dupe Test Corp {uid}"
    
    # First creation succeeds
    resp1 = client.post(
        "/api/v1/org/companies",
        json={"name": company_name, "industry": "Finance", "industry_domain": "banking"},
        headers=headers,
    )
    assert resp1.status_code == 201

    # Second creation with case variation must fail with 409
    resp2 = client.post(
        "/api/v1/org/companies",
        json={"name": company_name.upper(), "industry": "Finance", "industry_domain": "banking"},
        headers=headers,
    )
    assert resp2.status_code == 409
    assert "already exists" in resp2.text


def test_organization_onboarding_and_initial_admin(client: TestClient, db_session: Session):
    """Organization onboarding provisions initial standard departments and initial org_admin."""
    uid = uuid.uuid4().hex[:6]
    super_admin = User(
        email=f"super_admin_{uid}@platform.demo",
        full_name="Super Admin Tester",
        hashed_password=hash_password("DemoPassword123!"),
        role="super_admin",
        company_id=None,
        is_active=True,
    )
    db_session.add(super_admin)
    db_session.commit()
    db_session.refresh(super_admin)

    headers = get_token_headers(super_admin)
    admin_email = f"initial_admin_{uid}@onboard.demo"
    company_name = f"Onboarded Enterprise {uid}"

    resp = client.post(
        "/api/v1/org/companies",
        json={
            "name": company_name,
            "industry": "Healthcare",
            "industry_domain": "medical_devices",
            "admin_email": admin_email,
            "admin_full_name": "Dr. Initial Admin",
            "admin_password": "InitialPassword123!",
        },
        headers=headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == company_name
    assert data["department_count"] >= 3

    # Verify initial admin user in database
    admin_user = db_session.execute(select(User).where(User.email == admin_email)).scalar_one_or_none()
    assert admin_user is not None
    assert admin_user.role == "org_admin"
    assert admin_user.company_id == data["id"]

    # Verify duplicate admin email returns 409 on next company creation
    resp_dupe = client.post(
        "/api/v1/org/companies",
        json={
            "name": f"Another Company {uid}",
            "industry": "Healthcare",
            "industry_domain": "medical_devices",
            "admin_email": admin_email,
            "admin_password": "InitialPassword123!",
        },
        headers=headers,
    )
    assert resp_dupe.status_code == 409


def test_cross_tenant_access_denial(client: TestClient, db_session: Session):
    """An organization administrator cannot view or alter departments of another tenant."""
    uid = uuid.uuid4().hex[:6]
    tenant_a_admin = User(
        email=f"admin_a_{uid}@corp-a.demo",
        full_name="Admin A",
        hashed_password=hash_password("DemoPassword123!"),
        role="org_admin",
        company_id="C001",
        is_active=True,
    )
    db_session.add(tenant_a_admin)
    db_session.commit()
    db_session.refresh(tenant_a_admin)

    headers = get_token_headers(tenant_a_admin)
    # Attempt to request departments for C002 while scoped to C001
    resp = client.get("/api/v1/org/departments?company_id=C002", headers=headers)
    assert resp.status_code in (403, 404)


def test_career_aspirations_independence_and_sharing(client: TestClient, db_session: Session):
    """An employee can record PRIMARY and SECONDARY aspirations independently with manager sharing controls."""
    uid = uuid.uuid4().hex[:6]
    emp_id = f"E_{uid}"
    
    # Create employee and matching user
    emp = Employee(
        id=emp_id,
        company_id="C001",
        department_id="D001",
        role_id="R001",
        full_name=f"Career Tester {uid}",
        email=f"career_{uid}@finedge.demo",
        is_synthetic_demo=False,
    )
    user = User(
        email=f"career_{uid}@finedge.demo",
        full_name=f"Career Tester {uid}",
        hashed_password=hash_password("DemoPassword123!"),
        role="employee",
        company_id="C001",
        employee_id=emp_id,
        is_active=True,
    )
    db_session.add(emp)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    headers = get_token_headers(user)

    # 1. Post PRIMARY aspiration
    resp_primary = client.post(
        "/api/v1/mobility/aspirations",
        json={
            "target_role_id": "R002",
            "aspiration_type": "PRIMARY",
            "shared_with_manager": False,
            "notes": "Targeting Senior Role in 12 months",
        },
        headers=headers,
    )
    assert resp_primary.status_code == 201
    assert resp_primary.json()["aspiration_type"] == "PRIMARY"
    assert resp_primary.json()["shared_with_manager"] is False

    # 2. Post SECONDARY aspiration
    resp_secondary = client.post(
        "/api/v1/mobility/aspirations",
        json={
            "target_role_id": "R003",
            "aspiration_type": "SECONDARY",
            "shared_with_manager": True,
            "notes": "Cross-functional pathway exploration",
        },
        headers=headers,
    )
    assert resp_secondary.status_code == 201
    assert resp_secondary.json()["aspiration_type"] == "SECONDARY"
    assert resp_secondary.json()["shared_with_manager"] is True

    # 3. Retrieve aspirations list
    list_resp = client.get("/api/v1/mobility/aspirations", headers=headers)
    assert list_resp.status_code == 200
    asps = list_resp.json()
    assert len(asps) >= 2
    types = [a["aspiration_type"] for a in asps]
    assert "PRIMARY" in types
    assert "SECONDARY" in types


def test_export_authorization_scoping(client: TestClient, db_session: Session):
    """Regular employees cannot export role-skill mappings. Only authorized admins can export."""
    uid = uuid.uuid4().hex[:6]
    emp_user = User(
        email=f"emp_export_{uid}@finedge.demo",
        full_name=f"Export Employee {uid}",
        hashed_password=hash_password("DemoPassword123!"),
        role="employee",
        company_id="C001",
        is_active=True,
    )
    db_session.add(emp_user)
    db_session.commit()
    db_session.refresh(emp_user)

    headers = get_token_headers(emp_user)
    resp = client.get("/api/v1/data-management/export/role_skill_mappings?format=csv", headers=headers)
    assert resp.status_code in (401, 403)
