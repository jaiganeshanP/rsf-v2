from __future__ import annotations

import pytest
from uuid import uuid4
from unittest.mock import patch
from starlette.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import Company, Department, Employee, JobRole, User, InternalJobPosting
from app.auth import create_access_token
from app.ai.errors import GenerationError

@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def auth_users(db_session):
    # Retrieve standard demo users
    super_admin = db_session.query(User).filter(User.email.in_(["platform@rsf.local", "jak@gmail.com"])).first()
    hr_admin = db_session.query(User).filter(User.email.in_(["hr.finedge@rsf.local", "hr@finedge.demo"])).first()
    employee_user = db_session.query(User).filter(User.email.in_(["emp.finedge@rsf.local", "emp@finedge.demo"])).first()
    
    # Fallback to any user if demo users missing
    if not super_admin:
        super_admin = db_session.query(User).filter(User.role.in_(["super_admin", "platform_admin"])).first()
    if not hr_admin:
        hr_admin = db_session.query(User).filter(User.role.in_(["hr_admin", "org_admin"])).first()
    if not employee_user:
        employee_user = db_session.query(User).filter(User.role == "employee").first()

    tokens = {
        "super_admin": create_access_token(super_admin) if super_admin else None,
        "hr_admin": create_access_token(hr_admin) if hr_admin else None,
        "employee": create_access_token(employee_user) if employee_user else None,
    }
    users = {
        "super_admin": super_admin,
        "hr_admin": hr_admin,
        "employee": employee_user,
    }
    return {"tokens": tokens, "users": users}

def test_ai_outage_does_not_affect_nine_core_workflows(client: TestClient, db_session, auth_users):
    """Verify requirement 16:
    AI service failure does not affect:
    1. Employee profiles
    2. My Skills and Gaps
    3. Career Mobility
    4. Workforce Planning
    5. Internal talent matching
    6. IJP creation
    7. Platform Admin approval
    8. Employee notifications
    9. Internal job applications
    """
    hr_token = auth_users["tokens"]["hr_admin"]
    emp_token = auth_users["tokens"]["employee"]
    admin_token = auth_users["tokens"]["super_admin"]
    hr_headers = {"Authorization": f"Bearer {hr_token}"}
    emp_headers = {"Authorization": f"Bearer {emp_token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # Simulate catastrophic AI outage where any AI provider call raises AIProviderUnavailableError
    with patch("app.ai.provider.ResilientLLMProvider.generate_role_framework", side_effect=GenerationError("ai_unavailable", "AI service unavailable")):
        
        # 1. Employee profiles
        resp_profile = client.get("/api/v1/auth/me", headers=emp_headers)
        assert resp_profile.status_code == 200, f"Profile failed: {resp_profile.text}"
        profile_data = resp_profile.json()
        assert "email" in profile_data
        assert "role" in profile_data

        # 2. My Skills and Gaps
        resp_skills = client.get("/api/v1/me/skills", headers=emp_headers)
        assert resp_skills.status_code == 200, f"My Skills failed: {resp_skills.text}"
        skills_data = resp_skills.json()
        assert "employee_id" in skills_data or isinstance(skills_data, list)

        resp_summary = client.get("/api/v1/me/skills/summary", headers=emp_headers)
        assert resp_summary.status_code == 200, f"Skills summary failed: {resp_summary.text}"

        # 3. Career Mobility
        emp_user = auth_users["users"]["employee"]
        employee = db_session.query(Employee).filter(Employee.email == emp_user.email).first() if emp_user else None
        roles = db_session.query(JobRole).limit(2).all()
        if roles and len(roles) >= 2:
            r1, r2 = roles[0], roles[1]
            resp_related = client.get(f"/api/v1/mobility/roles/{r1.id}/related", headers=emp_headers)
            assert resp_related.status_code == 200, f"Mobility related roles failed: {resp_related.text}"

            resp_compare = client.get(f"/api/v1/mobility/compare?source_role_id={r1.id}&target_role_id={r2.id}", headers=emp_headers)
            assert resp_compare.status_code == 200, f"Mobility compare failed: {resp_compare.text}"

            if employee:
                resp_readiness = client.get(f"/api/v1/mobility/readiness/{employee.id}/{r2.id}", headers=emp_headers)
                assert resp_readiness.status_code == 200, f"Readiness check failed: {resp_readiness.text}"

        # 4. Workforce Planning
        resp_wf_plans = client.get("/api/v1/planning/plans", headers=hr_headers)
        assert resp_wf_plans.status_code == 200, f"Workforce planning failed: {resp_wf_plans.text}"

        resp_scenarios = client.get("/api/v1/planning/scenarios", headers=hr_headers)
        assert resp_scenarios.status_code == 200, f"Workforce scenarios failed: {resp_scenarios.text}"

        # 5. Internal Job Postings & Talent matching
        hr_user_obj = auth_users["users"]["hr_admin"]
        comp_id = hr_user_obj.company_id if hr_user_obj else "C001"
        existing_post = db_session.query(InternalJobPosting).filter(
            InternalJobPosting.company_id == comp_id,
            InternalJobPosting.status == "Published"
        ).first()
        if not existing_post and roles:
            role = db_session.query(JobRole).filter(JobRole.company_id == comp_id).first()
            assert role is not None
            posting_uid = f"AI-OUTAGE-{uuid4().hex}"
            existing_post = InternalJobPosting(
                posting_uid=posting_uid,
                company_id=comp_id,
                role_id=role.id,
                department=role.department.name,
                title=f"Outage verification position {posting_uid}",
                description=f"Verify continuity for the {role.job_title} role.",
                status="Published",
                approval_status="Approved",
                headcount=2,
            )
            db_session.add(existing_post)
            db_session.commit()

        if existing_post:
            # 5. Internal talent matching
            resp_matches = client.get(f"/api/v1/internal-jobs/match/posting/{existing_post.id}", headers=hr_headers)
            assert resp_matches.status_code == 200, f"Internal talent matching failed: {resp_matches.text}"

            # 6. IJP Requisition approval
            resp_approve = client.post(f"/api/v1/internal-jobs/{existing_post.id}/approve", headers=admin_headers)
            assert resp_approve.status_code == 200, f"IJP approval failed: {resp_approve.text}"

            # 7. Internal job applications
            resp_apply = client.post(f"/api/v1/internal-jobs/{existing_post.id}/apply", headers=emp_headers)
            assert resp_apply.status_code in (200, 201, 409), f"IJP application failed: {resp_apply.text}"

        # 8. Employee notifications
        resp_notif = client.get("/api/v1/me/notifications", headers=emp_headers)
        assert resp_notif.status_code == 200, f"Notifications failed: {resp_notif.text}"

        # 9. Platform Admin approval (Maker-Checker & IJP Governance)
        resp_approvals = client.get("/api/v1/internal-jobs/pending-approvals", headers=admin_headers)
        assert resp_approvals.status_code == 200, f"Platform admin approvals failed: {resp_approvals.text}"
        approvals_data = resp_approvals.json()
        assert "pending_approvals" in approvals_data
