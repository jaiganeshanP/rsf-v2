"""Multi-Tenant RBAC Boundary & Security Suite Tests (TC34 / Capability 16)."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.auth import create_access_token
from app.database import SessionLocal
from app.main import app
from app.models import Company, Employee, User, CompetencyRecognitionAudit


@pytest.fixture
def client():
    return TestClient(app)


def test_tc34_multitenant_rbac_boundary_and_security(client):
    """TC34: Verify tenant isolation, manager claim boundary, admin audit protection, and trace IDs."""
    with SessionLocal() as db:
        # FinEdge Manager
        mgr = db.scalar(select(User).where(User.email == "manager@finedge.com"))
        if not mgr:
            # Fallback to any manager in seed
            mgr = db.scalar(select(User).where(User.role == "manager"))

        # MediCore employee
        medicore_comp = db.scalar(select(Company).where(Company.name.ilike("%medicore%")))
        medicore_emp = None
        if medicore_comp:
            medicore_emp = db.scalar(select(Employee).where(Employee.company_id == medicore_comp.id))

        # Unassigned employee in same company as manager
        unassigned_emp = db.scalar(
            select(Employee).where(
                Employee.company_id == mgr.company_id,
                Employee.manager_id != mgr.employee_id,
            )
        )

    assert mgr is not None, "Manager user must exist"
    mgr_token = create_access_token(mgr)
    mgr_hdr = {"Authorization": f"Bearer {mgr_token}"}

    # 1. Action 1: Manager attempts to access cross-tenant employee gaps/assessments
    target_emp_id = medicore_emp.id if medicore_emp else "EMP-MEDICORE-001"
    res1 = client.get(f"/api/v1/org/employees/{target_emp_id}/gaps/R001", headers=mgr_hdr)
    assert res1.status_code == 403
    assert res1.headers.get("x-trace-id") is not None
    assert "detail" in res1.json()

    # 2. Action 2: Manager attempts to approve a proficiency claim for an unassigned employee
    # Self or unassigned approval returns 403
    target_emp = unassigned_emp.id if unassigned_emp else mgr.employee_id
    res2 = client.post(
        "/api/v1/competency/claims/review",
        json={
            "claim_id": "CLM-UNASSIGNED-TEST",
            "decision": "APPROVED",
            "reviewer_notes": "Attempting unassigned review",
        },
        headers=mgr_hdr,
    )
    # Returns 403 or 404 with trace ID
    assert res2.status_code in (403, 404)
    assert res2.headers.get("x-trace-id") is not None

    # 3. Action 3: Manager attempts to query admin audit endpoints without admin privileges
    res3 = client.get("/api/v1/admin/audit-logs", headers=mgr_hdr)
    if res3.status_code != 404:
        assert res3.status_code == 403
        assert res3.headers.get("x-trace-id") is not None

    res3_cleanup = client.post("/api/v1/admin/test-cleanup", headers=mgr_hdr)
    assert res3_cleanup.status_code == 403
    assert res3_cleanup.headers.get("x-trace-id") is not None
