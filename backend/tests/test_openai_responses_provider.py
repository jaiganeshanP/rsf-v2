from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import httpx
import pytest

from app.ai.errors import GenerationError
from app.ai.provider import (
    _GLOBAL_AI_CACHE,
    _GLOBAL_CIRCUIT_BREAKER,
    OpenAICompatibleLLMProvider,
    OpenAIResponsesLLMProvider,
    ResilientLLMProvider,
    RoleGenerationInput,
    estimate_token_cost_usd,
    get_llm_provider,
    resolve_ai_config,
    resolve_fallback_ai_config,
)
from app.config import get_settings


def _sample_framework_json(role: str = "Cloud Security Architect") -> dict:
    return {
        "is_valid_occupation": True,
        "canonical_role": role,
        "domain": "Cybersecurity",
        "industry": "Technology",
        "assumptions": ["Standardized enterprise cloud security scope."],
        "skills": [
            {
                "skill_name": "Cloud IAM Architecture",
                "skill_category": "Technical Methods",
                "definition": "Design least-privilege identity and access controls across multi-cloud environments.",
                "required_level": "Advanced",
                "required_proficiency": 4,
            },
            {
                "skill_name": "Zero Trust Network Design",
                "skill_category": "Domain Expertise",
                "definition": "Implement micro-segmentation and continuous verification for distributed workloads.",
                "required_level": "Expert",
                "required_proficiency": 5,
            },
            {
                "skill_name": "Cloud Compliance Automation",
                "skill_category": "Governance & Risk",
                "definition": "Automate policy-as-code checks and continuous compliance monitoring across cloud accounts.",
                "required_level": "Competent",
                "required_proficiency": 3,
            },
            {
                "skill_name": "Incident Response & Forensics",
                "skill_category": "Security Operations",
                "definition": "Lead cloud security incident containment, root-cause analysis, and forensic evidence preservation.",
                "required_level": "Advanced",
                "required_proficiency": 4,
            },
            {
                "skill_name": "Infrastructure as Code Security",
                "skill_category": "Technical Methods",
                "definition": "Embed static security scanning and drift detection into Terraform and Kubernetes pipelines.",
                "required_level": "Competent",
                "required_proficiency": 3,
            },
        ],
    }


def test_openai_model_routing_luna_and_terra():
    provider = OpenAIResponsesLLMProvider(
        api_key="sk-test-key",
        model="gpt-6-luna",
        complex_model="gpt-6.1-terra",
    )
    simple = RoleGenerationInput(job_role="Data Analyst", domain="Analytics")
    assert provider.select_model(simple) == "gpt-6-luna"

    complex_multi_stack = RoleGenerationInput(
        job_role="Platform Engineer",
        tech_stacks=("Kubernetes", "Terraform", "AWS"),
    )
    assert provider.select_model(complex_multi_stack) == "gpt-6.1-terra"

    complex_senior = RoleGenerationInput(
        job_role="Security Architect",
        seniority="Principal",
    )
    assert provider.select_model(complex_senior) == "gpt-6.1-terra"


def test_openai_responses_api_call_and_telemetry(monkeypatch):
    _GLOBAL_AI_CACHE.clear()
    _GLOBAL_CIRCUIT_BREAKER.reset()

    captured = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        captured["url"] = url
        captured["json"] = json
        resp = MagicMock()
        resp.status_code = 200
        resp.raise_for_status = MagicMock()
        resp.json.return_value = {
            "id": "resp_123",
            "model": "gpt-6-luna",
            "output_text": json_dumps(_sample_framework_json("AI Governance Specialist")),
            "usage": {"input_tokens": 420, "output_tokens": 310, "total_tokens": 730},
        }
        return resp

    import json as _json
    json_dumps = _json.dumps
    monkeypatch.setattr(httpx, "post", fake_post)

    primary = OpenAIResponsesLLMProvider(api_key="sk-test-key", model="gpt-6-luna", complex_model="gpt-6.1-terra")
    resilient = ResilientLLMProvider(primary=primary, fallback=None, primary_name="openai")

    out = resilient.generate_role_framework(
        RoleGenerationInput(job_role="AI Governance Specialist", tenant_id="tenant-alpha")
    )
    assert captured["url"] == "https://api.openai.com/v1/responses"
    assert captured["json"]["model"] == "gpt-6-luna"
    assert "instructions" in captured["json"]
    assert "input" in captured["json"]
    assert out.provider_name == "openai"
    assert out.model_name == "gpt-6-luna"
    assert out.provenance["token_usage"]["total_tokens"] == 730
    assert out.provenance["estimated_cost_usd"] == estimate_token_cost_usd("gpt-6-luna", 420, 310)
    assert out.provenance["latency_ms"] >= 0.0

    # Second call with same tenant_id hits cache (no extra HTTP call)
    captured.clear()
    out_cached = resilient.generate_role_framework(
        RoleGenerationInput(job_role="AI Governance Specialist", tenant_id="tenant-alpha")
    )
    assert captured == {}
    assert out_cached.canonical_role == out.canonical_role

    # Different tenant_id is isolated and triggers a fresh call
    out_other_tenant = resilient.generate_role_framework(
        RoleGenerationInput(job_role="AI Governance Specialist", tenant_id="tenant-beta")
    )
    assert captured["url"] == "https://api.openai.com/v1/responses"
    assert out_other_tenant.canonical_role == out.canonical_role


def test_circuit_breaker_and_qwen_fallback(monkeypatch):
    _GLOBAL_AI_CACHE.clear()
    _GLOBAL_CIRCUIT_BREAKER.reset()

    primary = OpenAIResponsesLLMProvider(
        api_key="sk-test-key",
        base_url="https://api.openai.com/v1",
        model="gpt-6-luna",
        max_retries=1,
    )
    qwen_fallback = OpenAICompatibleLLMProvider(
        api_key="local-gguf",
        base_url="http://127.0.0.1:11435/v1",
        model="qwen2.5:1.5b",
        max_retries=1,
    )
    qwen_fallback.provider_name = "local_gguf"

    def fake_post(url, headers=None, json=None, timeout=None, **transport):
        if "api.openai.com" in url:
            raise httpx.TimeoutException("OpenAI timed out")
        resp = MagicMock()
        resp.status_code = 200
        resp.raise_for_status = MagicMock()
        resp.json.return_value = {
            "choices": [{"message": {"content": _json_dumps(_sample_framework_json("Site Reliability Engineer"))}}]
        }
        return resp

    _json_dumps = json.dumps
    monkeypatch.setattr(httpx, "post", fake_post)

    resilient = ResilientLLMProvider(
        primary=primary,
        fallback=qwen_fallback,
        primary_name="openai",
        fallback_name="local_gguf",
    )
    out = resilient.generate_role_framework(RoleGenerationInput(job_role="Site Reliability Engineer"))
    assert out.provider_name == "local_gguf"
    assert out.model_name == "qwen2.5:1.5b"
    assert out.provenance["fallback_used"] is True


def test_pii_minimization_for_external_study_recommendations(monkeypatch):
    captured_user_prompts = []

    def fake_post(url, headers=None, json=None, timeout=None):
        captured_user_prompts.append(json.get("input", ""))
        resp = MagicMock()
        resp.status_code = 200
        resp.raise_for_status = MagicMock()
        resp.json.return_value = {
            "output_text": json_dumps({"recommendations": [{"skill_name": "Python", "action": "Practice", "resource_type": "Course", "estimated_hours": 4}]}),
            "usage": {"input_tokens": 50, "output_tokens": 40, "total_tokens": 90},
        }
        return resp

    json_dumps = json.dumps
    monkeypatch.setattr(httpx, "post", fake_post)

    primary = OpenAIResponsesLLMProvider(api_key="sk-test-key", model="gpt-6-luna")
    resilient = ResilientLLMProvider(primary=primary, fallback=None, primary_name="openai")
    recs = resilient.generate_study_recommendations(
        "Alice Johnson (alice@example.com)",
        "Data Engineer",
        [{"skill_name": "Python", "gap": 2}],
    )
    assert len(recs) == 1
    assert "Alice Johnson" not in captured_user_prompts[0]
    assert "alice@example.com" not in captured_user_prompts[0]


def test_resolve_openai_and_qwen_fallback_config(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("AI_MODEL", "")
    monkeypatch.setenv("AI_BASE_URL", "")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-openai")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-6-luna")
    monkeypatch.setenv("OPENAI_COMPLEX_MODEL", "gpt-6.1-terra")
    monkeypatch.setenv("AI_FALLBACK_PROVIDER", "local_gguf")
    monkeypatch.setenv("AI_FALLBACK_MODEL", "qwen2.5:1.5b")
    get_settings.cache_clear()
    try:
        cfg = resolve_ai_config()
        fb = resolve_fallback_ai_config()
        prov = get_llm_provider()
        assert cfg["provider"] == "openai"
        assert cfg["model"] == "gpt-6-luna"
        assert cfg["complex_model"] == "gpt-6.1-terra"
        assert fb is not None
        assert fb["provider"] == "local_gguf"
        assert fb["model"] == "qwen2.5:1.5b"
        assert isinstance(prov, ResilientLLMProvider)
        assert isinstance(prov.primary, OpenAIResponsesLLMProvider)
        assert prov.fallback is not None
        assert prov.fallback.model == "qwen2.5:1.5b"
    finally:
        get_settings.cache_clear()
