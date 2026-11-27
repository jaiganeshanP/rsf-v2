import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.provider import (
    OpenAICompatibleLLMProvider,
    RoleGenerationInput,
    StubLLMProvider,
    _resolve_template_for_role,
    get_llm_provider,
    resolve_ai_config,
)
from app.config import get_settings
from app.main import app
from app.models import FrameworkApproval, GeneratedFramework, User
from app.services.admin_portal import decide_framework_approval
from app.services.framework_generator import generate_role_framework


@pytest.fixture
def client():
    return TestClient(app)


@pytest.mark.skipif(__import__("os").environ.get("RUN_LIVE_AI_TESTS") != "1", reason="Live AI checks run explicitly; see live verification report")
def test_ai_provider_precedence_and_minimal_invocation():
    """Verify the configured provider with a real minimal AI invocation."""
    get_settings.cache_clear()
    cfg = resolve_ai_config()
    assert cfg["provider"] in ("openrouter", "openai", "openai_compatible", "ollama", "local_gguf")
    assert cfg["base_url"].startswith(("https://openrouter.ai", "http://127.0.0.1", "http://localhost"))
    assert bool(cfg["model"]) is True
    assert bool(cfg["api_key"]) is True
    # Ensure no credentials leaked in repr or url
    assert "sk-" not in cfg["base_url"]

    provider = get_llm_provider()
    assert isinstance(provider, OpenAICompatibleLLMProvider)
    # Minimal 1-token auth test
    result = provider.test_auth_and_minimal_response()
    assert result["status"] == "authenticated"
    assert result["status_code"] == 200
    assert len(result["response_sample"]) > 0


def test_generation_order_existing_approved_framework(db_session: Session):
    """Step 1 in Generation Order: Existing approved framework is retrieved first."""
    res = generate_role_framework(db_session, job_role="Financial Data Analyst")
    assert res["status"] == "ok"
    assert res["framework_pixel_id"] is not None
    assert len(res["framework"]) > 0
    # Verified KB / approved framework publication
    first_skill = res["framework"][0]
    assert first_skill["origin"] == "knowledge_base"
    assert any("approved framework" in a.lower() or "knowledge base" in a.lower() for a in res["validation"]["assumptions"])


def test_generation_order_verified_occupational_template(db_session: Session):
    """Step 2 in Generation Order: Verified competency and skill evidence from approved catalog templates."""
    # Food Quality Control Officer is an approved catalog template without prior approval
    res = generate_role_framework(db_session, job_role="Food Quality Control Officer")
    assert res["status"] == "ok"
    assert res["framework_pixel_id"].startswith(("TEMP-FW-", "FW-", "PX-"))
    assert len(res["framework"]) >= 5
    skill_names = [s["skill_name"] for s in res["framework"]]
    assert any("GMP" in name or "Testing" in name or "LIMS" in name for name in skill_names)


def test_software_engineer_alias_resolution(db_session: Session):
    """Verify that Software Engineer resolves cleanly to approved engineering template."""
    res = generate_role_framework(db_session, job_role="Software Engineer")
    assert res["status"] == "ok"
    assert len(res["framework"]) >= 5
    assert res["framework"][0]["role_name"] in ("Software Development Engineer", "Software Engineer")


def test_canonical_role_id_consistency_official(db_session: Session):
    """Verify canonical role ID OFFICIAL-R001 is accepted and used consistently."""
    res = generate_role_framework(
        db_session,
        job_role="Financial Data Analyst",
        canonical_role_id="OFFICIAL-R001",
    )
    assert res["status"] == "ok"
    assert len(res["framework"]) == 12
    assert res["role_summary"]["role_name"] == "Financial Data Analyst"


def test_canonical_role_id_consistency_mapping(db_session: Session):
    """Verify canonical role ID CAN-FIN-CFO is accepted and used consistently."""
    res = generate_role_framework(
        db_session,
        job_role="Chief Financial Officer",
        canonical_role_id="CAN-FIN-CFO",
    )
    assert res["status"] == "ok"
    assert len(res["framework"]) > 0
    assert "Chief Financial Officer" in res["framework"][0]["role_name"]


def test_tenant_isolation_and_public_catalog_access(client: TestClient):
    """Public unauthenticated callers must access public catalog roles cleanly."""
    resp = client.post("/api/v1/frameworks/generate", json={"job_role": "Food Safety Officer"})
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] == "ok"
    assert len(data["framework"]) >= 5
    assert not any(row.get("source_company_id") for row in data["framework"])
    denied = client.post("/api/v1/frameworks/generate", json={"job_role": "Financial Data Analyst", "canonical_role_id": "OFFICIAL-R001"})
    assert denied.status_code == 404


def test_industry_disambiguation(db_session: Session):
    """Role spanning multiple industries disambiguates cleanly when industry is provided."""
    res = generate_role_framework(
        db_session,
        job_role="Backend Developer",
        industry="Banking & Financial Services",
    )
    assert res["status"] == "ok"
    assert len(res["framework"]) > 0
    assert "Backend Developer" in res["framework"][0]["role_name"]


def test_insufficient_evidence_never_fabricates_market_stats(db_session: Session):
    """When real market postings are below threshold, statistics must be Insufficient data."""
    res = generate_role_framework(db_session, job_role="Food Safety Officer")
    assert res["status"] == "ok"
    for skill in res["framework"]:
        # Never fabricate fake posting counts or trend ratios
        assert skill["trend_ratio"] is None
        assert skill["skill_trend"] in ("Insufficient data", "Current", "Emerging", "Declining")


def test_unlisted_role_clear_error_and_review_option(client: TestClient, monkeypatch):
    """Unlisted roles without approved template produce clear 503 distinguishing failure mode when offline."""
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider", StubLLMProvider)
    resp = client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Galactic Asteroid Mining Coordinator"},
    )
    assert resp.status_code == 503
    detail = resp.json().get("detail", "")
    assert "No approved role template found" in detail or "AI provider" in detail or "offline provider" in detail
    assert "manual" in detail.lower() or "review" in detail.lower()


def test_approval_workflow_lifecycle(db_session: Session):
    """Step 4 & 5: HR/Admin validation approves framework and publishes it for future retrieval."""
    # 1. Generate framework
    res = generate_role_framework(db_session, job_role="Food Safety Officer")
    pixel_id = res["framework_pixel_id"]

    # 2. Find admin user
    admin = db_session.execute(
        select(User).where(User.role.in_(["super_admin", "platform_admin"]))
    ).scalars().first()
    assert admin is not None

    # 3. Decide approval -> Approve
    decision = decide_framework_approval(
        db=db_session,
        pixel_id=pixel_id,
        decision="Approved",
        reviewer_user_id=admin.id,
        decision_note="Validated Food Safety Officer occupational standards.",
    )
    assert decision["approval_status"] == "Approved"
    assert decision["approval_id"].startswith("APR-")

    # 4. Subsequent generation immediately serves the approved publication
    res2 = generate_role_framework(db_session, job_role="Food Safety Officer")
    assert res2["status"] == "ok"
    assert res2["framework_pixel_id"] == pixel_id
    assert res2["framework"][0]["approval_id"] == decision["approval_id"]
    assert res2["framework"][0]["validation_status"] == "Approved"


def test_submit_manual_review_queue(client: TestClient):
    """Verify that unlisted roles can be submitted to the review queue."""
    resp = client.post(
        "/api/v1/universal/review-queue",
        json={
            "submitted_title": "Quantum Algorithm Architect",
            "context": {"domain": "Quantum Computing", "industry": "Deep Tech"},
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["status"] == "submitted"
    assert data["queue_id"].startswith("REV-")
