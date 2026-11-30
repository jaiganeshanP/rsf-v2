"""Comprehensive tests for the Final Stakeholder Feedback Implementation:
- Unified Talent Matching: Scenario A & Scenario B
- Workforce Planning to IJP (Positive unfulfilled demand check)
- Platform Admin Approval Workflow & Persistent In-App Notifications
- Employee Explore Popup with Verified Learning Suggestions
- Employee Application & Duplicate Prevention
- HR Application Decision & Confirmed Internal Movement
- Multi-Organization Tenant Isolation
"""
import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.database import get_db, SessionLocal
from app.models import (
    Company,
    Employee,
    InternalJobPosting,
    InternalJobApplication,
    JobRole,
    User,
    UserNotification,
    WorkforcePlan,
    WorkforcePlanRole,
)
from app.auth import create_access_token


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


def test_talent_matching_scenario_a_and_b(client, db_session):
    """Verify Scenario A (Employee -> Vacancies) and Scenario B (Vacancy -> Talent Pool)."""
    # Use HR Admin for C001
    hr_user = db_session.execute(select(User).where(User.email == "hr@finedge.demo")).scalar_one()
    token = create_access_token(hr_user)
    headers = {"Authorization": f"Bearer {token}"}

    # Verify Scenario A with employee E001
    res_a = client.get("/api/v1/internal-jobs/match/employee/E001", headers=headers)
    assert res_a.status_code == 200, res_a.text
    data_a = res_a.json()
    assert "employee" in data_a
    assert data_a["employee"]["id"] == "E001"
    assert "availability_status" in data_a["employee"]
    assert "vacancies" in data_a
    assert isinstance(data_a["vacancies"], list)

    # Ensure vacancy matches contain required breakdown
    for v in data_a["vacancies"]:
        assert "matching_percentage" in v
        assert "matched_skills" in v
        assert "proficiency_gaps" in v
        assert "employee_availability" in v
        assert "is_competency_suitable" in v

    # Pick or ensure at least one published vacancy exists in C001
    post = db_session.execute(
        select(InternalJobPosting).where(
            InternalJobPosting.company_id == "C001",
            InternalJobPosting.status == "Published",
        )
    ).scalars().first()

    if not post:
        post = InternalJobPosting(
            posting_uid="IJP-TEST-MATCH-01",
            company_id="C001",
            role_id="R001",
            title="Senior Financial Analyst",
            department="Analytics",
            description="Test vacancy for matching",
            status="Published",
            approval_status="Approved",
            headcount=2,
        )
        db_session.add(post)
        db_session.commit()
        db_session.refresh(post)

    # Verify Scenario B with this vacancy
    res_b = client.get(f"/api/v1/internal-jobs/match/posting/{post.id}", headers=headers)
    assert res_b.status_code == 200, res_b.text
    data_b = res_b.json()
    assert "posting" in data_b
    assert "candidates" in data_b
    assert data_b["posting"]["id"] == post.id

    for cand in data_b["candidates"]:
        assert "employee_id" in cand
        assert "matching_percentage" in cand
        assert "availability_status" in cand
        assert "candidate_category" in cand
        assert "is_immediately_available" in cand


def test_workforce_planning_to_ijp_and_approval_workflow(client, db_session):
    """Verify complete flow: Workforce Plan -> Create IJP -> Platform Admin Approval -> Employee Notification."""
    hr_user = db_session.execute(select(User).where(User.email == "hr@finedge.demo")).scalar_one()
    hr_token = create_access_token(hr_user)
    hr_headers = {"Authorization": f"Bearer {hr_token}"}

    # Ensure a workforce plan exists with positive unfulfilled demand
    plan = db_session.execute(
        select(WorkforcePlan).where(WorkforcePlan.company_id == "C001")
    ).scalars().first()

    if not plan:
        plan = WorkforcePlan(
            id="WP-TEST-FLOW-01",
            company_id="C001",
            name="2026 Strategy Plan",
            planning_horizon_months=12,
            status="Draft",
            version=1,
        )
        db_session.add(plan)
        db_session.flush()

    plan_role = db_session.execute(
        select(WorkforcePlanRole).where(
            WorkforcePlanRole.plan_id == plan.id,
            WorkforcePlanRole.role_id == "R001",
        )
    ).scalar_one_or_none()

    if not plan_role:
        plan_role = WorkforcePlanRole(
            id=f"{plan.id}-R001",
            plan_id=plan.id,
            role_id="R001",
            current_headcount=2,
            planned_headcount=5,
            annual_attrition_rate=0.1,
            expected_exits=0.2,
            net_positions_to_fill=3,
            external_hires_needed=2,
        )
        db_session.add(plan_role)
    else:
        plan_role.net_positions_to_fill = 4
        plan_role.planned_headcount = 6
    db_session.commit()

    # Clean up any existing pending IJP for this role and plan to test creation
    db_session.query(InternalJobPosting).filter(
        InternalJobPosting.workforce_plan_id == plan.id,
        InternalJobPosting.role_id == "R001",
    ).delete()
    db_session.commit()

    # 1. Create IJP from Workforce Plan
    create_payload = {
        "plan_id": plan.id,
        "role_id": "R001",
        "headcount": 2,
        "hiring_justification": "Expansion of financial data analytics team to meet Q1 roadmap.",
        "responsibilities": "Lead quantitative risk metrics validation and mentor junior analysts.",
        "location": "Hybrid",
    }
    create_res = client.post("/api/v1/internal-jobs/from-plan", json=create_payload, headers=hr_headers)
    assert create_res.status_code == 201, create_res.text
    created_data = create_res.json()
    posting_id = created_data["posting_id"]
    assert created_data["approval_status"] == "Pending_Approval"

    # 2. Verify duplicate requisition prevention
    dup_res = client.post("/api/v1/internal-jobs/from-plan", json=create_payload, headers=hr_headers)
    assert dup_res.status_code == 409

    # 3. Platform Admin reviews pending approvals
    admin_user = db_session.execute(select(User).where(User.email == "admin@platform.demo")).scalar_one()
    admin_token = create_access_token(admin_user)
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    pending_res = client.get("/api/v1/internal-jobs/pending-approvals", headers=admin_headers)
    assert pending_res.status_code == 200
    pending_list = pending_res.json()["pending_approvals"]
    assert any(p["id"] == posting_id for p in pending_list)

    # 4. Platform Admin Approves Posting
    approve_res = client.post(
        f"/api/v1/internal-jobs/{posting_id}/approve",
        json={"admin_comments": "Verified headcount requirement against FY26 plan. Approved."},
        headers=admin_headers,
    )
    assert approve_res.status_code == 200
    assert approve_res.json()["status"] == "Published"

    # 5. Check persistent in-app notifications generated for employee
    emp_user = db_session.execute(select(User).where(User.email == "employee@finedge.demo")).scalar_one()
    emp_token = create_access_token(emp_user)
    emp_headers = {"Authorization": f"Bearer {emp_token}"}

    notif_res = client.get("/api/v1/me/notifications", headers=emp_headers)
    assert notif_res.status_code == 200
    res_data = notif_res.json()
    notifs = res_data if isinstance(res_data, list) else res_data.get("notifications", [])
    assert any(n.get("category") == "INTERNAL_JOB" for n in notifs)

    # 6. Employee Explores Vacancy with Verified Learning Suggestions
    explore_res = client.get(f"/api/v1/internal-jobs/{posting_id}/explore", headers=emp_headers)
    assert explore_res.status_code == 200
    explore_data = explore_res.json()
    assert explore_data["posting"]["id"] == posting_id
    assert "role_framework" in explore_data
    assert "employee_match" in explore_data

    # Check actionable learning suggestions for gaps
    match_info = explore_data["employee_match"]
    if match_info and match_info.get("skill_gaps"):
        for gap in match_info["skill_gaps"]:
            assert "learning_suggestions" in gap
            assert len(gap["learning_suggestions"]) > 0
            for l_sug in gap["learning_suggestions"]:
                assert "url" in l_sug
                if l_sug["is_available"]:
                    assert l_sug["url"].startswith("https://")
                else:
                    assert l_sug["url"] is None

    # 7. Employee Applies for Job
    apply_res = client.post(
        f"/api/v1/internal-jobs/{posting_id}/apply",
        json={"notes": "Strong interest in expanding analytics scope."},
        headers=emp_headers,
    )
    assert apply_res.status_code in (200, 201)
    assert apply_res.json()["status"] == "Submitted"

    # Verify duplicate application prevention
    dup_apply_res = client.post(
        f"/api/v1/internal-jobs/{posting_id}/apply",
        json={"notes": "Duplicate attempt."},
        headers=emp_headers,
    )
    assert dup_apply_res.status_code == 409

    # 8. HR Reviews Applications and Records Decision (Selected = Confirmed Movement)
    apps_res = client.get(f"/api/v1/internal-jobs/{posting_id}/applications", headers=hr_headers)
    assert apps_res.status_code == 200
    apps_data = apps_res.json()
    assert apps_data["total"] >= 1
    app_id = apps_data["applications"][0]["id"]

    decision_res = client.post(
        f"/api/v1/internal-jobs/applications/{app_id}/decision",
        json={"decision": "Selected", "hr_notes": "Outstanding competency match and panel interview. Selected."},
        headers=hr_headers,
    )
    assert decision_res.status_code == 200
    assert decision_res.json()["status"] == "Selected"
    assert decision_res.json()["is_confirmed_internal_movement"] is True


def test_multi_organization_tenant_isolation(client, db_session):
    """Verify strict tenant isolation between C001 (FinEdge) and C002 (MediCore)."""
    # MediCore HR Admin
    mc_hr = db_session.execute(select(User).where(User.email == "hr@medicore.demo")).scalar_one()
    mc_token = create_access_token(mc_hr)
    mc_headers = {"Authorization": f"Bearer {mc_token}"}

    # FinEdge Employee E001
    res = client.get("/api/v1/internal-jobs/match/employee/E001", headers=mc_headers)
    # Must fail with 404 or 403 because E001 belongs to C001, not C002
    assert res.status_code in (403, 404)


def test_hr_employee_vacancy_matching_navigation_contract(client, db_session):
    """Verify HR employee-to-vacancy matching endpoint, Explore proficiency comparison, and RBAC/tenant isolation."""
    from datetime import date
    from app.models import (
        Employee,
        EmployeeCareerAspiration,
        EmployeeSkillAssessment,
        InternalJobPosting,
        JobRole,
    )

    hr_user = db_session.execute(select(User).where(User.email == "hr@finedge.demo")).scalar_one()
    hr_headers = {"Authorization": f"Bearer {create_access_token(hr_user)}"}

    created_posting_ids: list[int] = []
    created_emp = False
    created_assessment_uid = "ASSESS-GATE-MATCH-S001"
    target_emp_id = "E_GATE_MATCH_TEST"

    try:
        # Ensure target employee exists without requiring personal career aspirations
        target_emp = db_session.execute(
            select(Employee).where(Employee.id == target_emp_id)
        ).scalar_one_or_none()
        if target_emp is None:
            target_emp = Employee(
                id=target_emp_id,
                company_id="C001",
                full_name="Gate Matcher Fixture",
                email="gate.matcher.fixture@finedge.demo",
                role_id="R001",
                department_id="D001",
                availability_status="Available",
            )
            db_session.add(target_emp)
            db_session.flush()
            created_emp = True

        existing_assess = db_session.execute(
            select(EmployeeSkillAssessment).where(
                EmployeeSkillAssessment.assessment_uid == created_assessment_uid
            )
        ).scalar_one_or_none()
        if existing_assess is None:
            db_session.add(
                EmployeeSkillAssessment(
                    assessment_uid=created_assessment_uid,
                    company_id="C001",
                    employee_id=target_emp.id,
                    skill_id="S001",
                    assessed_level=4,
                    provenance="Validated",
                    assessed_on=date(2026, 11, 24),
                    source_system="pytest",
                )
            )
        # Explicitly ensure no career aspirations exist for this employee
        db_session.query(EmployeeCareerAspiration).filter(
            EmployeeCareerAspiration.employee_id == target_emp.id
        ).delete()

        # Ensure at least 5 published & approved vacancies exist for C001
        existing_published = db_session.execute(
            select(InternalJobPosting).where(
                InternalJobPosting.company_id == "C001",
                InternalJobPosting.status == "Published",
            )
        ).scalars().all()
        existing_roles = {p.role_id for p in existing_published}
        c001_roles = {
            r.id: r
            for r in db_session.execute(
                select(JobRole).where(JobRole.company_id == "C001")
            ).scalars().all()
        }
        seed_specs = [
            ("R001", "Senior Financial Data Analyst", "Data & Analytics"),
            ("R002", "Senior BI Analyst", "Data & Analytics"),
            ("R003", "Credit Risk Analyst", "Data & Analytics"),
            ("R004", "Backend Platform Developer", "Technology & Engineering"),
            ("R008", "AML Compliance Analyst", "Risk & Compliance"),
        ]
        created_postings = list(existing_published)
        for idx, (role_id, title, dept) in enumerate(seed_specs, start=1):
            if role_id in existing_roles or role_id not in c001_roles:
                continue
            p = InternalJobPosting(
                posting_uid=f"IJP-PYTEST-{idx:02d}",
                company_id="C001",
                role_id=role_id,
                title=title,
                department=dept,
                location="Mumbai",
                employment_type="Full-Time",
                experience_required="3+ years",
                description=f"Internal mobility posting for {title}",
                source_type="Manual",
                status="Published",
                approval_status="Approved",
                headcount=1,
                created_by_user_id=hr_user.id,
            )
            db_session.add(p)
            db_session.flush()
            created_posting_ids.append(p.id)
            created_postings.append(p)
        db_session.commit()
        assert len(created_postings) >= 5

        # 1. HR Admin matches target employee without aspirations
        match_res = client.get(
            f"/api/v1/internal-jobs/match/employee/{target_emp.id}",
            headers=hr_headers,
        )
        assert match_res.status_code == 200, match_res.text
        payload = match_res.json()
        assert payload["employee"]["id"] == target_emp.id
        assert payload["employee"]["full_name"] == "Gate Matcher Fixture"
        assert payload["employee"]["department_name"] == "Data & Analytics"
        assert payload["employee"]["validated_skills_count"] >= 1
        assert any(s["skill_id"] == "S001" and s["assessed_level"] == 4 for s in payload["employee"]["validated_skills"])
        assert len(payload["vacancies"]) >= 5

        first_v = payload["vacancies"][0]
        for required_key in (
            "posting_id",
            "title",
            "department",
            "matching_percentage",
            "required_skills",
            "matched_skills",
            "missing_skills",
            "unassessed_skills",
        ):
            assert required_key in first_v

        # 2. Explore selected employee's actual proficiency vs vacancy required proficiency
        explore_res = client.get(
            f"/api/v1/internal-jobs/{first_v['posting_id']}/explore?employee_id={target_emp.id}",
            headers=hr_headers,
        )
        assert explore_res.status_code == 200, explore_res.text
        explore_data = explore_res.json()
        assert explore_data["employee"]["id"] == target_emp.id
        comparison = explore_data["employee_match"]["skill_comparison"]
        assert len(comparison) >= 1
        sql_rows = [row for row in comparison if row["skill_id"] == "S001"]
        if sql_rows:
            assert sql_rows[0]["employee_level"] == 4

        # 3. Distinct employee produces different matching context
        emp2_res = client.get("/api/v1/internal-jobs/match/employee/E002", headers=hr_headers)
        assert emp2_res.status_code == 200, emp2_res.text
        assert emp2_res.json()["employee"]["id"] == "E002"
        assert emp2_res.json()["employee"]["full_name"] != payload["employee"]["full_name"]

        # 4. Missing employee ID returns 404
        missing_res = client.get("/api/v1/internal-jobs/match/employee/INVALID_999", headers=hr_headers)
        assert missing_res.status_code == 404
        missing_explore = client.get(
            f"/api/v1/internal-jobs/{first_v['posting_id']}/explore?employee_id=INVALID_999",
            headers=hr_headers,
        )
        assert missing_explore.status_code == 404

        # 5. Tenant isolation & RBAC checks
        mc_hr = db_session.execute(select(User).where(User.email == "hr@medicore.demo")).scalar_one()
        mc_headers = {"Authorization": f"Bearer {create_access_token(mc_hr)}"}
        assert client.get(f"/api/v1/internal-jobs/match/employee/{target_emp.id}", headers=mc_headers).status_code == 403
        assert client.get(
            f"/api/v1/internal-jobs/{first_v['posting_id']}/explore?employee_id={target_emp.id}",
            headers=mc_headers,
        ).status_code == 403

        emp_user = db_session.execute(select(User).where(User.email == "employee@finedge.demo")).scalar_one()
        emp_headers = {"Authorization": f"Bearer {create_access_token(emp_user)}"}
        assert client.get(f"/api/v1/internal-jobs/match/employee/{target_emp.id}", headers=emp_headers).status_code == 403
        assert client.get(
            f"/api/v1/internal-jobs/{first_v['posting_id']}/explore?employee_id={target_emp.id}",
            headers=emp_headers,
        ).status_code == 403

        exec_user = db_session.execute(select(User).where(User.email == "executive@finedge.demo")).scalar_one_or_none()
        if exec_user is not None:
            exec_headers = {"Authorization": f"Bearer {create_access_token(exec_user)}"}
            assert client.get(f"/api/v1/internal-jobs/match/employee/{target_emp.id}", headers=exec_headers).status_code == 403
    finally:
        db_session.rollback()
        db_session.query(EmployeeSkillAssessment).filter(
            EmployeeSkillAssessment.assessment_uid == created_assessment_uid
        ).delete()
        if created_posting_ids:
            db_session.query(InternalJobPosting).filter(
                InternalJobPosting.id.in_(created_posting_ids)
            ).delete(synchronize_session=False)
        if created_emp:
            db_session.query(Employee).filter(Employee.id == target_emp_id).delete()
        db_session.commit()
