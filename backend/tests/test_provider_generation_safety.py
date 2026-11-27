import json
from datetime import date
from unittest.mock import Mock

import httpx
import pytest
from fastapi import HTTPException
from sqlalchemy import select

from app.ai.provider import OpenAICompatibleLLMProvider, RoleGenerationInput, StubLLMProvider, resolve_ai_config
from app.config import Settings
from app.models import FrameworkApproval, GeneratedFramework, User, ValidatedRoleSkill
from app.services.admin_portal import decide_framework_approval
from app.services.framework_generator import generate_role_framework
from app.services.manual_framework import ManualFrameworkRequest, submit_manual_framework
from tests.test_framework_generator import gen_client


def provider():
    return OpenAICompatibleLLMProvider(api_key="test-key", base_url="https://openrouter.ai/api/v1", model="google/gemini-2.5-flash", max_retries=1)


def test_env_precedence_and_working_directory(tmp_path, monkeypatch):
    root, backend = tmp_path / "root.env", tmp_path / "backend.env"
    root.write_text("AI_PROVIDER=stub\nAI_MODEL=root-model\n")
    backend.write_text("AI_PROVIDER=openrouter\nAI_MODEL=backend-model\n")
    for key in ("AI_PROVIDER", "AI_MODEL"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.chdir(tmp_path)
    assert Settings(_env_file=(root, backend)).ai_model == "backend-model"
    monkeypatch.setenv("AI_MODEL", "process-model")
    settings = Settings(_env_file=(root, backend))
    assert settings.ai_provider == "openrouter"
    assert settings.ai_model == "process-model"
    assert Settings(ai_model="explicit-model", _env_file=(root, backend)).ai_model == "explicit-model"


def test_openrouter_explicit_overrides(monkeypatch):
    settings = Settings(_env_file=None, ai_provider="openrouter", ai_model="explicit-model", openrouter_model="router-model", ai_base_url="https://gateway.example/v1", openrouter_base_url="https://openrouter.ai/api/v1", openrouter_api_key="router-key", ai_api_key="generic-key")
    monkeypatch.setattr("app.ai.provider.get_settings", lambda: settings)
    result = resolve_ai_config()
    assert result["model"] == "explicit-model"
    assert result["base_url"] == "https://gateway.example/v1"
    assert result["api_key"] == "router-key"


@pytest.mark.parametrize("code", [401, 402, 403, 404, 429, 500, 503])
def test_provider_failures_never_fake_success(monkeypatch, code):
    def post(url, **kwargs):
        return httpx.Response(code, request=httpx.Request("POST", url), json={"error": "unavailable"})
    monkeypatch.setattr("app.ai.provider.httpx.post", post)
    with pytest.raises(httpx.HTTPStatusError) as error:
        provider().test_auth_and_minimal_response()
    assert error.value.response.status_code == code
    with pytest.raises(HTTPException) as error:
        provider().generate_role_framework(RoleGenerationInput(job_role="Food Safety Officer", evidence_skills=("HACCP",)))
    assert error.value.status_code == 503
    assert "test-key" not in str(error.value.detail)


def test_online_adapter_supplies_evidence_and_parses_response(monkeypatch):
    def post(url, **kwargs):
        prompt = json.loads(kwargs["json"]["messages"][1]["content"])
        assert prompt["evidence_skills"] == ["Pipe Pressure Testing"]
        assert kwargs["json"]["model"] == "google/gemini-2.5-flash"
        return httpx.Response(200, request=httpx.Request("POST", url), json={"choices": [{"message": {"content": json.dumps({"canonical_role": "Plumber", "skills": [{"skill_name": "Pipe Pressure Testing", "definition": "Test installed piping for leaks.", "required_proficiency": 3}]})}}]})
    monkeypatch.setattr("app.ai.provider.httpx.post", post)
    output = provider().generate_role_framework(RoleGenerationInput(job_role="Plumber", evidence_skills=("Pipe Pressure Testing",)))
    assert output.skills[0].skill_name == "Pipe Pressure Testing"


def db_for(client):
    from app.database import get_db
    from app.main import app
    generator = app.dependency_overrides[get_db]()
    return generator, next(generator)


def test_unknown_role_without_evidence_is_an_unverified_draft(gen_client, monkeypatch):
    from app.ai.provider import GeneratedSkillProposal, RoleGenerationOutput
    p = provider()
    call = Mock(return_value=RoleGenerationOutput("Subsea Acoustic Calibration Specialist", "Marine Engineering", "Marine Services", "test", "test", [],
        [GeneratedSkillProposal("Acoustic Sensor Calibration", "Technical Methods", "Calibrate subsea acoustic sensors using traceable procedures.", "Competent", 3)]))
    monkeypatch.setattr(p, "generate_role_framework", call)
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider", lambda: p)
    response = gen_client.post("/api/v1/frameworks/generate", json={"job_role": "Subsea Acoustic Calibration Specialist"})
    assert response.status_code == 200, response.text
    assert call.call_args.args[0].allow_unverified_proposals is True
    assert response.json()["validation"]["codes"] == ["unknown_role", "insufficient_evidence"]
    row = response.json()["framework"][0]
    assert row["validation_status"] == "Needs Review"
    assert row["approval_id"] is None
    assert row["market_frequency"] is None
    assert row["market_evidence"] == []


def test_unknown_role_offline_clear_error(gen_client, monkeypatch):
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider", StubLLMProvider)
    response = gen_client.post("/api/v1/frameworks/generate", json={"job_role": "Galactic Asteroid Mining Coordinator"})
    assert response.status_code == 503
    assert "offline provider" in response.json()["detail"]
    assert "manual" in response.json()["detail"]


def test_missing_credentials_clear_error(gen_client, monkeypatch):
    p = provider()
    p.api_key = ""
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider", lambda: p)
    response = gen_client.post("/api/v1/frameworks/generate", json={"job_role": "Galactic Asteroid Mining Coordinator"})
    assert response.status_code == 503
    assert "credentials missing" in response.json()["detail"]


def test_catalog_precedes_provider_and_never_fabricates_statistics(gen_client, monkeypatch):
    call = Mock(side_effect=AssertionError("Catalog must precede AI"))
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider", call)
    response = gen_client.post("/api/v1/frameworks/generate", json={"job_role": "Food Safety Officer"})
    assert response.status_code == 200, response.text
    for row in response.json()["framework"]:
        assert row["approval_id"] is None
        assert row["trend_ratio"] is None
        assert row["validation_status"] == "Needs Review"
    call.assert_not_called()


def test_manual_review_approve_retrieve_reject(gen_client):
    response = gen_client.post("/api/v1/frameworks/manual-review", json={
        "job_role": "Pressure Vessel Inspector", "domain": "Inspection", "industry": "Manufacturing",
        "skills": [{"skill_name": "Vessel Inspection", "definition": "Inspect vessel integrity using supplied standards.", "required_proficiency": 3, "evidence_reference": "Submitted employer inspection standard section 3"}],
    })
    assert response.status_code == 201, response.text
    pixel_id = response.json()["framework_pixel_id"]
    assert response.json()["approval_status"] == "Pending Review"
    response = gen_client.post(f"/api/v1/admin/frameworks/{pixel_id}/decision", json={"decision": "Approved", "decision_note": "Reviewed submitted employer standard"})
    assert response.status_code == 200, response.text
    approval_id = response.json()["approval_id"]
    result = gen_client.post("/api/v1/frameworks/generate", json={"job_role": "Pressure Vessel Inspector"})
    assert result.status_code == 200, result.text
    assert result.json()["framework_pixel_id"] == pixel_id
    assert result.json()["framework"][0]["approval_id"] == approval_id
    assert result.json()["framework"][0]["validation_status"] == "Approved"
    handle, db = db_for(gen_client)
    try:
        row = db.scalar(select(ValidatedRoleSkill).where(ValidatedRoleSkill.framework_pixel_id == pixel_id))
        assert row.validation_status == "Approved"
        snapshot = json.dumps(db.scalar(select(GeneratedFramework).where(GeneratedFramework.pixel_id == pixel_id)).response_json, sort_keys=True)
        gen_client.post("/api/v1/frameworks/generate", json={"job_role": "Pressure Vessel Inspector"})
        db.expire_all()
        assert json.dumps(db.scalar(select(GeneratedFramework).where(GeneratedFramework.pixel_id == pixel_id)).response_json, sort_keys=True) == snapshot
    finally:
        handle.close()
    assert gen_client.post(f"/api/v1/admin/frameworks/{pixel_id}/decision", json={"decision": "Rejected"}).status_code == 200
    handle, db = db_for(gen_client)
    try:
        record = db.scalar(select(GeneratedFramework).where(GeneratedFramework.pixel_id == pixel_id))
        assert record.approval_id is None
        assert record.response_json["framework"][0]["validation_status"] == "Needs Review"
    finally:
        handle.close()


def test_manual_submission_requires_evidence(gen_client):
    response = gen_client.post("/api/v1/frameworks/manual-review", json={"job_role": "Inspector", "domain": "Inspection", "industry": "Manufacturing", "skills": [{"skill_name": "Inspection", "definition": "Inspect equipment for hazards.", "required_proficiency": 3}]})
    assert response.status_code == 422


def test_unapproved_or_wrong_canonical_publication_not_reused(gen_client):
    handle, db = db_for(gen_client)
    try:
        result = generate_role_framework(db, job_role="Food Safety Officer")
        fw = db.scalar(select(GeneratedFramework).where(GeneratedFramework.pixel_id == result["framework_pixel_id"]))
        fw.approval_id = "APR-FORGED"
        db.commit()
        next_result = generate_role_framework(db, job_role="Food Safety Officer")
        assert next_result["framework_pixel_id"] != fw.pixel_id
        admin = db.scalar(select(User).where(User.role == "platform_admin"))
        decide_framework_approval(db, pixel_id=fw.pixel_id, decision="Approved", reviewer_user_id=admin.id)
        fw.canonical_role_id = "UNRELATED-CANONICAL-ID"
        fw.role_name = "Financial Data Analyst"
        db.commit()
        next_result = generate_role_framework(db, job_role="Financial Data Analyst", canonical_role_id="OFFICIAL-R001")
        assert next_result["framework_pixel_id"] != fw.pixel_id
    finally:
        handle.close()


@pytest.mark.parametrize("unsupported", [False, True])
def test_evidence_backed_online_generation_and_unsupported_skill_rejection(gen_client, monkeypatch, unsupported):
    from app.models import MarketSource, MarketJobPosting, MarketPostingSkill
    handle, db = db_for(gen_client)
    try:
        source = MarketSource(name="Controlled evidence fixture", source_type="job_board")
        db.add(source)
        db.flush()
        posting = MarketJobPosting(source_id=source.id, external_posting_id="fixture-1", dedup_hash="fixture-1", canonical_role="Plumber", industry="Construction", geography="Global", posted_date=date(2026, 5, 1), raw_title="Plumber", source_url="https://fixture.invalid/posting/1", jd_text="Inspect installed pipes for leaks with Pipe Pressure Testing.")
        db.add(posting)
        db.flush()
        db.add(MarketPostingSkill(posting_id=posting.id, skill_name_normalized="Pipe Pressure Testing"))
        db.commit()
    finally:
        handle.close()
    p = provider()
    def post(url, **kwargs):
        prompt = json.loads(kwargs["json"]["messages"][1]["content"])
        assert "Pipe Pressure Testing" in prompt["evidence_skills"]
        return httpx.Response(200, request=httpx.Request("POST", url), json={"choices": [{"message": {"content": json.dumps({"canonical_role": "Plumber", "skills": [{"skill_name": "Alien Fusion" if unsupported else "Pipe Pressure Testing", "definition": "Test installed pipes for leaks.", "required_proficiency": 3}]})}}]})
    monkeypatch.setattr("app.ai.provider.httpx.post", post)
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider", lambda: p)
    response = gen_client.post("/api/v1/frameworks/generate", json={"job_role": "Plumber", "domain": "Skilled Trades", "industry": "Construction"})
    assert response.status_code == (422 if unsupported else 200), response.text
    if not unsupported:
        row = response.json()["framework"][0]
        assert row["skill_name"] == "Pipe Pressure Testing"
        assert row["approval_id"] is None
        assert row["validation_status"] == "Needs Review"
        assert row["trend_ratio"] is None


def test_tenant_owned_publication_does_not_leak(gen_client):
    from app.models import Company
    handle, db = db_for(gen_client)
    try:
        companies = db.scalars(select(Company).limit(2)).all()
        owner = User(email="fixture-owner@example.org", full_name="Owner", hashed_password="test-only", role="employee", company_id=companies[0].id, is_active=True)
        other = User(email="fixture-other@example.org", full_name="Other", hashed_password="test-only", role="employee", company_id=companies[1].id, is_active=True)
        db.add_all([owner, other])
        db.flush()
        payload = ManualFrameworkRequest(job_role="Pressure Vessel Inspector", domain="Inspection", industry="Manufacturing", skills=[dict(skill_name="Vessel Inspection", definition="Inspect vessel integrity against standards.", required_proficiency=3, evidence_reference="Submitted employer standard section 3")])
        result = submit_manual_framework(db, payload, owner)
        admin = db.scalar(select(User).where(User.role == "platform_admin"))
        decide_framework_approval(db, pixel_id=result["framework_pixel_id"], decision="Approved", reviewer_user_id=admin.id)
        own_result = generate_role_framework(db, job_role=payload.job_role, created_by_user_id=owner.id)
        assert own_result["framework_pixel_id"] == result["framework_pixel_id"]
        for actor in [None, other.id]:
            with pytest.raises(HTTPException):
                generate_role_framework(db, job_role=payload.job_role, created_by_user_id=actor, llm_provider=StubLLMProvider())
    finally:
        handle.close()


def test_publication_context_filters_do_not_reuse_wrong_variant(gen_client):
    handle, db = db_for(gen_client)
    try:
        result = generate_role_framework(db, job_role="Food Safety Officer", industry="Food Processing", seniority="Senior")
        admin = db.scalar(select(User).where(User.role == "platform_admin"))
        decide_framework_approval(db, pixel_id=result["framework_pixel_id"], decision="Approved", reviewer_user_id=admin.id)
        same = generate_role_framework(db, job_role="Food Safety Officer", industry="Food Processing", seniority="Senior")
        assert same["framework_pixel_id"] == result["framework_pixel_id"], (result["role_summary"], same["role_summary"])
        for context in [dict(industry="Retail", seniority="Senior"), dict(industry="Food Processing", seniority="Entry / Fresher")]:
            different = generate_role_framework(db, job_role="Food Safety Officer", **context)
            assert different["framework_pixel_id"] != result["framework_pixel_id"]
    finally:
        handle.close()
