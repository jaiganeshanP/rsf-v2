from datetime import date, datetime, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.importer import run_import
from app.main import app
from app.models import EmployeeSkillAssessment, MappingLifecycleEvent
from app.seed_demo import DEMO_PASSWORD, run_seed_demo
from app.services.org_portal import AssessmentRecord, compute_gap_analysis

WORKBOOK_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx"
)


@pytest.fixture()
def portal_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    with Session() as db:
        report = run_import(db, WORKBOOK_PATH)
        assert report.passed is True
        run_seed_demo(db)

    def override_db():
        with Session() as s:
            yield s

    app.dependency_overrides[get_db] = override_db
    try:
        yield TestClient(app), Session
    finally:
        app.dependency_overrides.clear()


def _login(client: TestClient, email: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/login", json={"email": email, "password": DEMO_PASSWORD}
    )
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_pure_gap_provenance_and_never_zero_for_missing():
    reqs = [
        {
            "pixel_id": "PX-R001-S001",
            "skill_id": "S001",
            "skill_name": "SQL",
            "category": "Programming",
            "requirement_type": "Mandatory",
            "importance": "High",
            "required_level": 4,
        },
        {
            "pixel_id": "PX-R001-S002",
            "skill_id": "S002",
            "skill_name": "Python",
            "category": "Programming",
            "requirement_type": "Mandatory",
            "importance": "High",
            "required_level": 4,
        },
        {
            "pixel_id": "PX-R001-S004",
            "skill_id": "S004",
            "skill_name": "Power BI",
            "category": "Software",
            "requirement_type": "Mandatory",
            "importance": "Medium",
            "required_level": 3,
        },
    ]
    now = datetime.now(timezone.utc)
    assessments = {
        "S001": [
            AssessmentRecord("A1", "S001", 4, "Validated", date(2026, 9, 1), now),
        ],
        "S002": [
            AssessmentRecord("A2", "S002", 2, "Manager assessed", date(2026, 8, 1), now),
            # Newer self-assessment MUST NOT override older Manager assessed L2
            AssessmentRecord("A3", "S002", 5, "Self-assessed", date(2026, 10, 15), now),
        ],
        "S004": [
            # Self-assessed only -> official status stays not_assessed, level/gap null
            AssessmentRecord("A4", "S004", 4, "Self-assessed", date(2026, 10, 1), now),
        ],
    }
    levels = {1: "Foundation", 2: "Proficiency", 3: "Competent", 4: "Advance", 5: "Expert"}
    result = compute_gap_analysis(reqs, assessments, levels)
    by_skill = {i["skill_id"]: i for i in result["items"]}

    assert by_skill["S001"]["status"] == "meets_requirement"
    assert by_skill["S001"]["gap_levels"] == 0

    assert by_skill["S002"]["status"] == "below_requirement"
    assert by_skill["S002"]["actual_level"] == 2
    assert by_skill["S002"]["gap_levels"] == 2
    assert by_skill["S002"]["unverified_level"] == 5

    assert by_skill["S004"]["status"] == "not_assessed"
    assert by_skill["S004"]["actual_level"] is None
    assert by_skill["S004"]["gap_levels"] is None
    assert by_skill["S004"]["unverified_level"] == 4

    summary = result["summary"]
    assert summary["assessment_coverage_percent"] == 66.7
    assert summary["assessed_match_rate_percent"] == 50.0
    assert summary["demonstrated_coverage_percent"] == 33.3
    assert summary["role_match_status"] == "incomplete_assessment"


def test_skill_trend_filter_and_org_scoping(portal_client):
    client, _ = portal_client
    hr_c001 = _login(client, "hr.finedge@rsf.local")

    filters = client.get("/api/v1/filters").json()
    assert filters["skill_trends"] == ["Current", "Emerging", "Declining"]

    # HR Admin C001 sees only C001 roles
    roles_c001 = client.get("/api/v1/org/roles", headers=hr_c001).json()
    assert len(roles_c001) == 12
    assert all(r["company_id"] == "C001" for r in roles_c001)

    # Filter roles containing Declining skills
    declining_roles = client.get(
        "/api/v1/org/roles?skill_trend=Declining", headers=hr_c001
    ).json()
    assert len(declining_roles) > 0

    # Role detail filtered by skill_trend=Declining
    r001_declining = client.get(
        "/api/v1/org/roles/R001?skill_trend=Declining", headers=hr_c001
    ).json()
    assert r001_declining["available_skill_trends"] == ["Current", "Emerging", "Declining"]
    for cat in r001_declining["categories"]:
        assert all(s["skill_trend"] == "Declining" for s in cat["skills"])

    # Cross-org denied
    assert client.get("/api/v1/org/roles/R013", headers=hr_c001).status_code == 403


def test_org_archived_permissions_lifecycle_and_gaps(portal_client):
    client, Session = portal_client
    hr_headers = _login(client, "hr.finedge@rsf.local")
    mgr_headers = _login(client, "mgr.finedge@rsf.local")
    emp_headers = _login(client, "emp.finedge@rsf.local")

    # Archived-on-request gated on archive:read
    assert (
        client.get("/api/v1/org/roles/R001/archived-skills", headers=mgr_headers).status_code
        == 403
    )
    assert (
        client.get("/api/v1/org/roles/R001/archived-skills", headers=emp_headers).status_code
        == 403
    )
    arch = client.get("/api/v1/org/roles/R001/archived-skills", headers=hr_headers)
    assert arch.status_code == 200
    assert arch.json()["archived_skills"][0]["pixel_id"] == "PX-R001-S057"

    # Gaps for demo E001 on R001 exclude archived S057, keep history
    gaps = client.get("/api/v1/org/employees/E001/gaps/R001", headers=emp_headers).json()
    assert gaps["employee"]["is_synthetic_demo"] is True
    assert gaps["archived_excluded_count"] == 1
    assert all(i["skill_id"] != "S057" for i in gaps["items"])

    hist_s057 = client.get(
        "/api/v1/org/employees/E001/skills/S057/assessments", headers=emp_headers
    ).json()
    assert hist_s057["is_archived_in_employee_role"] is True
    assert hist_s057["total"] == 1

    # Employee cannot submit Manager assessed or assess E002
    assert (
        client.post(
            "/api/v1/org/assessments",
            headers=emp_headers,
            json={"employee_id": "E001", "skill_id": "S002", "assessed_level": 4, "provenance": "Manager assessed"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/v1/org/assessments",
            headers=emp_headers,
            json={"employee_id": "E002", "skill_id": "S001", "assessed_level": 3, "provenance": "Self-assessed"},
        ).status_code
        == 403
    )

    # Manager submits Validated L4 for E001 S002 -> closes gap!
    created = client.post(
        "/api/v1/org/assessments",
        headers=mgr_headers,
        json={
            "employee_id": "E001",
            "skill_id": "S002",
            "assessed_level": 4,
            "provenance": "Validated",
            "assessor_name": "FinEdge Manager",
            "evidence": "Production Python code review",
        },
    )
    assert created.status_code == 201
    gaps_after = client.get("/api/v1/org/employees/E001/gaps/R001", headers=mgr_headers).json()
    s002_gap = next(i for i in gaps_after["items"] if i["skill_id"] == "S002")
    assert s002_gap["status"] == "meets_requirement"
    assert s002_gap["gap_levels"] == 0

    # Archive & Restore writes append-only MappingLifecycleEvent and preserves Pixel ID
    arch_action = client.post(
        "/api/v1/org/role-skill-mappings/PX-R001-S004/archive",
        headers=hr_headers,
        json={"reason_category": "No demand", "reason": "Superseded in internal stack."},
    )
    assert arch_action.status_code == 200
    restore_action = client.post(
        "/api/v1/org/role-skill-mappings/PX-R001-S004/restore",
        headers=hr_headers,
        json={"reason": "Restored for dashboard maintenance."},
    )
    assert restore_action.status_code == 200
    assert restore_action.json()["review_flag"] is True
    assert restore_action.json()["skill_trend"] == "Declining"

    with Session() as db:
        events = (
            db.execute(
                select(MappingLifecycleEvent).where(
                    MappingLifecycleEvent.pixel_id == "PX-R001-S004"
                )
            )
            .scalars()
            .all()
        )
        assert [e.action for e in events] == ["archive", "restore"]


def test_admin_portal_framework_approval_and_reconciliation(portal_client):
    client, _ = portal_client
    plat_headers = _login(client, "platform@rsf.local")
    mgr_headers = _login(client, "mgr.finedge@rsf.local")

    # Generate a framework via Public Portal
    gen = client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Java Developer"},
    ).json()
    fw_pixel_id = gen["framework_pixel_id"]
    assert gen["framework"][0]["approval_id"] is None

    # Manager cannot approve
    assert (
        client.post(
            f"/api/v1/admin/frameworks/{fw_pixel_id}/decision",
            headers=mgr_headers,
            json={"decision": "Approved"},
        ).status_code
        == 403
    )

    # Platform Admin approves -> genuine APR-... assigned
    apr = client.post(
        f"/api/v1/admin/frameworks/{fw_pixel_id}/decision",
        headers=plat_headers,
        json={"decision": "Approved", "decision_note": "Reviewed by SME panel."},
    )
    assert apr.status_code == 200
    apr_id = apr.json()["approval_id"]
    assert apr_id.startswith("APR-")

    fetched = client.get(f"/api/v1/frameworks/{fw_pixel_id}").json()
    assert all(r["approval_id"] == apr_id for r in fetched["framework"])

    rec = client.get("/api/v1/admin/reconciliation", headers=plat_headers)
    assert rec.status_code == 200
    assert rec.json()["passed"] is True

