from uuid import uuid4

from sqlalchemy import select

from app.auth import create_access_token
from app.models import DataChangeHistory, Employee, User


def test_onboarding_exposes_employee_to_assigned_manager_and_department_only(client, db_session):
    def persona(email):
        account = db_session.scalar(select(User).where(User.email == email))
        assert account is not None
        return account, {"Authorization": f"Bearer {create_access_token(account)}"}

    _, admin_headers = persona("orgadmin@finedge.demo")
    manager, manager_headers = persona("mgr.finedge@rsf.local")
    head, head_headers = persona("head.dataanalytics@finedge.demo")
    _, other_tenant_headers = persona("hr@medicore.demo")
    department_member = db_session.get(Employee, head.employee_id)
    sibling = db_session.scalar(select(Employee).where(
        Employee.company_id == "C001",
        Employee.department_id != department_member.department_id,
        Employee.manager_id.is_distinct_from(manager.employee_id),
    ))
    assert sibling is not None

    created = client.post("/api/v1/org/employees", headers=admin_headers, json={
        "full_name": "Onboarding workflow fixture",
        "email": f"onboarding-{uuid4().hex}@example.test",
        "department_id": department_member.department_id,
        "role_id": department_member.role_id,
        "manager_id": manager.employee_id,
    })
    assert created.status_code == 201, created.text
    employee_id = created.json()["employee_id"]
    assert db_session.get(Employee, employee_id).manager_id == manager.employee_id
    assert db_session.scalar(select(DataChangeHistory.id).where(
        DataChangeHistory.entity_table == "employees", DataChangeHistory.entity_id == employee_id
    ))

    for headers in (manager_headers, head_headers, other_tenant_headers):
        roster = client.get("/api/v1/org/employees", headers=headers)
        assert roster.status_code == 200, roster.text
        roster_ids = {row["employee_id"] for row in roster.json()}
        assert (employee_id in roster_ids) == (headers is not other_tenant_headers)
        assert sibling.id not in roster_ids

    assert client.get(f"/api/v1/org/employees/{employee_id}/assessments", headers=head_headers).status_code == 200
    assert client.get(f"/api/v1/org/employees/{sibling.id}/assessments", headers=head_headers).status_code == 404

    for report in ("summary", "heatmap", "pipeline"):
        path = f"/api/v1/intelligence/{report}"
        assert client.get(path, headers=head_headers).status_code == 200
        assert client.get(path, headers=head_headers, params={
            "department_id": sibling.department_id,
        }).status_code == 403
