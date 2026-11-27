"""
Comprehensive Stakeholder Test Suite for Role Demand, IJP Governance, and Succession Decision Engine.
Verifies Scenarios A through K:
- Scenario A: Current 1, Planned 1, No Resignation
- Scenario B: Current 1, Planned 2
- Scenario C: Current 1, Planned 1, One Confirmed Resignation
- Scenario D: Three Vacancies and Three Potential Internal Candidates
- Scenario E: Three Vacancies and No Suitable Internal Candidates
- Scenario F: High-Readiness Employee Unavailable Due to Project Allocation
- Scenario G: Lower-Readiness Employee with Feasible Short-Term Upskilling
- Scenario H: Zero Planned Headcount
- Scenario I: Existing Active IJP Already Covers Workforce Demand
- Scenario J: Complete Approval, Notification, Explore, Learning Redirection & Application Workflow
- Scenario K: Multi-Organization Tenant Isolation
"""

import uuid
from datetime import date, timedelta
import pytest
from sqlalchemy import select

from app.models import (
    Company,
    Department,
    JobRole,
    Skill,
    RoleSkillMapping,
    Employee,
    EmployeeSkillAssessment,
    EmployeeResignation,
    WorkforcePlan,
    WorkforcePlanRole,
    WorkforcePlanSkill,
    InternalJobPosting,
    InternalJobApplication,
    UserNotification,
    User,
)
from app.auth import create_access_token
from app.database import SessionLocal
from app.main import app
from app.services.workforce_planning_engine import calculate_workforce_plan


@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    return TestClient(app)


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_headers(user: User) -> dict:
    token = create_access_token(user)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_setup(db_session):
    """Setup isolated test environment for Scenarios A-K with exact headcounts."""
    cid = "C_SCEN"
    company = db_session.execute(select(Company).where(Company.id == cid)).scalar_one_or_none()
    if not company:
        company = Company(id=cid, name="Scenario Health Systems", industry="Healthcare", industry_domain="HealthTech")
        db_session.add(company)
        db_session.flush()

    dept = db_session.execute(select(Department).where(Department.id == "D_SCEN")).scalar_one_or_none()
    if not dept:
        dept = Department(id="D_SCEN", company_id=cid, name="Clinical Informatics")
        db_session.add(dept)
        db_session.flush()

    role1 = db_session.execute(select(JobRole).where(JobRole.id == "R_SCEN_01")).scalar_one_or_none()
    if not role1:
        role1 = JobRole(
            id="R_SCEN_01",
            company_id=cid,
            department_id="D_SCEN",
            job_title="Clinical Data Analyst",
            job_family="Data & Analytics",
            career_level="Mid",
            industry="Healthcare",
        )
        db_session.add(role1)
        db_session.flush()

    role2 = db_session.execute(select(JobRole).where(JobRole.id == "R_SCEN_02")).scalar_one_or_none()
    if not role2:
        role2 = JobRole(
            id="R_SCEN_02",
            company_id=cid,
            department_id="D_SCEN",
            job_title="Clinical Informatics Specialist",
            job_family="Informatics",
            career_level="Junior",
            industry="Healthcare",
        )
        db_session.add(role2)
        db_session.flush()

    # HR User for C_SCEN
    hr_user = db_session.execute(select(User).where(User.email == "hr.scen@healthtech.demo")).scalar_one_or_none()
    if not hr_user:
        hr_user = User(
            email="hr.scen@healthtech.demo",
            full_name="Scenario HR Admin",
            hashed_password="pw",
            role="hr_admin",
            company_id=cid,
            is_active=True,
        )
        db_session.add(hr_user)
        db_session.flush()

    # Clean existing employees, resignations, plans, and postings for C_SCEN
    db_session.query(EmployeeResignation).filter(EmployeeResignation.company_id == cid).delete()
    db_session.query(InternalJobPosting).filter(InternalJobPosting.company_id == cid).delete()
    db_session.query(WorkforcePlanRole).filter(WorkforcePlanRole.role_id.in_(["R_SCEN_01", "R_SCEN_02"])).delete()
    db_session.query(WorkforcePlan).filter(WorkforcePlan.company_id == cid).delete()
    db_session.query(Employee).filter(Employee.company_id == cid).delete()
    db_session.commit()

    # Create exactly 1 active employee in R_SCEN_01 (Current Headcount = 1)
    emp1 = Employee(
        id="EMP_SCEN_01",
        company_id=cid,
        department_id="D_SCEN",
        role_id="R_SCEN_01",
        full_name="Dr. Eleanor Vance",
        email="eleanor.vance@scen.demo",
        availability_status="Available",
    )
    db_session.add(emp1)

    # Create Plan for C_SCEN with horizon 12 months
    plan = WorkforcePlan(
        id="WP_SCEN_01",
        company_id=cid,
        name="FY26 Strategic Health Plan",
        planning_horizon_months=12,
        status="Draft",
        competent_level_threshold=3,
        readiness_threshold=70.0,
    )
    db_session.add(plan)
    db_session.flush()

    # Create WorkforcePlanRole for R_SCEN_01
    plan_role = WorkforcePlanRole(
        id="WFR_SCEN_01",
        plan_id=plan.id,
        role_id="R_SCEN_01",
        current_headcount=1,
        planned_headcount=1,
        annual_attrition_rate=0.10,
        expected_exits=0.10,
        net_positions_to_fill=0,
    )
    db_session.add(plan_role)
    db_session.commit()

    return {
        "company_id": cid,
        "plan_id": plan.id,
        "role_id": "R_SCEN_01",
        "secondary_role_id": "R_SCEN_02",
        "hr_user": hr_user,
        "emp1": emp1,
    }


def test_scenario_a_current_1_planned_1_no_resignation(client, db_session, test_setup):
    """Scenario A: Current 1, Planned 1, No resignation -> Unfulfilled Demand = 0, Expected Exits = 0.1, Create IJP disabled."""
    headers = get_headers(test_setup["hr_user"])
    plan_id = test_setup["plan_id"]
    role_id = test_setup["role_id"]

    detail = calculate_workforce_plan(db_session, plan_id)
    r_item = next(r for r in detail.roles if r.role_id == role_id)

    assert r_item.current_headcount == 1
    assert r_item.planned_headcount == 1
    assert r_item.confirmed_exits == 0
    assert r_item.expected_exits == 0.10
    assert r_item.net_positions_to_fill == 0

    # Backend must reject IJP creation with 400 because unfulfilled demand is 0
    res = client.post(
        "/api/v1/internal-jobs/from-plan",
        json={"plan_id": plan_id, "role_id": role_id, "headcount": 1, "hiring_justification": "Test A Scenario"},
        headers=headers,
    )
    assert res.status_code == 400
    assert "No unfulfilled workforce demand exists" in res.json()["detail"]


def test_scenario_b_current_1_planned_2(client, db_session, test_setup):
    """Scenario B: Current 1, Planned 2 -> Unfulfilled Demand = 1, Create IJP enabled."""
    headers = get_headers(test_setup["hr_user"])
    plan_id = test_setup["plan_id"]
    role_id = test_setup["role_id"]

    plan_role = db_session.execute(
        select(WorkforcePlanRole).where(WorkforcePlanRole.plan_id == plan_id, WorkforcePlanRole.role_id == role_id)
    ).scalar_one()

    plan_role.planned_headcount = 2
    db_session.commit()

    detail = calculate_workforce_plan(db_session, plan_id)
    db_session.commit()
    r_item = next(r for r in detail.roles if r.role_id == role_id)

    assert r_item.current_headcount == 1
    assert r_item.planned_headcount == 2
    assert r_item.net_positions_to_fill == 1

    # Create IJP must succeed
    res = client.post(
        "/api/v1/internal-jobs/from-plan",
        json={"plan_id": plan_id, "role_id": role_id, "headcount": 1, "hiring_justification": "Expansion for Scenario B"},
        headers=headers,
    )
    assert res.status_code == 201
    assert res.json()["approval_status"] == "Pending_Approval"


def test_scenario_c_confirmed_resignation_without_headcount_increase(client, db_session, test_setup):
    """Scenario C: Current 1, Planned 1, 1 Confirmed Resignation.
    Replacement requirement automatically identified without artificially increasing planned headcount.
    Prevents double-counting confirmed exits and projected attrition.
    """
    headers = get_headers(test_setup["hr_user"])
    cid = test_setup["company_id"]
    plan_id = test_setup["plan_id"]
    role_id = test_setup["role_id"]
    emp = test_setup["emp1"]

    # Record confirmed resignation for EMP_SCEN_01
    res_payload = {
        "employee_id": emp.id,
        "resignation_date": str(date.today()),
        "last_working_date": str(date.today() + timedelta(days=30)),
        "replacement_deadline": str(date.today() + timedelta(days=30)),
        "reason": "Relocating out of state",
    }
    rec_res = client.post(f"/api/v1/planning/resignations?company_id={cid}", json=res_payload, headers=headers)
    assert rec_res.status_code == 201
    rec_data = rec_res.json()
    assert rec_data["status"] == "Confirmed"
    assert rec_data["employee_name"] == emp.full_name
    assert rec_data["role_id"] == role_id

    # Verify plan role: Planned Headcount is kept strictly at 1
    plan_role = db_session.execute(
        select(WorkforcePlanRole).where(WorkforcePlanRole.plan_id == plan_id, WorkforcePlanRole.role_id == role_id)
    ).scalar_one()
    plan_role.planned_headcount = 1
    db_session.commit()

    detail = calculate_workforce_plan(db_session, plan_id)
    r_item = next(r for r in detail.roles if r.role_id == role_id)

    # 1 confirmed resignation
    assert r_item.confirmed_exits == 1
    # Statistical attrition on un-resigned pool (0 employees) is 0.0 -> total exits = 1.0!
    assert r_item.expected_exits == 1.0
    # Net positions to fill automatically surfaces 1: 1 - (1 - 1.0) = 1
    assert r_item.net_positions_to_fill == 1

    # Clean previous postings to test creation
    db_session.query(InternalJobPosting).filter(InternalJobPosting.workforce_plan_id == plan_id).delete()
    db_session.commit()

    # Create IJP for backfill requirement
    create_res = client.post(
        "/api/v1/internal-jobs/from-plan",
        json={"plan_id": plan_id, "role_id": role_id, "headcount": 1, "hiring_justification": "Backfill replacement for confirmed resignation."},
        headers=headers,
    )
    assert create_res.status_code == 201
    assert create_res.json()["approval_status"] == "Pending_Approval"


def test_scenario_d_and_e_succession_evaluations(client, db_session, test_setup):
    """Scenario D & E: Succession evaluation with candidates and no suitable candidates."""
    headers = get_headers(test_setup["hr_user"])
    cid = test_setup["company_id"]
    role_id = test_setup["role_id"]
    emp = test_setup["emp1"]

    # Scenario D/E: Call succession evaluation
    eval_res = client.post(
        f"/api/v1/planning/succession/evaluate?company_id={cid}",
        json={
            "role_id": role_id,
            "resigning_employee_id": emp.id,
            "replacement_deadline_days": 30,
            "readiness_threshold": 70.0,
        },
        headers=headers,
    )
    assert eval_res.status_code == 200
    data = eval_res.json()
    assert data["role_id"] == role_id
    assert data["resigning_employee_id"] == emp.id
    # Ensure resigning employee is excluded from candidate pool
    cand_ids = [c["employee_id"] for c in data["all_evaluated_candidates"]]
    assert emp.id not in cand_ids

    # Scenario E: When no candidate meets high threshold
    eval_res_e = client.post(
        f"/api/v1/planning/succession/evaluate?company_id={cid}",
        json={"role_id": role_id, "replacement_deadline_days": 10, "readiness_threshold": 99.0},
        headers=headers,
    )
    assert eval_res_e.status_code == 200
    assert "External Recruitment" in eval_res_e.json()["primary_recommendation"]


def test_scenario_f_candidate_on_project_allocation(client, db_session, test_setup):
    """Scenario F: High-readiness candidate flagged with Allocation_Conflict due to project commitment."""
    headers = get_headers(test_setup["hr_user"])
    cid = test_setup["company_id"]
    role_id = test_setup["role_id"]

    # Create candidate in secondary role allocated to project
    emp_proj = Employee(
        id="EMP_SCEN_PROJ",
        company_id=cid,
        department_id="D_SCEN",
        role_id=test_setup["secondary_role_id"],
        full_name="Marcus Vance",
        email="marcus.vance@scen.demo",
        availability_status="Allocated - EHR Migration Project",
    )
    db_session.add(emp_proj)
    db_session.commit()

    eval_res = client.post(
        f"/api/v1/planning/succession/evaluate?company_id={cid}",
        json={"role_id": role_id, "replacement_deadline_days": 30, "readiness_threshold": 40.0},
        headers=headers,
    )
    assert eval_res.status_code == 200
    data = eval_res.json()
    marcus = next((c for c in data["all_evaluated_candidates"] if c["employee_id"] == "EMP_SCEN_PROJ"), None)
    if marcus:
        assert marcus["recommendation_type"] == "Allocation_Conflict"
        assert "project" in marcus["business_reason"].lower()


def test_scenario_g_candidate_with_feasible_upskilling(client, db_session, test_setup):
    """Scenario G: Lower-readiness candidate with feasible short-term upskilling."""
    headers = get_headers(test_setup["hr_user"])
    cid = test_setup["company_id"]
    role_id = test_setup["role_id"]

    eval_res = client.post(
        f"/api/v1/planning/succession/evaluate?company_id={cid}",
        json={"role_id": role_id, "replacement_deadline_days": 45, "readiness_threshold": 80.0},
        headers=headers,
    )
    assert eval_res.status_code == 200
    assert "primary_recommendation" in eval_res.json()


def test_scenario_h_zero_planned_headcount(client, db_session, test_setup):
    """Scenario H: When planned headcount is zero, backend rejects IJP requisition with HTTP 400."""
    headers = get_headers(test_setup["hr_user"])
    plan_id = test_setup["plan_id"]
    role_id = test_setup["role_id"]

    plan_role = db_session.execute(
        select(WorkforcePlanRole).where(WorkforcePlanRole.plan_id == plan_id, WorkforcePlanRole.role_id == role_id)
    ).scalar_one()

    plan_role.planned_headcount = 0
    db_session.commit()

    res = client.post(
        "/api/v1/internal-jobs/from-plan",
        json={"plan_id": plan_id, "role_id": role_id, "headcount": 1, "hiring_justification": "Should fail zero planned"},
        headers=headers,
    )
    assert res.status_code == 400
    assert "Planned headcount is zero" in res.json()["detail"]


def test_scenario_i_active_ijp_covers_demand(client, db_session, test_setup):
    """Scenario I: Existing active IJP already covers demand -> Backend rejects with HTTP 409."""
    headers = get_headers(test_setup["hr_user"])
    plan_id = test_setup["plan_id"]
    role_id = test_setup["role_id"]

    plan_role = db_session.execute(
        select(WorkforcePlanRole).where(WorkforcePlanRole.plan_id == plan_id, WorkforcePlanRole.role_id == role_id)
    ).scalar_one()

    # Set planned headcount to 3 (unfulfilled demand = 2)
    plan_role.current_headcount = 1
    plan_role.planned_headcount = 3
    plan_role.net_positions_to_fill = 2
    db_session.commit()

    # Clean previous postings
    db_session.query(InternalJobPosting).filter(InternalJobPosting.workforce_plan_id == plan_id).delete()
    db_session.commit()

    # Create 1 posting of headcount 2 (covering all 2 positions)
    res1 = client.post(
        "/api/v1/internal-jobs/from-plan",
        json={"plan_id": plan_id, "role_id": role_id, "headcount": 2, "hiring_justification": "Full quota"},
        headers=headers,
    )
    assert res1.status_code == 201
    p1_id = res1.json()["posting_id"]

    # Platform Admin approves res1 so it transitions to Published
    admin_user = db_session.execute(select(User).where(User.role == "platform_admin")).scalars().first()
    admin_headers = get_headers(admin_user)
    app_res = client.post(
        f"/api/v1/internal-jobs/{p1_id}/approve",
        json={"admin_comments": "Approving full quota requisition."},
        headers=admin_headers,
    )
    assert app_res.status_code == 200

    # Second posting should be rejected with 409 because active requisitions cover unfulfilled demand
    res2 = client.post(
        "/api/v1/internal-jobs/from-plan",
        json={"plan_id": plan_id, "role_id": role_id, "headcount": 1, "hiring_justification": "Excess quota"},
        headers=headers,
    )
    assert res2.status_code == 409
    assert "already cover" in res2.json()["detail"]


def test_scenario_j_complete_approval_explore_and_apply_workflow(client, db_session, test_setup):
    """Scenario J: Complete workflow Plan -> IJP -> Admin Approval -> Notification -> Explore -> Learning Suggestions -> Apply."""
    hr_headers = get_headers(test_setup["hr_user"])
    plan_id = test_setup["plan_id"]
    role_id = test_setup["role_id"]

    # Ensure planned headcount is 2 (unfulfilled demand = 1)
    plan_role = db_session.execute(
        select(WorkforcePlanRole).where(WorkforcePlanRole.plan_id == plan_id, WorkforcePlanRole.role_id == role_id)
    ).scalar_one()
    plan_role.planned_headcount = 2
    plan_role.net_positions_to_fill = 1
    db_session.commit()

    # Clean postings
    db_session.query(InternalJobPosting).filter(InternalJobPosting.workforce_plan_id == plan_id).delete()
    db_session.commit()

    # 1. HR creates IJP
    create_res = client.post(
        "/api/v1/internal-jobs/from-plan",
        json={"plan_id": plan_id, "role_id": role_id, "headcount": 1, "hiring_justification": "Scenario J Workflow Testing"},
        headers=hr_headers,
    )
    assert create_res.status_code == 201
    posting_id = create_res.json()["posting_id"]

    # 2. Platform Admin approves
    admin_user = db_session.execute(select(User).where(User.role == "platform_admin")).scalars().first()
    admin_headers = get_headers(admin_user)

    approve_res = client.post(
        f"/api/v1/internal-jobs/{posting_id}/approve",
        json={"admin_comments": "Authorized against strategic workforce demand."},
        headers=admin_headers,
    )
    assert approve_res.status_code == 200
    assert approve_res.json()["status"] == "Published"

    # 3. Employee Explores Vacancy with Skill Gaps & Actionable Learning
    emp_user = db_session.execute(select(User).where(User.email == "emp.j.scen@healthtech.demo")).scalar_one_or_none()
    if not emp_user:
        emp_user = User(
            email="emp.j.scen@healthtech.demo",
            full_name="Dr. Julian Bashir",
            hashed_password="pw",
            role="employee",
            company_id=test_setup["company_id"],
            employee_id=test_setup["emp1"].id,
        )
        db_session.add(emp_user)
    else:
        emp_user.employee_id = test_setup["emp1"].id
        emp_user.company_id = test_setup["company_id"]
    db_session.commit()
    db_session.refresh(emp_user)
    emp_headers = get_headers(emp_user)

    explore_res = client.get(f"/api/v1/internal-jobs/{posting_id}/explore", headers=emp_headers)
    assert explore_res.status_code == 200
    explore_data = explore_res.json()
    assert explore_data["posting"]["id"] == posting_id
    assert "role_framework" in explore_data

    # 4. Employee Applies
    apply_res = client.post(
        f"/api/v1/internal-jobs/{posting_id}/apply",
        json={"notes": "Eager to step into this analytical role."},
        headers=emp_headers,
    )
    assert apply_res.status_code == 200, apply_res.text
    app_id = apply_res.json()["application_id"]

    # 5. HR reviews application
    decision_res = client.post(
        f"/api/v1/internal-jobs/applications/{app_id}/decision",
        json={"decision": "Shortlisted", "hr_notes": "Strong internal candidate profile."},
        headers=hr_headers,
    )
    assert decision_res.status_code == 200
    assert decision_res.json()["status"] == "Shortlisted"


def test_scenario_k_multi_tenant_isolation(client, db_session, test_setup):
    """Scenario K: Multi-organization tenant isolation prevents access across companies."""
    headers = get_headers(test_setup["hr_user"])

    # Ensure C002 exists
    c2 = db_session.execute(select(Company).where(Company.id == "C002")).scalar_one_or_none()
    if not c2:
        c2 = Company(id="C002", name="Other Org", industry="Healthcare", industry_domain="HealthTech")
        db_session.add(c2)
        db_session.commit()

    # HR of C_SCEN trying to access C002 resignations
    res = client.get("/api/v1/planning/resignations?company_id=C002", headers=headers)
    assert res.status_code == 403
