"""Online transport is mocked; real CPU Ollama checks have separate evidence."""
import json
from unittest.mock import Mock

import httpx
import pytest
from pydantic import ValidationError
from sqlalchemy import select

from app.ai.errors import GenerationError
from app.ai.provider import LLMSkillItemSchema, LLMRoleFrameworkSchema, OpenAICompatibleLLMProvider, RoleGenerationInput, resolve_ai_config
from app.config import Settings
from app.models import GeneratedFramework, ValidatedRoleSkill
from app.services.canonical_role_engine import resolve_role_input
from tests.test_framework_generator import gen_client
from tests.test_provider_generation_safety import db_for


def draft():
    return {"canonical_role": "Manufacturing Production Foreman", "domain": "Manufacturing & Production", "industry": "Industrial Manufacturing", "skills": [
        {"skill_name": name, "definition": "Coordinate safe, precise production activities during each shift.", "required_proficiency": 3}
        for name in ["Production Shift Planning", "Machine Safety Inspection", "Manufacturing Quality Control", "Shop Floor Scheduling", "Production Incident Response"]
    ]}


def local_provider():
    return OpenAICompatibleLLMProvider(api_key="", base_url="http://127.0.0.1:11434/v1", model="qwen2.5:1.5b", timeout=120, max_retries=1, max_tokens=512)


@pytest.mark.parametrize("provider_name", ["ollama", "local", "localai"])
def test_dedicated_local_resolution_ignores_stale_cloud_defaults(monkeypatch, provider_name):
    settings = Settings(_env_file=None, ai_provider=provider_name, ai_base_url="https://openrouter.ai/api/v1", ai_model="google/gemini-2.5-flash", ollama_base_url="http://127.0.0.1:11434/v1", ollama_model="qwen2.5:1.5b", ai_max_tokens=4096, ai_max_retries=3)
    monkeypatch.setattr("app.ai.provider.get_settings", lambda: settings)
    config = resolve_ai_config()
    assert config["base_url"] == "http://127.0.0.1:11434/v1"
    assert config["model"] == "qwen2.5:1.5b"
    assert config["api_key"] == "ollama-local"
    assert config["max_tokens"] == 4096
    assert config["max_retries"] == 1


def test_foreman_requires_four_choices_before_any_provider_call(gen_client, monkeypatch):
    call = Mock(side_effect=AssertionError("Ambiguous title must not call a provider"))
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider", call)
    response = gen_client.post("/api/v1/frameworks/generate", json={"job_role": "foreman"})
    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "clarification_needed"
    assert result["clarification"]["type"] == "ambiguous_role"
    assert len(result["clarification"]["candidates"]) == 4
    assert result["framework"] == []
    call.assert_not_called()


@pytest.mark.parametrize("selection", [False, True])
def test_foreman_context_or_selected_id_generates_pending_draft(gen_client, monkeypatch, selection):
    p = local_provider()
    def invoke(url, **kwargs):
        body = kwargs["json"]
        assert "Authorization" not in kwargs["headers"]
        assert body["max_tokens"] == 512
        assert kwargs["timeout"] == 120
        context = json.loads(body["messages"][1]["content"])
        assert context["job_role"] == "Manufacturing Production Foreman"
        assert context["allow_unverified_proposals"] is True
        assert "Cover the occupation's responsibilities" in body["messages"][0]["content"]
        return httpx.Response(200, request=httpx.Request("POST", url), json={"choices":[{"message":{"content":json.dumps([draft()])}}]})
    monkeypatch.setattr("app.ai.provider.httpx.post", invoke)
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider", lambda:p)
    payload = {"job_role": "foreman", "industry": "Industrial Manufacturing"}
    if selection:
        payload.update(job_role="Manufacturing Production Foreman", canonical_role_id="CAN-AMB-FOREMAN-MFG")
    response = gen_client.post("/api/v1/frameworks/generate", json=payload)
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["role_summary"]["canonical_role_id"] == "CAN-AMB-FOREMAN-MFG"
    assert result["source_mode"] == "llm_fallback"
    assert result["validation"]["codes"] == ["insufficient_evidence"]
    assert len(result["framework"]) == 5
    for row in result["framework"]:
        assert row["approval_id"] is None
        assert row["validation_status"] == "Needs Review"
        assert row["origin"] == "llm_suggested"
        assert row["market_frequency"] is None
        assert row["confidence_score"] is None
        assert row["trend_ratio"] is None
    handle, db = db_for(gen_client)
    try:
        record = db.scalar(select(GeneratedFramework).where(GeneratedFramework.pixel_id == result["framework_pixel_id"]))
        assert record.approval_id is None
        assert len(db.scalars(select(ValidatedRoleSkill).where(ValidatedRoleSkill.framework_pixel_id == record.pixel_id)).all()) == 5
    finally:
        handle.close()


@pytest.mark.parametrize("failure,code,status", [
    ("connection", "ai_unavailable", 503), ("timeout", "ai_unavailable", 503),
    ("model", "model_unavailable", 503), ("invalid", "invalid_model_output", 502),
])
def test_provider_failures_have_machine_codes_and_never_masquerade_as_offline(gen_client, monkeypatch, failure, code, status):
    p=local_provider()
    calls=[]
    def invoke(url, **kwargs):
        calls.append(url)
        request=httpx.Request("POST",url)
        if failure == "connection": raise httpx.ConnectError("test", request=request)
        if failure == "timeout": raise httpx.ReadTimeout("test", request=request)
        if failure == "model": return httpx.Response(404,request=request)
        return httpx.Response(200,request=request,json={"choices":[{"message":{"content":"not JSON"}}]})
    monkeypatch.setattr("app.ai.provider.httpx.post",invoke)
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider",lambda:p)
    response=gen_client.post("/api/v1/frameworks/generate",json={"job_role":"Subsea Acoustic Calibration Specialist"})
    assert response.status_code == status, response.text
    assert response.json()["code"] == code
    assert response.json()["type"] == "urn:problem-type:"+code
    assert "offline provider" not in response.json()["detail"]
    assert len(calls) == 1


@pytest.mark.parametrize("proficiency", [0,6,99,True,"Expert",3.5])
def test_proficiency_is_validated_without_clamping(proficiency):
    with pytest.raises(ValidationError):
        LLMSkillItemSchema(skill_name="Production Planning",definition="Plan production activities.",required_proficiency=proficiency)


def test_schema_requires_skills_and_definition():
    with pytest.raises(ValidationError): LLMRoleFrameworkSchema.model_validate({"message":"hello"})
    with pytest.raises(ValidationError): LLMSkillItemSchema(skill_name="Safety",required_proficiency=3)


@pytest.mark.parametrize("claim", ["Supported by 98% of employers", "See https://made-up.example/source", "Approval APR-FABRICATED", "Supported by 500 job postings"])
def test_model_cannot_invent_evidence_claims(monkeypatch, claim):
    p=local_provider();output=draft();output["skills"][0]["definition"]=claim
    monkeypatch.setattr(p,"_call_chat_completions",lambda *a:output)
    with pytest.raises(GenerationError) as error:
        p.generate_role_framework(RoleGenerationInput(job_role="Foreman",allow_unverified_proposals=True))
    assert error.value.code == "invalid_model_output"


@pytest.mark.parametrize("invalid", ["short", "duplicates", "blank"])
def test_local_draft_cannot_silently_persist_too_few_competencies(gen_client, monkeypatch, invalid):
    p=local_provider();output=draft()
    if invalid=="short": output["skills"]=output["skills"][:4]
    if invalid=="duplicates": output["skills"][1]["skill_name"]=output["skills"][0]["skill_name"]
    if invalid=="blank": output["skills"][0]["definition"]="     "
    monkeypatch.setattr(p,"_call_chat_completions",lambda *args:output)
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider",lambda:p)
    response=gen_client.post("/api/v1/frameworks/generate",json={"job_role":"foreman","industry":"Industrial Manufacturing"})
    assert response.status_code==502,response.text
    assert response.json()["code"]=="invalid_model_output"
