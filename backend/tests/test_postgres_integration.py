import os
import uuid
from datetime import date, timedelta
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.database import get_db
from app.importer import run_import
from app.main import app
from app.models import Skill, SkillCanonicalIdentity, SkillIdentityTerm, User

WORKBOOK_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx"
)


@pytest.fixture()
def pg_client():
    test_db_url = (
        os.getenv("TEST_DATABASE_URL")
        or os.getenv("DATABASE_URL")
        or "postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap_test"
    ).strip()
    if not test_db_url:
        pytest.skip("TEST_DATABASE_URL not set; skipping live PostgreSQL integration test")

    alembic_cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(Path(__file__).resolve().parents[1] / "alembic"))
    original_database_url = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = test_db_url
    get_settings.cache_clear()
    alembic_cfg.set_main_option("sqlalchemy.url", test_db_url)
    command.upgrade(alembic_cfg, "head")

    engine = create_engine(test_db_url, pool_pre_ping=True, future=True)
    Session = sessionmaker(bind=engine, autocommit=False, autoflush=False)

    with Session() as db:
        # Existing shared suite data may include additional test organisations.
        # Import only into an unseeded DB; never swallow reconciliation exceptions.
        from app.models import JobRole, RoleSkillMapping, Skill
        if db.get(JobRole, "R001") is None:
            report = run_import(db, WORKBOOK_PATH)
            assert report.passed is True
        assert db.get(RoleSkillMapping, "PX-R001-S001").required_level == 4
        assert db.get(Skill, "S053").name == "Python 2"

    def override_db():
        with Session() as s:
            yield s

    app.dependency_overrides[get_db] = override_db
    try:
        client = TestClient(app)
        client.session_factory = Session
        yield client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
        if original_database_url is None:os.environ.pop("DATABASE_URL", None)
        else:os.environ["DATABASE_URL"] = original_database_url
        get_settings.cache_clear()


def test_postgres_end_to_end_signup_generate_and_market_trends(pg_client: TestClient):
    unique_email = f"pg-tester-{uuid.uuid4().hex[:8]}@example.com"
    signup = pg_client.post(
        "/api/v1/auth/signup",
        json={
            "email": unique_email,
            "full_name": "PG Integration Tester",
            "password": "securepassword123",
        },
    )
    assert signup.status_code == 201
    token = signup.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = pg_client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == unique_email

    # Ingest 60 postings across two periods for Financial Data Analyst
    postings = []
    for i in range(30):
        postings.append(
            {
                "external_posting_id": f"PG-P1-{i:03d}",
                "canonical_role": "Financial Data Analyst",
                "domain": "Data & Analytics",
                "industry": "Banking & Financial Services",
                "geography": "Canada",
                "posted_date": (date(2025, 11, 10) + timedelta(days=i * 3)).isoformat(),
                "skills": ["SQL", "Python"] if i < 20 else ["SQL"],
            }
        )
    for i in range(30):
        postings.append(
            {
                "external_posting_id": f"PG-P2-{i:03d}",
                "canonical_role": "Financial Data Analyst",
                "domain": "Data & Analytics",
                "industry": "Banking & Financial Services",
                "geography": "Canada",
                "posted_date": (date(2026, 5, 10) + timedelta(days=i * 3)).isoformat(),
                "skills": ["SQL", "Python"] if i < 28 else ["SQL"],
            }
        )

    # Elevate user to platform_admin for market datasets ingestion
    with pg_client.session_factory() as db:
        user = db.execute(select(User).where(User.email == unique_email)).scalar_one()
        user.role = "platform_admin"
        db.commit()

    ingest = pg_client.post(
        "/api/v1/market-datasets/postings",
        json={"source_name": "PG Feed", "source_type": "job_board", "postings": postings},
        headers=headers,
    )
    assert ingest.status_code == 201
    assert ingest.json()["inserted"] + ingest.json()["deduplicated"] == 60

    kb_gen = pg_client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Financial Data Analyst", "geography": "Canada"},
        headers=headers,
    )
    assert kb_gen.status_code == 200
    kb_body = kb_gen.json()
    assert kb_body["status"] == "ok"
    assert kb_body["source_mode"] == "kb_only"
    by_skill = {r["skill_name"]: r for r in kb_body["framework"]}
    assert by_skill["SQL"]["trend_ratio"] == 100.0
    assert by_skill["SQL"]["skill_trend"] == "Stable"
    assert by_skill["Python"]["trend_ratio"] == 80.0
    assert by_skill["Python"]["skill_trend"] == "Growing"

    hybrid_gen = pg_client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Linux Administrator"},
        headers=headers,
    )
    assert hybrid_gen.status_code == 200
    assert hybrid_gen.json()["source_mode"] in ("hybrid", "llm_fallback")

    llm_gen = pg_client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Enterprise Architecture Lead"},
        headers=headers,
    )
    assert llm_gen.status_code == 200
    llm_body = llm_gen.json()
    assert llm_body["source_mode"] == "llm_fallback"
    assert all(r["skill_trend"] == "Insufficient data" for r in llm_body["framework"])
    assert all(r["confidence_score"] is None for r in llm_body["framework"])


def test_postgres_global_identity_reservation_rejects_company_conflict(pg_client: TestClient):
    """The database trigger prevents a concurrent scope bypass, not only the API."""
    suffix = uuid.uuid4().hex[:10]
    global_id, company_id = f"IDG{suffix}", f"IDC{suffix}"
    key = f"identityguard{suffix}"
    with pg_client.session_factory() as db:
        db.add(Skill(id=global_id, name=f"Identity Guard {suffix}", definition="Global guard", category="Technical", skill_type="Technical", category_slug="technical_methods"))
        db.add(SkillCanonicalIdentity(skill_id=global_id, scope_key="global", normalized_name=key))
        db.add(SkillIdentityTerm(skill_id=global_id, scope_key="global", normalized_term=key))
        db.commit()

    with pg_client.session_factory() as db:
        db.add(Skill(id=company_id, name=f"Company Guard {suffix}", definition="Company guard", category="Technical", skill_type="Technical", category_slug="technical_methods"))
        db.add(SkillCanonicalIdentity(skill_id=company_id, scope_key="company:C001", normalized_name=f"company{key}"))
        db.add(SkillIdentityTerm(skill_id=company_id, scope_key="company:C001", normalized_term=key))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
