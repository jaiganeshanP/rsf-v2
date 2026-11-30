"""Unit and integration tests for Automated Data-Quality Engine."""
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
    Path(__file__).resolve().parents[1]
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


def test_quality_validate_valid_skill(client_and_session):
    client, _ = client_and_session
    payload = {
        "entity_type": "skill",
        "data": {
            "name": "Advanced Python Programming",
            "category": "Technical",
            "required_level": 4,
            "related_skills": ["S001"],
            "parent_skill_id": None,
        },
    }
    res = client.post("/api/v1/quality/validate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["is_valid"] is True
    assert data["quality_score"] == 100.0
    assert data["blocker_count"] == 0


def test_quality_validate_untrimmed_whitespace_blocker(client_and_session):
    client, _ = client_and_session
    payload = {
        "entity_type": "skill",
        "data": {
            "name": "  Python Data Analytics  ",
            "category": "Technical",
            "required_level": 3,
        },
    }
    res = client.post("/api/v1/quality/validate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["is_valid"] is False
    assert any(i["code"] == "UNTRIMMED_WHITESPACE" for i in data["issues"])
    assert data["quality_score"] < 100.0


def test_quality_validate_circular_prerequisites(client_and_session):
    client, _ = client_and_session
    payload = {
        "entity_type": "skill",
        "data": {
            "id": "S999",
            "name": "Recursive Skill",
            "category": "Technical",
            "parent_skill_id": "S999",
            "related_skills": ["S999"],
        },
    }
    res = client.post("/api/v1/quality/validate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["is_valid"] is False
    assert any(i["code"] == "CIRCULAR_SELF_PARENT" for i in data["issues"])


def test_quality_validate_orphan_mapping(client_and_session):
    client, _ = client_and_session
    payload = {
        "entity_type": "mapping",
        "data": {
            "role_id": "NON_EXISTENT_ROLE_999",
            "skill_id": "NON_EXISTENT_SKILL_999",
            "required_level": 7,  # invalid level
            "requirement_type": "InvalidType",
        },
    }
    res = client.post("/api/v1/quality/validate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["is_valid"] is False
    assert any(i["code"] == "ORPHAN_ROLE_REFERENCE" for i in data["issues"])
    assert any(i["code"] == "INVALID_PROFICIENCY_LEVEL" for i in data["issues"])
    assert any(i["code"] == "INVALID_REQUIREMENT_TYPE" for i in data["issues"])
