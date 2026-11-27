"""Unit and integration tests for Optimistic Concurrency Control (OCC)."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.importer import run_import
from app.main import app
from app.models import JobRole, RoleSkillMapping, Skill
from app.seed_demo import DEMO_PASSWORD, run_seed_demo
from pathlib import Path

WORKBOOK_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx"
)


@pytest.fixture()
def client_and_session():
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


def _login(client: TestClient, email: str = "hr.finedge@rsf.local") -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/login", json={"email": email, "password": DEMO_PASSWORD}
    )
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_role_rename_occ_success_and_conflict(client_and_session):
    client, Session = client_and_session
    headers = _login(client, "hr.finedge@rsf.local")

    with Session() as db:
        role = db.get(JobRole, "R001")
        assert role is not None
        assert role.version_id == 1

    # Successful update with matching version
    res = client.put(
        "/api/v1/org/roles/R001",
        headers={**headers, "If-Match": '"1"'},
        json={"job_title": "Senior Financial Data Analyst", "reason": "OCC test upgrade", "version": 1},
    )
    assert res.status_code == 200
    assert res.json()["version_id"] == 2
    assert res.json()["job_title"] == "Senior Financial Data Analyst"

    # Conflicting update with stale version 1
    conflict_res = client.put(
        "/api/v1/org/roles/R001",
        headers={**headers, "If-Match": '"1"'},
        json={"job_title": "Lead Financial Data Analyst", "reason": "Stale update attempt", "version": 1},
    )
    assert conflict_res.status_code == 409
    data = conflict_res.json()["detail"]
    assert data["code"] == "CONCURRENCY_CONFLICT"
    assert data["current_version"] == 2

    # Update with version in payload
    res3 = client.put(
        "/api/v1/org/roles/R001",
        headers=headers,
        json={"job_title": "Principal Financial Data Analyst", "reason": "Payload version update", "version": 2},
    )
    assert res3.status_code == 200
    assert res3.json()["version_id"] == 3


def test_mapping_direct_update_occ(client_and_session):
    client, Session = client_and_session
    headers = _login(client, "hr.finedge@rsf.local")

    # Get initial mapping details
    get_res = client.get("/api/v1/org/role-skill-mappings/PX-R001-S001", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["version_id"] == 1

    # Conflict with mismatched version
    conflict_res = client.put(
        "/api/v1/org/role-skill-mappings/PX-R001-S001",
        headers={**headers, "If-Match": '"99"'},
        json={"required_level": 5, "reason": "Stale mapping update", "version": 99},
    )
    assert conflict_res.status_code == 409
    assert conflict_res.json()["detail"]["code"] == "CONCURRENCY_CONFLICT"

    # Successful update with correct version
    update_res = client.put(
        "/api/v1/org/role-skill-mappings/PX-R001-S001",
        headers={**headers, "If-Match": '"1"'},
        json={"required_level": 5, "importance": "Critical", "reason": "Promote SQL to L5 Critical", "version": 1},
    )
    assert update_res.status_code == 200
    assert update_res.json()["version_id"] == 2
    assert update_res.json()["required_level"] == 5
    assert update_res.json()["importance"] == "Critical"


def test_skill_library_edit_occ(client_and_session):
    client, Session = client_and_session
    admin_headers = _login(client, "platform@rsf.local")

    # Edit skill S001 with correct version
    res = client.put(
        "/api/v1/skills/S001",
        headers={**admin_headers, "If-Match": '"1"'},
        json={
            "name": "Structured Query Language (SQL)",
            "definition": "Database querying and relational data manipulation",
            "category": "Technical",
            "skill_type": "Technical",
            "version": 1,
        },
    )
    assert res.status_code == 200

    # Conflicting edit with stale version 1
    conflict_res = client.put(
        "/api/v1/skills/S001",
        headers={**admin_headers, "If-Match": '"1"'},
        json={
            "name": "SQL Query Language",
            "definition": "Outdated definition",
            "category": "Technical",
            "skill_type": "Technical",
            "version": 1,
        },
    )
    assert conflict_res.status_code == 409
    assert conflict_res.json()["detail"]["code"] == "CONCURRENCY_CONFLICT"
