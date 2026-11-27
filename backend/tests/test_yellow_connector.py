from __future__ import annotations

import json
from datetime import datetime, timezone
import pytest
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import (
    DataSource,
    MarketJobPosting,
    DataChangeHistory,
)
from app.services.collection.connectors.yellow_connector import YellowConnector
from app.services.collection.connectors.registry import get_connector_for_source


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_yellow_connector_resolution():
    """Verify registry resolves Yellow connector for yellow domains and types."""
    source_by_type = DataSource(name="Yellow Source", domain="custom-ats.com", connector_type="yellow")
    conn1 = get_connector_for_source(source_by_type)
    assert isinstance(conn1, YellowConnector)

    source_by_domain = DataSource(name="Yello CRM", domain="jobs.yello.co", connector_type="")
    conn2 = get_connector_for_source(source_by_domain)
    assert isinstance(conn2, YellowConnector)


def test_yellow_connector_authorized_fetching_pagination_incremental(db: Session):
    """Verify authorized headers, pagination traversal, coverage, and incremental watermark."""
    connector = YellowConnector()
    source = DataSource(
        source_uid="SRC-YELLOW-TEST",
        name="Yellow Enterprise Talent Feed",
        domain="api.yello.co",
        base_url="https://api.yello.co",
        connector_type="yellow",
        status="APPROVED_PUBLIC",
        is_active=True,
    )

    call_log = []

    def mock_fetcher(url: str, headers: dict[str, str], timeout: float):
        call_log.append({"url": url, "headers": headers})
        # Check auth header
        assert "Authorization" in headers or "X-API-Key" in headers

        if "page=1" in url:
            body = json.dumps({
                "total": 4,
                "jobs": [
                    {
                        "id": "YEL-001",
                        "title": "Senior Backend Engineer",
                        "description": "Design distributed microservices with Python and FastAPI.",
                        "skills": ["Python", "FastAPI", "PostgreSQL"],
                        "posted_at": "2026-11-15T10:00:00Z"
                    },
                    {
                        "id": "YEL-002",
                        "title": "Data Engineer",
                        "description": "Build high-throughput ETL data pipelines.",
                        "skills": ["SQL", "Apache Spark", "Airflow"],
                        "posted_at": "2026-11-16T10:00:00Z"
                    }
                ]
            })
            return 200, body, {"content-type": "application/json"}
        elif "page=2" in url:
            body = json.dumps({
                "total": 4,
                "jobs": [
                    {
                        "id": "YEL-003",
                        "title": "Machine Learning Ops Engineer",
                        "description": "Deploy LLM and vision inference models to Kubernetes.",
                        "skills": ["Python", "Docker", "Kubernetes"],
                        "posted_at": "2026-11-17T10:00:00Z"
                    },
                    {
                        "id": "YEL-004",
                        "title": "Full Stack Developer",
                        "description": "Build Next.js web applications and REST APIs.",
                        "skills": ["TypeScript", "React", "Next.js"],
                        "posted_at": "2026-11-18T10:00:00Z"
                    }
                ]
            })
            return 200, body, {"content-type": "application/json"}
        else:
            return 200, json.dumps({"total": 4, "jobs": []}), {"content-type": "application/json"}

    res = connector.collect(
        db,
        source,
        fetcher=mock_fetcher,
        max_pages=3,
        since_timestamp=datetime(2026, 11, 1, tzinfo=timezone.utc),
    )

    assert res.http_status == 200
    assert len(res.raw_items) == 4
    assert res.pages_fetched >= 2
    assert res.diagnostics["records_collected"] == 4
    assert res.diagnostics["total_available"] == 4
    assert res.diagnostics["coverage_percentage"] == 100.0
    assert res.diagnostics["coverage_satisfied"] is True
    # Verify watermark was passed in query
    assert any("updated_since=" in c["url"] for c in call_log)


def test_yellow_connector_retry_handling(db: Session):
    """Verify exponential backoff and retry handling on HTTP 429."""
    connector = YellowConnector()
    source = DataSource(
        source_uid="SRC-YELLOW-RATE",
        name="Yellow Rate Limit Test",
        domain="api.yello.co",
        base_url="https://api.yello.co",
        connector_type="yellow",
    )

    attempts = {"count": 0}

    def flaky_fetcher(url: str, headers: dict[str, str], timeout: float):
        attempts["count"] += 1
        if attempts["count"] == 1:
            return 429, "Rate limit exceeded", {"retry-after": "0.1"}
        return 200, json.dumps({"total": 1, "jobs": [{"id": "RETRY-1", "title": "QA Engineer"}]}), {}

    res = connector.collect(db, source, fetcher=flaky_fetcher, max_pages=1)
    assert res.http_status == 200
    assert len(res.raw_items) == 1
    assert attempts["count"] == 2


def test_yellow_ingestion_and_never_overwrite_client_data(db: Session):
    """Verify storing validated records into PostgreSQL, deduplication, and client data protection."""
    connector = YellowConnector()

    # Find or create a test DataSource in DB
    source = db.execute(select(DataSource).where(DataSource.source_uid == "SRC-YELLOW-UAT")).scalar_one_or_none()
    if not source:
        source = DataSource(
            source_uid="SRC-YELLOW-UAT",
            name="Yellow Test Ingestion Source",
            domain="yello.co",
            base_url="https://api.yello.co",
            country_code="US",
            language_code="en",
            category_slug="recruitment_platforms",
            connector_type="yellow",
            status="APPROVED_PUBLIC",
            is_active=True,
        )
        db.add(source)
        db.commit()

    test_ext_id = "YELLO-CLIENT-PROTECT-999"

    # Cleanup any old test record
    old = db.execute(select(MarketJobPosting).where(MarketJobPosting.external_posting_id == test_ext_id)).scalar_one_or_none()
    if old:
        db.execute(text("DELETE FROM market_posting_skills WHERE posting_id = :pid"), {"pid": old.id})
        db.delete(old)
        db.commit()

    # 1. First Ingestion: creates record
    records = [
        {
            "external_posting_id": test_ext_id,
            "raw_title": "Original Client Job Title",
            "description": "Original JD",
            "department": "Engineering",
            "location": "Global",
            "extracted_skills": ["Python", "FastAPI"],
        }
    ]
    ingest_res1 = connector.ingest_records(db, source, records)
    assert ingest_res1["created"] == 1

    # Verify saved in PostgreSQL
    saved = db.execute(select(MarketJobPosting).where(MarketJobPosting.external_posting_id == test_ext_id)).scalar_one_or_none()
    assert saved is not None
    assert saved.raw_title == "Original Client Job Title"

    # 2. Simulate Client Customization: Client edits canonical role & marks customized
    saved.canonical_role = "Customized Principal Role"
    saved.quality_breakdown_json = {"client_customized": True, "notes": "Hand-tuned by HR Admin"}
    db.commit()

    # 3. Second Ingestion from external sync: attempts to overwrite
    incoming_update = [
        {
            "external_posting_id": test_ext_id,
            "raw_title": "Overwriting Remote Title",
            "canonical_role": "Generic Role Overwrite",
            "description": "Overwriting JD",
            "extracted_skills": ["Java"],
        }
    ]
    ingest_res2 = connector.ingest_records(db, source, incoming_update)
    assert ingest_res2["preserved_client_records"] == 1

    # Check database: Client role must remain customized!
    db.refresh(saved)
    assert saved.canonical_role == "Customized Principal Role", "Client data was silently overwritten!"
    assert saved.quality_breakdown_json.get("client_customized") is True

    # Check audit history:
    change_history = db.execute(
        select(DataChangeHistory).where(
            DataChangeHistory.entity_id == str(saved.id),
            DataChangeHistory.change_type == "client_preserved",
        )
    ).scalar_one_or_none()
    assert change_history is not None
    assert "Preserved client-customized" in change_history.reason

    # Cleanup
    db.execute(text("DELETE FROM market_posting_skills WHERE posting_id = :pid"), {"pid": saved.id})
    db.delete(saved)
    db.commit()
