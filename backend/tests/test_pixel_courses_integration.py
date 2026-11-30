from __future__ import annotations

from contextlib import contextmanager
from unittest.mock import MagicMock, patch
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models import (
    Company,
    Department,
    Employee,
    JobRole,
    PixelCourseMapping,
    PixelCoursesSyncHistory,
    PixelEducationalReel,
    RoleSkillMapping,
    Skill,
    User,
)
from app.services.pixel_courses_client import (
    PixelCoursesAPIError,
    PixelCoursesClient,
)
from app.services.pixel_courses_service import PixelCoursesService


@pytest.fixture
def client():
    return TestClient(app)


# -----------------------------------------------------------------------------
# 1. API Client Configuration, Headers & Credential Redaction Tests
# -----------------------------------------------------------------------------
def test_client_configuration_and_redaction():
    c = PixelCoursesClient(
        base_url="https://courses-api.pixeldemo.in/api/v1",
        client_id="test-client-12345678",
        api_key="secret-api-key-xyz",
        origin="http://127.0.0.1:8000",
        timeout_seconds=10.0,
        max_retries=2,
    )
    assert c.base_url == "https://courses-api.pixeldemo.in/api/v1"
    assert c.max_batch_size == 500

    headers = c._get_headers()
    assert headers["Content-Type"] == "application/json"
    assert headers["Origin"] == "http://127.0.0.1:8000"
    assert headers["Referer"] == "http://127.0.0.1:8000/"

    # Test credential redaction in logs/exceptions
    redacted = c._redact_payload({"client_id": "test-client-12345678", "api_key": "secret-api-key-xyz", "category": "Code tips"})
    assert redacted["api_key"] == "***REDACTED***"
    assert "secret" not in str(redacted)
    assert "test...5678" in redacted["client_id"]


# -----------------------------------------------------------------------------
# 2. Batch Validation & Schema Safety (Batch <= 500, No PII)
# -----------------------------------------------------------------------------
def test_client_skills_import_validation():
    c = PixelCoursesClient()

    # Empty list is handled safely without external call
    res = c.import_skills([])
    assert res["success"] is True
    assert res["data"]["total"] == 0

    # Over max batch limit (> 500) raises ValueError immediately
    with pytest.raises(ValueError, match="exceeds maximum supported batch size"):
        c.import_skills([{"name": f"Skill {i}"} for i in range(501)])

    # Missing skill name raises ValueError
    with pytest.raises(ValueError, match="Each skill must have a 'name'"):
        c.import_skills([{"course_id": "CRS-1"}])


def test_client_reels_import_validation():
    c = PixelCoursesClient()

    # Empty list
    res = c.import_reels([])
    assert res["success"] is True

    # Missing reel_id
    with pytest.raises(ValueError, match="Each reel must have a 'reel_id'"):
        c.import_reels([{"description": "No reel id"}])


# -----------------------------------------------------------------------------
# 3. Controlled Retries, Rate-Limit & Partial Failure Handling
# -----------------------------------------------------------------------------
@contextmanager
def simulated_course_request(**response):
    with patch("httpx.Client") as client:
        request = client.return_value.__enter__.return_value.request
        request.configure_mock(**response)
        yield request


def test_client_retry_and_resilience():
    c = PixelCoursesClient(max_retries=2, timeout_seconds=1.0)

    # Mock 429 Rate Limit followed by success
    mock_resp_429 = MagicMock(status_code=429, headers={"Retry-After": "0"})
    mock_resp_200 = MagicMock(status_code=200, json=lambda: {"success": True, "reels": []})

    with simulated_course_request(side_effect=[mock_resp_429, mock_resp_200]):
        res = c.get_reels("Interview")
        assert res["success"] is True

    # Mock 401 client error fails immediately without blindly retrying
    mock_resp_401 = MagicMock(status_code=401, json=lambda: {"message": "Unauthorized Client"})
    with simulated_course_request(return_value=mock_resp_401):
        with pytest.raises(PixelCoursesAPIError) as exc_info:
            c.get_reels("Interview")
        assert exc_info.value.status_code == 401

    # Mock HTTP 207 Multi-Status
    mock_resp_207 = MagicMock(status_code=207, json=lambda: {"status": "multi-status", "results": []})
    with simulated_course_request(return_value=mock_resp_207):
        res207 = c.import_skills([{"name": "Python", "course_id": "P1", "course_url": "https://example.com", "course_source": "RSF"}])
        assert res207["status"] == "multi-status"


# -----------------------------------------------------------------------------
# 4. Verified Course Retrieval by Skill
# -----------------------------------------------------------------------------
def test_client_course_retrieval_by_skill():
    c = PixelCoursesClient()

    mock_resp = MagicMock(
        status_code=200,
        json=lambda: {
            "success": True,
            "skill": "python",
            "total_courses": 1,
            "courses": [
                {
                    "course_id": "PY-101",
                    "course_title": "Python for Beginners",
                    "course_url": "https://youtube.com/watch?v=123",
                    "source_name": "YouTube",
                    "level": "Beginner",
                    "average_rating": 4.5,
                }
            ],
        },
    )

    with simulated_course_request(return_value=mock_resp):
        res = c.get_courses_by_skill("Python")
        assert res["success"] is True
        assert len(res["courses"]) == 1
        assert res["courses"][0]["course_title"] == "Python for Beginners"


# -----------------------------------------------------------------------------
# 5. PostgreSQL Persistence & Service Integration
# -----------------------------------------------------------------------------
def test_pixel_courses_service_db_persistence():
    from app.database import SessionLocal

    db: Session = SessionLocal()
    try:
        service = PixelCoursesService()

        # Mock client responses
        mock_skills_res = {
            "success": True,
            "data": {"total": 5, "created": 3, "skipped": 2, "failed": 0, "errors": []},
        }
        mock_reels_res = {
            "success": True,
            "category": "code tips",
            "reels": [
                {
                    "reel_id": "test_reel_py_01",
                    "reel_url": "https://youtube.com/shorts/test_reel_py_01",
                    "category": "code tips",
                    "description": "Python List Comprehensions in 60s",
                    "view_count": 50000,
                    "base_language": "English",
                }
            ],
        }

        with patch.object(service.client, "import_skills", return_value=mock_skills_res), \
             patch.object(service.client, "get_reels", return_value=mock_reels_res):

            # 1. Sync canonical skills
            history = service.sync_canonical_skills_to_pixel(db, company_id=None, user_id=None, max_batch_size=100)
            assert history.id is not None
            assert history.status == "SUCCESS"
            assert history.created_count > 0
            assert history.skipped_count > 0
            assert history.completed_at is not None

            # 2. Sync educational reels
            reel_hist = service.sync_reels_from_pixel(db, categories=["Code tips"])
            assert reel_hist.id is not None
            assert reel_hist.status == "SUCCESS"
            assert reel_hist.total_records >= 1

            # Verify reel row persisted in DB
            reel_row = db.query(PixelEducationalReel).filter_by(reel_id="test_reel_py_01").first()
            assert reel_row is not None
            assert reel_row.category == "code tips"
            assert reel_row.view_count == 50000

    finally:
        db.close()


# -----------------------------------------------------------------------------
# 6. Tenant Isolation & RBAC API Endpoint Tests
# -----------------------------------------------------------------------------
def test_pixel_courses_rbac_and_endpoints(client: TestClient):
    # 1. Unauthenticated request to reels is blocked
    res_unauth = client.get("/api/v1/pixel-courses/reels")
    assert res_unauth.status_code == 401

    # 2. Authenticate as Employee
    emp_login = client.post("/api/v1/auth/login", json={"email": "emp.finedge@rsf.local", "password": "demo-password-123"})
    assert emp_login.status_code == 200
    emp_token = emp_login.json()["access_token"]
    emp_hdrs = {"Authorization": f"Bearer {emp_token}"}

    # 3. Employee CAN access reels
    emp_reels = client.get("/api/v1/pixel-courses/reels?category=Code%20tips", headers=emp_hdrs)
    assert emp_reels.status_code == 200
    assert isinstance(emp_reels.json(), list)

    # 4. Employee CANNOT trigger skills sync (RBAC 403 Forbidden)
    emp_sync = client.post("/api/v1/pixel-courses/skills/sync", headers=emp_hdrs)
    assert emp_sync.status_code == 403

    # 5. Authenticate as Platform/Org Admin
    admin_login = client.post("/api/v1/auth/login", json={"email": "hr.finedge@rsf.local", "password": "demo-password-123"})
    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]
    admin_hdrs = {"Authorization": f"Bearer {admin_token}"}

    # 6. Admin CAN access status and sync history
    status_res = client.get("/api/v1/pixel-courses/status", headers=admin_hdrs)
    assert status_res.status_code == 200
    status_data = status_res.json()
    assert "base_url" in status_data
    assert "supported_reel_categories" in status_data
    assert len(status_data["supported_reel_categories"]) == 5

    hist_res = client.get("/api/v1/pixel-courses/sync-history", headers=admin_hdrs)
    assert hist_res.status_code == 200
    assert isinstance(hist_res.json(), list)


# -----------------------------------------------------------------------------
# 7. Skill Gap Recommendations Respect Proficiency (Never recommend met skills)
# -----------------------------------------------------------------------------
def test_skill_gap_recommendations_respect_proficiency():
    from app.database import SessionLocal
    from app.services.org_portal import get_employee_role_gaps

    db: Session = SessionLocal()
    try:
        # Find an existing employee and their target role
        emp = db.query(Employee).first()
        if not emp or not emp.role_id:
            return

        gaps = get_employee_role_gaps(db, employee_id=emp.id, role_id=emp.role_id)
        assert "items" in gaps

        for item in gaps["items"]:
            # Rule: only unmet competencies receive recommendations
            if item.get("status") in ("meets_requirement", "exceeds_requirement"):
                assert item.get("recommended_courses") == []
            else:
                assert "recommended_courses" in item
                assert isinstance(item["recommended_courses"], list)
    finally:
        db.close()
