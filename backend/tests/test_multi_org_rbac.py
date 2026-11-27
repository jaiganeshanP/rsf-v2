import uuid
from datetime import date
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Company, Department, JobRole, Employee, EmployeeSkillAssessment, User
from app.auth import create_access_token, hash_password


@pytest.fixture()
def rbac_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)

    with Session() as db:
        # Create 2 Organizations
        c1 = Company(id="ORG-A", name="Acme Org A", industry="Technology", industry_domain="Software")
        c2 = Company(id="ORG-B", name="Beta Org B", industry="Finance", industry_domain="Banking")
        db.add_all([c1, c2])

        d1 = Department(id="DEP-A", company_id="ORG-A", name="Engineering A")
        d2 = Department(id="DEP-B", company_id="ORG-B", name="Engineering B")
        db.add_all([d1, d2])

        r1 = JobRole(id="ROLE-A", company_id="ORG-A", department_id="DEP-A", job_title="Developer A", job_family="Tech", career_level="Mid", industry="Software")
        r2 = JobRole(id="ROLE-B", company_id="ORG-B", department_id="DEP-B", job_title="Developer B", job_family="Tech", career_level="Mid", industry="Software")
        db.add_all([r1, r2])

        # Org A employees: Manager M1, Reports E1 and E2
        m1 = Employee(id="EMP-M1", company_id="ORG-A", department_id="DEP-A", role_id="ROLE-A", full_name="Manager 1", email="m1@orga.com")
        e1 = Employee(id="EMP-E1", company_id="ORG-A", department_id="DEP-A", role_id="ROLE-A", manager_id="EMP-M1", full_name="Dev 1", email="e1@orga.com")
        e2 = Employee(id="EMP-E2", company_id="ORG-A", department_id="DEP-A", role_id="ROLE-A", manager_id="OTHER-MGR", full_name="Dev 2 (Other Team)", email="e2@orga.com")
        
        # Org B employee: EB
        eb = Employee(id="EMP-B1", company_id="ORG-B", department_id="DEP-B", role_id="ROLE-B", full_name="Beta Dev", email="b1@orgb.com")
        db.add_all([m1, e1, e2, eb])

        # Users
        u_super = User(id=1, email="super@rsf.local", full_name="Super Admin", hashed_password=hash_password("pass"), role="super_admin", is_active=True)
        u_orga = User(id=2, email="admin@orga.com", full_name="Org Admin A", hashed_password=hash_password("pass"), role="org_admin", company_id="ORG-A", is_active=True)
        u_hr = User(id=3, email="hr@orga.com", full_name="HR Admin A", hashed_password=hash_password("pass"), role="hr_admin", company_id="ORG-A", is_active=True)
        u_mgr = User(id=4, email="m1@orga.com", full_name="Manager 1", hashed_password=hash_password("pass"), role="manager", company_id="ORG-A", employee_id="EMP-M1", is_active=True)
        u_emp = User(id=5, email="e1@orga.com", full_name="Dev 1", hashed_password=hash_password("pass"), role="employee", company_id="ORG-A", employee_id="EMP-E1", is_active=True)
        db.add_all([u_super, u_orga, u_hr, u_mgr, u_emp])
        db.commit()

    def override_db():
        with Session() as s:
            yield s

    app.dependency_overrides[get_db] = override_db
    try:
        yield TestClient(app), Session
    finally:
        app.dependency_overrides.clear()


def test_multi_org_and_role_isolation(rbac_client):
    client, Session = rbac_client

    with Session() as db:
        users = {u.role: create_access_token(u) for u in db.scalars(select(User)).all()}

    super_hdr = {"Authorization": f"Bearer {users['super_admin']}"}
    orga_hdr = {"Authorization": f"Bearer {users['org_admin']}"}
    hr_hdr = {"Authorization": f"Bearer {users['hr_admin']}"}
    mgr_hdr = {"Authorization": f"Bearer {users['manager']}"}
    emp_hdr = {"Authorization": f"Bearer {users['employee']}"}

    # 1. Super Admin sees all employees across all orgs (4 employees)
    res = client.get("/api/v1/org/employees", headers=super_hdr)
    assert res.status_code == 200
    assert len(res.json()) == 4

    # 2. Org Admin sees only Org A employees (3 employees)
    res = client.get("/api/v1/org/employees", headers=orga_hdr)
    assert res.status_code == 200
    assert len(res.json()) == 3
    assert all(e["company_id"] == "ORG-A" for e in res.json())

    # 3. HR Admin sees only Org A employees (3 employees)
    res = client.get("/api/v1/org/employees", headers=hr_hdr)
    assert res.status_code == 200
    assert len(res.json()) == 3
    assert all(e["company_id"] == "ORG-A" for e in res.json())

    # 4. Manager sees only their team members (themselves + EMP-E1, NOT EMP-E2 or EMP-B1)
    res = client.get("/api/v1/org/employees", headers=mgr_hdr)
    assert res.status_code == 200
    emp_ids = {e["employee_id"] for e in res.json()}
    assert emp_ids == {"EMP-M1", "EMP-E1"}
    assert "EMP-E2" not in emp_ids
    assert "EMP-B1" not in emp_ids

    # 5. Employee sees only themselves
    res = client.get("/api/v1/org/employees", headers=emp_hdr)
    assert res.status_code == 200
    emp_ids = {e["employee_id"] for e in res.json()}
    assert emp_ids == {"EMP-E1"}

    # 6. Cross-org gap analysis access is forbidden
    # Org Admin A trying to access Org B employee returns 403
    res = client.get("/api/v1/org/employees/EMP-B1/gaps/ROLE-B", headers=orga_hdr)
    assert res.status_code == 403
    assert "different organisation" in res.json()["detail"]

    # 7. Employee trying to view another employee's gaps returns 403
    res = client.get("/api/v1/org/employees/EMP-E2/gaps/ROLE-A", headers=emp_hdr)
    assert res.status_code == 403
    assert "only their own" in res.json()["detail"]

    # 8. Manager trying to view non-team member's gaps returns 403
    res = client.get("/api/v1/org/employees/EMP-E2/gaps/ROLE-A", headers=mgr_hdr)
    assert res.status_code == 403
    assert "only their team members" in res.json()["detail"]
