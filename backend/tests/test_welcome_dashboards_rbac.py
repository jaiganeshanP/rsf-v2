import pytest
from starlette.testclient import TestClient
from app.main import app
from app.auth import ROLE_PERMISSIONS

client = TestClient(app)

PERSONAS = [
    {
        "role": "super_admin",
        "email": "superadmin@platform.demo",
        "expected_perms": ["org:manage", "collection:admin", "data_mgmt:delete"],
    },
    {
        "role": "platform_admin",
        "email": "admin@platform.demo",
        "expected_perms": ["org:manage", "collection:admin", "data_mgmt:write"],
    },
    {
        "role": "org_admin",
        "email": "orgadmin@finedge.demo",
        "expected_perms": ["org:manage", "org:employees:read", "org:roles:manage"],
    },
    {
        "role": "hr_admin",
        "email": "hr@finedge.demo",
        "expected_perms": ["org:employees:read", "data_mgmt:read", "assessment:write"],
    },
    {
        "role": "dept_head",
        "email": "head.dataanalytics@finedge.demo",
        "expected_perms": ["org:dept:read", "org:team:read", "mapping:propose"],
    },
    {
        "role": "manager",
        "email": "manager.dataanalytics@finedge.demo",
        "expected_perms": ["org:team:read", "assessment:validate", "learning:manage"],
    },
    {
        "role": "employee",
        "email": "employee@finedge.demo",
        "expected_perms": ["assessment:self", "learning:self"],
    },
    {
        "role": "expert",
        "email": "expert@finedge.demo",
        "expected_perms": ["library:review", "assessment:validate"],
    },
    {
        "role": "executive",
        "email": "executive@finedge.demo",
        "expected_perms": ["intelligence:read", "planning:read", "planning:scenario:create"],
    },
    {
        "role": "analyst",
        "email": "analyst@finedge.demo",
        "expected_perms": ["intelligence:read", "planning:read"],
    },
]


def test_demo_accounts_contain_all_required_personas():
    """Verify GET /api/v1/auth/demo-accounts exposes all 9+ required enterprise personas."""
    resp = client.get("/api/v1/auth/demo-accounts")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    roles = {item["role"] for item in data}

    for persona in ["super_admin", "platform_admin", "org_admin", "hr_admin", "dept_head", "manager", "employee", "expert", "executive", "analyst"]:
        assert persona in roles, f"Persona role {persona} missing from demo accounts"

    journeys = [item.get("journey") for item in data]
    assert "fresher" in journeys, "Fresher journey demo account missing from demo accounts"


def test_all_persona_logins_and_rbac_permissions():
    """Verify each persona logs in successfully, receives JWT, and preserves RBAC permissions."""
    for p in PERSONAS:
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": p["email"], "password": "demo1234"},
        )
        assert resp.status_code == 200, f"Failed login for {p['email']} (role: {p['role']}): {resp.text}"
        payload = resp.json()
        assert "access_token" in payload
        user_out = payload.get("user", {})
        assert user_out["role"] == p["role"]

        permissions = set(user_out.get("permissions", []))
        for expected in p["expected_perms"]:
            assert expected in permissions, (
                f"Role {p['role']} missing expected permission '{expected}'. Actual: {permissions}"
            )


def test_fresher_demo_account_login():
    """Verify Fresher persona logs in under employee DB role with valid permissions."""
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "fresher@finedge.demo", "password": "demo1234"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["user"]["role"] == "employee"
    assert "assessment:self" in data["user"]["permissions"]
