"""
Role Skill Framework - Intelligent Workforce Allocation Test Suite
Covers Acceptance Scenarios 1 through 11:
1. Ten employees across five departments with a target of twenty.
2. High development growth priority.
3. Sales expansion priority.
4. Department with no growth requirement.
5. Confirmed resignation during the planning horizon.
6. Insufficient business requirements.
7. Conflicting budget and headcount constraints.
8. Internal mobility that creates a shortage in the source department.
9. HR modifies and accepts recommended allocations.
10. Accepted allocation generates valid role demand and Create IJP availability.
11. Multi-organization tenant isolation.
"""

from datetime import date, timedelta
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.database import SessionLocal
from app.models import (
    Company,
    Department,
    Employee,
    EmployeeResignation,
    EmployeeSkillAssessment,
    JobRole,
    RoleSkillMapping,
    Skill,
    User,
    WorkforcePlan,
    WorkforcePlanRole,
)
from app.auth import create_access_token, hash_password
from app.services.workforce_planning_engine import create_workforce_plan
from app.schemas import WorkforcePlanCreate


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_allocation_test_data(db_session):
    """Seed C_ALLOC with 10 employees across 5 departments, 1 confirmed resignation, skills & mappings."""
    # 1. Company
    comp = db_session.query(Company).filter_by(id="C_ALLOC").first()
    if not comp:
        comp = Company(
            id="C_ALLOC",
            name="Apex Global Technologies",
            industry="Technology",
            industry_domain="Technology",
        )
        db_session.add(comp)
        db_session.flush()

    # Company B for isolation test
    comp_b = db_session.query(Company).filter_by(id="C_ISOLATED").first()
    if not comp_b:
        comp_b = Company(
            id="C_ISOLATED",
            name="Isolated Corp",
            industry="Finance",
            industry_domain="Finance",
        )
        db_session.add(comp_b)
        db_session.flush()

    # 2. Users
    hr_user = db_session.query(User).filter_by(email="hr@apexglobal.demo").first()
    if not hr_user:
        hr_user = User(
            email="hr@apexglobal.demo",
            full_name="Apex HR Director",
            hashed_password=hash_password("demo1234"),
            role="hr_admin",
            company_id="C_ALLOC",
            is_active=True,
        )
        db_session.add(hr_user)

    hr_user_b = db_session.query(User).filter_by(email="hr@isolated.demo").first()
    if not hr_user_b:
        hr_user_b = User(
            email="hr@isolated.demo",
            full_name="Isolated HR Director",
            hashed_password=hash_password("demo1234"),
            role="hr_admin",
            company_id="C_ISOLATED",
            is_active=True,
        )
        db_session.add(hr_user_b)
    db_session.flush()

    # 3. Five Departments in C_ALLOC
    dept_defs = [
        ("D_ENG", "Engineering"),
        ("D_SALES", "Sales & BD"),
        ("D_PROD", "Product & Design"),
        ("D_OPS", "Operations"),
        ("D_HR", "Human Resources"),
    ]
    for did, dname in dept_defs:
        d = db_session.query(Department).filter_by(id=did).first()
        if not d:
            d = Department(id=did, company_id="C_ALLOC", name=dname)
            db_session.add(d)
    db_session.flush()

    # 4. Ten Roles (2 per department)
    role_defs = [
        ("R_ENG_SR", "Senior Backend Engineer", "D_ENG", "Software Engineering", "Senior"),
        ("R_ENG_QA", "QA Automation Engineer", "D_ENG", "Software Engineering", "Mid"),
        ("R_SALES_AE", "Enterprise Account Executive", "D_SALES", "Sales", "Senior"),
        ("R_SALES_BDR", "Business Development Rep", "D_SALES", "Sales", "Associate"),
        ("R_PROD_MGR", "Product Manager", "D_PROD", "Product", "Mid"),
        ("R_PROD_UI", "Product Designer", "D_PROD", "Design", "Mid"),
        ("R_OPS_LEAD", "Operations Lead", "D_OPS", "Operations", "Senior"),
        ("R_OPS_SPEC", "Logistics Specialist", "D_OPS", "Operations", "Associate"),
        ("R_HR_BP", "HR Business Partner", "D_HR", "People", "Mid"),
        ("R_HR_REC", "Talent Acquisition Specialist", "D_HR", "People", "Associate"),
    ]
    for rid, rtitle, did, fam, lvl in role_defs:
        r = db_session.query(JobRole).filter_by(id=rid).first()
        if not r:
            r = JobRole(
                id=rid,
                company_id="C_ALLOC",
                department_id=did,
                job_title=rtitle,
                job_family=fam,
                career_level=lvl,
                industry="Technology",
            )
            db_session.add(r)
    db_session.flush()

    # 5. Exactly 10 Employees (2 per department)
    emp_defs = [
        ("EMP_ENG_1", "Alex Mercer", "R_ENG_SR", "D_ENG"),
        ("EMP_ENG_2", "Devon Vance", "R_ENG_QA", "D_ENG"),
        ("EMP_SALES_1", "Sophia Brooks", "R_SALES_AE", "D_SALES"),
        ("EMP_SALES_2", "Marcus Green", "R_SALES_BDR", "D_SALES"),
        ("EMP_PROD_1", "Elena Rostova", "R_PROD_MGR", "D_PROD"),
        ("EMP_PROD_2", "Liam Chen", "R_PROD_UI", "D_PROD"),
        ("EMP_OPS_1", "Chloe Bennett", "R_OPS_LEAD", "D_OPS"),
        ("EMP_OPS_2", "Noah Patel", "R_OPS_SPEC", "D_OPS"),
        ("EMP_HR_1", "Grace Hopper", "R_HR_BP", "D_HR"),
        ("EMP_HR_2", "Zane Miller", "R_HR_REC", "D_HR"),
    ]
    for eid, name, rid, did in emp_defs:
        e = db_session.query(Employee).filter_by(id=eid).first()
        if not e:
            e = Employee(
                id=eid,
                company_id="C_ALLOC",
                full_name=name,
                email=f"{eid.lower()}@apexglobal.demo",
                role_id=rid,
                department_id=did,
                availability_status="Available",
            )
            db_session.add(e)
    db_session.flush()

    # 6. Confirmed Resignation for Scenario 5: Noah Patel in Operations
    res = db_session.query(EmployeeResignation).filter_by(employee_id="EMP_OPS_2").first()
    if not res:
        res = EmployeeResignation(
            resignation_uid="RES-ALLOC-OPS-01",
            company_id="C_ALLOC",
            employee_id="EMP_OPS_2",
            role_id="R_OPS_SPEC",
            department_id="D_OPS",
            resignation_date=date.today(),
            last_working_date=date.today() + timedelta(days=30),
            replacement_deadline=date.today() + timedelta(days=30),
            status="Confirmed",
            reason="Career relocation notice",
        )
        db_session.add(res)
        e_ops2 = db_session.query(Employee).filter_by(id="EMP_OPS_2").first()
        if e_ops2:
            e_ops2.availability_status = "Notice Period - Resigned"
    db_session.flush()

    # 7. Skills & Mappings
    skill_data = [
        ("SK_PY", "Python & FastApi", "Technical", "Python backend service development", "Hard"),
        ("SK_CLOUD", "Cloud Architecture (AWS/GCP)", "Technical", "Cloud infrastructure and deployment", "Hard"),
        ("SK_QA", "Automated Integration Testing", "Technical", "Automated testing and QA pipelines", "Hard"),
        ("SK_SALES_B2B", "Enterprise B2B Deal Closing", "Business", "Closing enterprise software deals", "Hard"),
        ("SK_PROD_ROADMAP", "Strategic Product Roadmapping", "Product", "Product vision and feature roadmap", "Hard"),
        ("SK_LOGISTICS", "Supply Chain & Logistics Workflow", "Operations", "Supply chain and workflow management", "Hard"),
        ("SK_TALENT", "Technical Talent Acquisition", "People", "Sourcing and recruiting engineers", "Hard"),
    ]
    for sid, sname, cat, sdef, stype in skill_data:
        s = db_session.query(Skill).filter_by(id=sid).first()
        if not s:
            s = Skill(id=sid, name=sname, category=cat, category_slug="technical_methods", definition=sdef, skill_type=stype)
            db_session.add(s)
    db_session.flush()

    mapping_data = [
        ("R_ENG_SR", "SK_PY", 4, "Mandatory", "Critical"),
        ("R_ENG_SR", "SK_CLOUD", 3, "Mandatory", "High"),
        ("R_ENG_QA", "SK_QA", 3, "Mandatory", "High"),
        ("R_SALES_AE", "SK_SALES_B2B", 4, "Mandatory", "Critical"),
        ("R_PROD_MGR", "SK_PROD_ROADMAP", 4, "Mandatory", "Critical"),
        ("R_OPS_SPEC", "SK_LOGISTICS", 3, "Mandatory", "High"),
        ("R_HR_REC", "SK_TALENT", 3, "Mandatory", "High"),
    ]
    for rid, sid, lvl, req_t, imp in mapping_data:
        r = db_session.query(JobRole).filter_by(id=rid).first()
        m = db_session.query(RoleSkillMapping).filter_by(role_id=rid, skill_id=sid).first()
        if not m:
            m = RoleSkillMapping(
                pixel_id=f"PX-{rid}-{sid}",
                company_id="C_ALLOC",
                department_id=r.department_id,
                industry="Technology",
                role_id=rid,
                skill_id=sid,
                required_level=lvl,
                requirement_type=req_t,
                importance=imp,
                skill_trend="Current",
                demand_direction="Increasing",
                observation_period="2025-11 to 2026-10",
                trend_rationale="Strategic baseline requirement",
                confidence_score=0.85,
                lifecycle_status="Active",
                approval_status="Published",
            )
            db_session.add(m)
    db_session.flush()

    # 8. Employee Assessments (emp_ops_1 has Product Roadmapping skill to test internal mobility)
    assessments = [
        ("EMP_ENG_1", "SK_PY", 4, "Validated"),
        ("EMP_ENG_1", "SK_CLOUD", 3, "Validated"),
        ("EMP_ENG_2", "SK_QA", 3, "Validated"),
        ("EMP_ENG_2", "SK_PROD_ROADMAP", 3, "Validated"),
        ("EMP_SALES_1", "SK_SALES_B2B", 4, "Validated"),
        ("EMP_PROD_1", "SK_PROD_ROADMAP", 4, "Validated"),
        ("EMP_OPS_1", "SK_LOGISTICS", 4, "Validated"),
        ("EMP_OPS_1", "SK_PROD_ROADMAP", 3, "Validated"),
    ]
    for eid, sid, lvl, prov in assessments:
        a = db_session.query(EmployeeSkillAssessment).filter_by(employee_id=eid, skill_id=sid).first()
        if not a:
            a = EmployeeSkillAssessment(
                assessment_uid=f"ASM-{eid}-{sid}",
                company_id="C_ALLOC",
                employee_id=eid,
                skill_id=sid,
                assessed_level=lvl,
                provenance=prov,
                assessed_on=date.today(),
                source_system="Manual Assessment",
            )
            db_session.add(a)
    db_session.flush()

    # 9. Draft Workforce Plan
    plan = db_session.query(WorkforcePlan).filter_by(company_id="C_ALLOC", status="Draft").first()
    if not plan:
        payload = WorkforcePlanCreate(
            name="FY2027 Strategic Capacity Plan",
            planning_horizon_months=12,
            notes="Baseline 10 employees across 5 departments",
        )
        create_workforce_plan(db_session, "C_ALLOC", payload)

    db_session.commit()


def get_hr_token(db_session, company_id="C_ALLOC"):
    email = "hr@apexglobal.demo" if company_id == "C_ALLOC" else "hr@isolated.demo"
    user = db_session.execute(select(User).where(User.email == email)).scalar_one()
    return create_access_token(user)


# ============================================================================
# Acceptance Scenario Tests (1 through 11)
# ============================================================================

def test_scenario_1_ten_employees_target_twenty(client, db_session):
    """Scenario 1: 10 employees across 5 departments with a target of 20."""
    token = get_hr_token(db_session)
    res = client.post(
        "/api/v1/planning/allocation/recommend?company_id=C_ALLOC",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "target_headcount": 20,
            "planning_horizon_months": 12,
            "business_objectives": ["Scale SaaS platform", "Double revenue"],
            "department_priorities": {
                "D_ENG": "High",
                "D_SALES": "High",
                "D_PROD": "Medium",
                "D_OPS": "None",
                "D_HR": "Low",
            },
            "upcoming_projects": [
                {"name": "Core Platform Migration", "department_id": "D_ENG", "required_headcount": 2}
            ],
        },
    )
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["status"] == "OPTIMAL"
    assert data["current_headcount"] == 10
    assert data["target_headcount"] == 20
    assert data["net_additional_headcount"] == 10

    # Total recommended planned headcount across all departments must reconcile to 20
    total_dept_target = sum(d["recommended_planned_headcount"] for d in data["department_allocations"])
    assert total_dept_target == 20, f"Expected 20, got {total_dept_target}"


def test_scenario_2_high_development_growth_priority(client, db_session):
    """Scenario 2: High development growth priority allocates maximum share to Engineering."""
    token = get_hr_token(db_session)
    res = client.post(
        "/api/v1/planning/allocation/recommend?company_id=C_ALLOC",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "target_headcount": 20,
            "planning_horizon_months": 12,
            "business_objectives": ["Heavy Engineering R&D Focus"],
            "department_priorities": {
                "D_ENG": "High",
                "D_SALES": "Medium",
                "D_PROD": "Low",
                "D_OPS": "None",
                "D_HR": "None",
            },
            "upcoming_projects": [
                {"name": "Distributed Analytics Platform", "department_id": "D_ENG", "required_headcount": 2}
            ],
        },
    )
    assert res.status_code == 200
    data = res.json()
    eng_alloc = next(d for d in data["department_allocations"] if d["department_id"] == "D_ENG")
    # Engineering had 2, should receive +4 to +6 net growth
    assert eng_alloc["net_growth"] >= 4
    assert eng_alloc["recommended_planned_headcount"] >= 6
    assert "High" in eng_alloc["growth_priority"]


def test_scenario_3_sales_expansion_priority(client, db_session):
    """Scenario 3: Sales expansion priority gives Sales significant growth allocation."""
    token = get_hr_token(db_session)
    res = client.post(
        "/api/v1/planning/allocation/recommend?company_id=C_ALLOC",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "target_headcount": 20,
            "planning_horizon_months": 12,
            "business_objectives": ["Aggressive Go-to-Market Expansion"],
            "department_priorities": {
                "D_ENG": "Low",
                "D_SALES": "High",
                "D_PROD": "Low",
                "D_OPS": "None",
                "D_HR": "None",
            },
            "upcoming_projects": [
                {"name": "North America B2B Sales Push", "department_id": "D_SALES", "required_headcount": 3}
            ],
        },
    )
    assert res.status_code == 200
    data = res.json()
    sales_alloc = next(d for d in data["department_allocations"] if d["department_id"] == "D_SALES")
    assert sales_alloc["net_growth"] >= 4
    assert sales_alloc["recommended_planned_headcount"] >= 6


def test_scenario_4_department_with_no_growth_requirement(client, db_session):
    """Scenario 4: Department with no growth requirement stays at baseline headcount."""
    token = get_hr_token(db_session)
    res = client.post(
        "/api/v1/planning/allocation/recommend?company_id=C_ALLOC",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "target_headcount": 20,
            "planning_horizon_months": 12,
            "business_objectives": ["Targeted Expansion"],
            "department_priorities": {
                "D_ENG": "High",
                "D_SALES": "High",
                "D_PROD": "Medium",
                "D_OPS": "None",  # Zero growth
                "D_HR": "None",   # Zero growth
            },
        },
    )
    assert res.status_code == 200
    data = res.json()
    ops_alloc = next(d for d in data["department_allocations"] if d["department_id"] == "D_OPS")
    # Current is 2, planned must remain 2 (net growth 0)
    assert ops_alloc["recommended_planned_headcount"] == 2
    assert ops_alloc["net_growth"] == 0
    assert "Zero growth" in ops_alloc["business_rationale"] or "None" in ops_alloc["growth_priority"]


def test_scenario_5_confirmed_resignation_during_planning_horizon(client, db_session):
    """Scenario 5: Confirmed resignation in Operations automatically surfaces replacement demand."""
    token = get_hr_token(db_session)
    res = client.post(
        "/api/v1/planning/allocation/recommend?company_id=C_ALLOC",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "target_headcount": 20,
            "planning_horizon_months": 12,
            "business_objectives": ["Standard Allocation"],
            "department_priorities": {"D_ENG": "High", "D_SALES": "High", "D_OPS": "None"},
        },
    )
    assert res.status_code == 200
    data = res.json()
    ops_alloc = next(d for d in data["department_allocations"] if d["department_id"] == "D_OPS")
    assert ops_alloc["confirmed_exits"] == 1
    assert ops_alloc["replacement_requirement"] >= 1
    assert ops_alloc["total_positions_to_fill"] >= 1  # 0 growth + 1 replacement = 1 position to fill


def test_scenario_6_insufficient_business_requirements(client, db_session):
    """Scenario 6: Insufficient business requirements returns understandable state without arbitrary numbers."""
    token = get_hr_token(db_session)
    # Case A: target headcount <= 0
    res_zero = client.post(
        "/api/v1/planning/allocation/recommend?company_id=C_ALLOC",
        headers={"Authorization": f"Bearer {token}"},
        json={"target_headcount": 0},
    )
    assert res_zero.status_code == 200
    data_zero = res_zero.json()
    assert data_zero["status"] == "INSUFFICIENT_INFORMATION"
    assert "Insufficient information" in data_zero["summary_rationale"]

    # Case B: target provided but zero business objectives or priorities
    res_empty = client.post(
        "/api/v1/planning/allocation/recommend?company_id=C_ALLOC",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "target_headcount": 20,
            "business_objectives": [],
            "department_priorities": {},
            "upcoming_projects": [],
        },
    )
    assert res_empty.status_code == 200
    data_empty = res_empty.json()
    assert data_empty["status"] == "INSUFFICIENT_INFORMATION"
    assert len(data_empty["constraint_audit"]) >= 2


def test_scenario_7_conflicting_budget_and_headcount_constraints(client, db_session):
    """Scenario 7: Conflicting budget and headcount constraints surfaces constraint alert and max feasible headcount."""
    token = get_hr_token(db_session)
    res = client.post(
        "/api/v1/planning/allocation/recommend?company_id=C_ALLOC",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "target_headcount": 20,
            "planning_horizon_months": 12,
            "business_objectives": ["Aggressive Growth"],
            "department_priorities": {"D_ENG": "High", "D_SALES": "High"},
            "budget_constraint": 1200000.0,      # $1.2M budget
            "estimated_cost_per_head": 100000.0, # $100k per head -> 20 heads requires $2.0M
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "BUDGET_CONFLICT"
    assert any("BUDGET CONFLICT" in note for note in data["constraint_audit"])
    # Max feasible is 1200000 / 100000 = 12
    assert any("12" in note for note in data["constraint_audit"])


def test_scenario_8_internal_mobility_creates_shortage_in_source_dept(client, db_session):
    """Scenario 8: Internal mobility creates a shortage in source department (EMP_OPS_1 from Operations)."""
    token = get_hr_token(db_session)
    res = client.post(
        "/api/v1/planning/allocation/recommend?company_id=C_ALLOC",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "target_headcount": 20,
            "planning_horizon_months": 12,
            "business_objectives": ["Product Innovation"],
            "department_priorities": {"D_PROD": "High", "D_ENG": "High", "D_OPS": "None"},
            "upcoming_projects": [
                {"name": "New Product Suite", "department_id": "D_PROD", "required_headcount": 2}
            ],
            "department_constraints": {
                "D_OPS": {"min_headcount": 2}  # Operations must maintain at least 2 staff
            },
        },
    )
    assert res.status_code == 200
    data = res.json()
    # Check internal mobility list
    mob_list = data["internal_mobility_opportunities"]
    assert len(mob_list) > 0

    # Chloe Bennett (EMP_OPS_1) from Operations or Devon Vance (EMP_ENG_2) from Engineering
    ops_candidate = next((m for m in mob_list if m["source_department_id"] == "D_OPS"), None)
    if ops_candidate:
        assert ops_candidate["creates_source_shortage"] is True
        assert ops_candidate["source_shortage_warning"] is not None
        assert "SHORTAGE WARNING" in ops_candidate["source_shortage_warning"]
        assert "backfill" in ops_candidate["source_shortage_warning"].lower()


def test_scenario_9_hr_modifies_and_accepts_recommended_allocations(client, db_session):
    """Scenario 9: HR modifies and accepts recommended allocations into draft WorkforcePlan."""
    token = get_hr_token(db_session)
    plan = db_session.query(WorkforcePlan).filter_by(company_id="C_ALLOC", status="Draft").first()
    assert plan is not None

    # Modified role targets
    custom_role_targets = {
        "R_ENG_SR": 4,   # 1 current -> 4 planned (+3)
        "R_ENG_QA": 3,   # 1 current -> 3 planned (+2)
        "R_SALES_AE": 3, # 1 current -> 3 planned (+2)
        "R_OPS_SPEC": 2, # 1 current, 1 exit -> 2 planned (+1 net, 2 to fill)
    }

    res = client.post(
        "/api/v1/planning/allocation/accept",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "plan_id": plan.id,
            "role_headcounts": custom_role_targets,
            "notes": "Stakeholder modified strategic allocation acceptance",
        },
    )
    assert res.status_code == 200, res.text
    updated_plan = res.json()
    assert updated_plan["id"] == plan.id

    # Verify database updated
    db_session.expire_all()
    pr_eng = db_session.query(WorkforcePlanRole).filter_by(plan_id=plan.id, role_id="R_ENG_SR").first()
    assert pr_eng.planned_headcount == 4
    assert pr_eng.net_positions_to_fill >= 3


def test_scenario_10_accepted_allocation_generates_valid_ijp_availability(client, db_session):
    """Scenario 10: Accepted allocation enables Create IJP for roles with positive unfulfilled demand."""
    token = get_hr_token(db_session)
    # Clean up any existing requisitions for this test role to ensure isolation across runs
    from app.models import InternalJobPosting
    db_session.query(InternalJobPosting).filter_by(company_id="C_ALLOC", role_id="R_ENG_SR").delete()
    db_session.commit()

    plan = db_session.query(WorkforcePlan).filter_by(company_id="C_ALLOC", status="Draft").first()

    # R_ENG_SR now has planned 4, current 1, net_positions_to_fill >= 3
    pr_eng = db_session.query(WorkforcePlanRole).filter_by(plan_id=plan.id, role_id="R_ENG_SR").first()
    assert pr_eng.net_positions_to_fill > 0

    # Create IJP from this unfulfilled demand
    ijp_res = client.post(
        "/api/v1/internal-jobs/from-plan",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "role_id": "R_ENG_SR",
            "plan_id": plan.id,
            "headcount": 1,
            "hiring_justification": "Allocated growth from strategic capacity studio",
        },
    )
    assert ijp_res.status_code in (200, 201), ijp_res.text
    ijp_data = ijp_res.json()
    assert ijp_data["posting_id"] is not None
    assert ijp_data["headcount"] == 1
    assert ijp_data["approval_status"] == "Pending_Approval"


def test_scenario_11_multi_organization_tenant_isolation(client, db_session):
    """Scenario 11: Company B HR cannot view or apply allocation to Company A."""
    token_b = get_hr_token(db_session, company_id="C_ISOLATED")
    plan_a = db_session.query(WorkforcePlan).filter_by(company_id="C_ALLOC", status="Draft").first()

    # Unauthorized access to Company A allocation recommend
    res_recom = client.post(
        "/api/v1/planning/allocation/recommend?company_id=C_ALLOC",
        headers={"Authorization": f"Bearer {token_b}"},
        json={"target_headcount": 20},
    )
    assert res_recom.status_code == 403

    # Unauthorized application to Company A plan
    res_accept = client.post(
        "/api/v1/planning/allocation/accept",
        headers={"Authorization": f"Bearer {token_b}"},
        json={
            "plan_id": plan_a.id,
            "role_headcounts": {"R_ENG_SR": 5},
        },
    )
    assert res_accept.status_code in (403, 404)
