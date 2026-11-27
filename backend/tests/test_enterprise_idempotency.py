"""Unit and integration tests for Idempotency Protection Middleware."""
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.importer import run_import
from app.main import app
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


def test_idempotent_post_replays_cached_response(client_and_session):
    client, Session = client_and_session
    headers = _login(client, "hr.finedge@rsf.local")
    idempotency_key = f"test-key-{uuid.uuid4()}"

    payload = {
        "job_role": "Financial Data Analyst",
        "canonical_role_id": "OFFICIAL-R001",
    }

    # First request
    res1 = client.post(
        "/api/v1/frameworks/generate",
        headers={**headers, "Idempotency-Key": idempotency_key},
        json=payload,
    )
    assert res1.status_code == 200
    data1 = res1.json()
    assert "framework_pixel_id" in data1

    # Second request with identical payload and key -> Replays cached response
    res2 = client.post(
        "/api/v1/frameworks/generate",
        headers={**headers, "Idempotency-Key": idempotency_key},
        json=payload,
    )
    assert res2.status_code == 200
    assert res2.headers.get("X-Idempotent-Replay") == "true"
    assert res2.json() == data1


def test_idempotent_mismatched_payload_fails(client_and_session):
    client, Session = client_and_session
    headers = _login(client, "hr.finedge@rsf.local")
    idempotency_key = f"test-key-{uuid.uuid4()}"

    # First request
    res1 = client.post(
        "/api/v1/frameworks/generate",
        headers={**headers, "Idempotency-Key": idempotency_key},
        json={"job_role": "Financial Data Analyst", "canonical_role_id": "OFFICIAL-R001"},
    )
    assert res1.status_code == 200

    # Second request with SAME key but DIFFERENT payload -> 422
    res2 = client.post(
        "/api/v1/frameworks/generate",
        headers={**headers, "Idempotency-Key": idempotency_key},
        json={"job_role": "Backend Developer", "canonical_role_id": "OFFICIAL-R004"},
    )
    assert res2.status_code == 422
    assert res2.json()["code"] == "IDEMPOTENCY_PAYLOAD_MISMATCH"
