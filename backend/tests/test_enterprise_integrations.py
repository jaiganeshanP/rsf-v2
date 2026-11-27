import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_enterprise_integrations_flow(client: TestClient):
    # 1. Unauthenticated access rejected
    unauth = client.get("/api/v1/integrations/contracts")
    assert unauth.status_code == 401

    # 2. Authenticate as HR Admin
    login_res = client.post("/api/v1/auth/login", json={"email": "hr.finedge@rsf.local", "password": "demo-password-123"})
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. List contracts
    contracts = client.get("/api/v1/integrations/contracts", headers=headers)
    assert contracts.status_code == 200
    data = contracts.json()
    assert len(data) >= 5
    systems = {c["system"] for c in data}
    assert "workday" in systems
    assert "bamboohr" in systems
    assert "cornerstone" in systems

    # 4. Status endpoint
    status_res = client.get("/api/v1/integrations/status", headers=headers)
    assert status_res.status_code == 200
    status_data = status_res.json()
    assert status_data["is_configured"] is True
    assert status_data["system"] == "workday"

    # 5. Inbound HRMS Webhook
    hrms_res = client.post(
        "/api/v1/integrations/webhook/hrms",
        headers=headers,
        json=[
            {
                "external_id": "EXT-001",
                "full_name": "Integration Test Employee",
                "email": "integration.test@finedge.local",
                "department_name": "Engineering",
                "role_title": "Software Engineer",
            }
        ],
    )
    assert hrms_res.status_code == 200
    hrms_out = hrms_res.json()
    assert hrms_out["processed_count"] == 1
    assert hrms_out["sync_type"] == "employee_roster"

    # 6. Inbound LMS Webhook
    lms_res = client.post(
        "/api/v1/integrations/webhook/lms",
        headers=headers,
        json=[
            {
                "external_record_id": "LMS-999",
                "employee_email": "integration.test@finedge.local",
                "course_name": "Advanced Python & Distributed Systems",
                "skill_name": "Python",
                "completion_date": "2026-11-21",
                "score": 95.5,
                "status": "COMPLETED",
            }
        ],
    )
    assert lms_res.status_code == 200
    lms_out = lms_res.json()
    assert lms_out["processed_count"] == 1
    assert lms_out["sync_type"] == "learning_completions"

    # 7. Employee RBAC denial for webhook
    emp_login = client.post("/api/v1/auth/login", json={"email": "emp.finedge@rsf.local", "password": "demo-password-123"})
    emp_token = emp_login.json()["access_token"]
    emp_headers = {"Authorization": f"Bearer {emp_token}"}
    emp_denied = client.post("/api/v1/integrations/webhook/hrms", headers=emp_headers, json=[])
    assert emp_denied.status_code == 403

