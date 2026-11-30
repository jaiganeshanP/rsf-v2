from copy import deepcopy
from uuid import uuid4

from sqlalchemy import select

from app.auth import create_access_token
from app.models import Employee, InternalJobApplication, InternalJobPosting, JobRole, LearningPlan, LearningTask, User, UserNotification, WorkforcePlan


def test_selected_internal_application_executes_through_career_approval(client, db_session):
    def headers(email):
        user = db_session.scalar(select(User).where(User.email == email))
        assert user is not None
        return {"Authorization": f"Bearer {create_access_token(user)}"}

    hr = headers("hr@finedge.demo")
    other_tenant = headers("hr@medicore.demo")
    admin = headers("orgadmin@finedge.demo")
    source = db_session.get(JobRole, "R004")
    target = db_session.get(JobRole, "R005")
    suffix = uuid4().hex[:10]
    email = f"internal-transfer-{suffix}@example.test"
    onboarding = client.post("/api/v1/org/employees", headers=admin, json={
        "full_name": "Internal Transfer Fixture", "email": email, "role_id": source.id,
        "department_id": source.department_id, "create_account": True, "initial_password": "local-test-password",
    })
    assert onboarding.status_code == 201, onboarding.text
    employee_id = onboarding.json()["employee_id"]
    applicant = headers(email)

    def create_plan(name):
        response = client.post("/api/v1/planning/plans", headers=hr, json={"name": name})
        assert response.status_code == 201, response.text
        return response.json()

    historical = create_plan(f"Approved transfer baseline {suffix}")
    historical_target = next(role for role in historical["roles"] if role["role_id"] == target.id)
    demand = client.put(f"/api/v1/planning/plans/{historical['id']}/roles", headers=hr, json={
        "roles": [{
            "role_id": target.id, "annual_attrition_rate": 0,
            "planned_headcount": historical_target["current_headcount"] + 1,
        }]
    })
    assert demand.status_code == 200, demand.text
    approved_plan = client.post(f"/api/v1/planning/plans/{historical['id']}/approve", headers=hr)
    assert approved_plan.status_code == 200, approved_plan.text
    historical_record = db_session.get(WorkforcePlan, historical["id"])
    frozen_before = deepcopy(historical_record.snapshot_data)
    assert frozen_before is not None
    draft = create_plan(f"Live transfer scenario {suffix}")
    action_url = f"/api/v1/planning/plans/{historical['id']}/roles/{target.id}/actions"
    reskill_payload = {"employee_id": employee_id, "action": "reskill"}
    assert client.post(action_url, headers=other_tenant, json=reskill_payload).status_code == 403
    reskill = client.post(action_url, headers=hr, json=reskill_payload)
    assert reskill.status_code == 200, reskill.text
    assert client.post(action_url, headers=hr, json=reskill_payload).json() == reskill.json()
    learning_plan = db_session.scalar(select(LearningPlan).where(LearningPlan.plan_uid == reskill.json()["record_id"]))
    assert learning_plan.plan_type == "workforce_reskilling"
    assert db_session.scalar(select(LearningTask.id).where(LearningTask.plan_id == learning_plan.id))

    redeploy = client.post(action_url, headers=hr, json={"employee_id": employee_id, "action": "redeploy"})
    assert redeploy.status_code == 200, redeploy.text
    assert db_session.get(Employee, employee_id).role_id == source.id

    vacancy = InternalJobPosting(
        posting_uid=f"AUDIT-{suffix}", company_id=target.company_id, role_id=target.id,
        title=f"Published transfer opening {suffix}", department="Engineering",
        description="Internal transfer workflow fixture", status="Published", approval_status="Approved",
    )
    db_session.add(vacancy)
    db_session.commit()
    application = client.post(f"/api/v1/internal-jobs/{vacancy.id}/apply", headers=applicant, json={})
    assert application.status_code == 200, application.text
    row = db_session.scalar(select(InternalJobApplication).where(
        InternalJobApplication.posting_id == vacancy.id, InternalJobApplication.employee_id == employee_id,
    ))
    select_url = f"/api/v1/internal-jobs/applications/{row.id}/decision"
    for unauthorized in (applicant, other_tenant):
        assert client.post(select_url, headers=unauthorized, json={"decision": "Selected"}).status_code == 403
    selected = client.post(select_url, headers=hr, json={"decision": "Selected"})
    assert selected.status_code == 200, selected.text
    move_id = selected.json()["transfer_decision_id"]
    assert move_id == redeploy.json()["record_id"]
    assert selected.json()["transfer_status"] == "PROPOSED"
    assert db_session.get(Employee, employee_id).role_id == source.id
    assert client.post(select_url, headers=hr, json={"decision": "Selected"}).json()["transfer_decision_id"] == move_id

    move_url = f"/api/v1/mobility/decisions/{move_id}/action"
    approval = client.post(move_url, headers=hr, json={"action": "APPROVE"})
    assert approval.status_code == 200, approval.text
    assert approval.json()["decision_status"] == "APPROVED"
    assert client.post(move_url, headers=hr, json={"action": "APPROVE"}).status_code == 409
    employee = db_session.get(Employee, employee_id)
    assert (employee.role_id, employee.department_id) == (target.id, target.department_id)
    assert db_session.scalar(select(UserNotification.id).join(User).where(
        User.employee_id == employee_id, UserNotification.category == "CAREER_MOVE",
    ))

    after = client.get(f"/api/v1/planning/plans/{draft['id']}", headers=hr).json()
    before_roles = {role["role_id"]: role["current_headcount"] for role in draft["roles"]}
    after_roles = {role["role_id"]: role["current_headcount"] for role in after["roles"]}
    assert after_roles[source.id] == before_roles[source.id] - 1
    assert after_roles[target.id] == before_roles[target.id] + 1
    db_session.refresh(historical_record)
    assert historical_record.snapshot_data == frozen_before
