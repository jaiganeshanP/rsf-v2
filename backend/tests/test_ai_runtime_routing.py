import httpx
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.ai import provider
from app.config import Settings
from app.main import app


@pytest.mark.parametrize("failure", ["connect", "timeout", "schema"])
def test_routing_falls_back_and_tracks_successful_call(monkeypatch, failure):
    settings = Settings(
        _env_file=None,
        ai_provider="ollama",
        ai_max_retries=1,
        ai_timeout_seconds=4,
        ai_fallback_provider="openrouter",
        ai_fallback_max_retries=1,
        ai_fallback_timeout_seconds=7,
        openrouter_api_key="test-only-key",
        openrouter_base_url="https://router.example/v1",
        openrouter_model="example/structured-model",
    )
    monkeypatch.setattr(provider, "get_settings", lambda: settings)
    provider.clear_global_ai_cache()
    calls = []

    def post(url, *, headers, json, timeout, **transport):
        request = httpx.Request("POST", url)
        calls.append((request.url.host, timeout, json["model"]))
        if request.url.host == "127.0.0.1":
            assert transport["trust_env"] is False
            assert transport["verify"].check_hostname
            if failure == "connect":
                raise httpx.ConnectError("simulated outage", request=request)
            if failure == "timeout":
                raise httpx.ReadTimeout("simulated timeout", request=request)
            return httpx.Response(
                200, request=request, json={"choices": [{"message": {"content": '{"skills":[]}'}}]}
            )
        assert headers["Authorization"] == "Bearer test-only-key"
        content = """{
            "canonical_role":"Embedded Systems Engineer","domain":"Engineering",
            "industry":"Electronics","is_valid_occupation":true,"skills":[
                {"skill_name":"Real Time Scheduling","definition":"Analyze scheduling deadlines."},
                {"skill_name":"Board Diagnostics","definition":"Diagnose electrical board faults."},
                {"skill_name":"Firmware Debugging","definition":"Debug embedded firmware faults."},
                {"skill_name":"Memory Profiling","definition":"Measure runtime memory usage."},
                {"skill_name":"Interrupt Design","definition":"Design robust interrupt handlers."}
            ]
        }"""
        return httpx.Response(200, request=request, json={
            "model": "example/served-model",
            "usage": {"prompt_tokens": 20, "completion_tokens": 12, "total_tokens": 32, "cost": 0.0042},
            "choices": [{"message": {"content": content}}],
        })

    monkeypatch.setattr(provider.httpx, "post", post)
    output = provider.get_llm_provider().generate_role_framework(
        provider.RoleGenerationInput(job_role="Embedded Systems Engineer")
    )
    assert calls == [
        ("127.0.0.1", 4, "qwen2.5:1.5b"),
        ("router.example", 7, "example/structured-model"),
    ]
    assert output.provider_name == "openrouter"
    assert output.model_name == "example/served-model"
    assert output.provenance["latency_ms"] > 0
    assert output.provenance["estimated_cost_usd"] == 0.0042
    assert output.provenance["token_usage"] == {
        "input_tokens": 20, "output_tokens": 12, "total_tokens": 32,
    }


def test_startup_rejects_missing_explicit_fallback_credentials(monkeypatch):
    settings = Settings(_env_file=None, ai_provider="ollama", ai_fallback_provider="openrouter",
                        openrouter_api_key="")
    monkeypatch.setattr(provider, "get_settings", lambda: settings)
    with pytest.raises(RuntimeError, match="Fallback AI provider requires an API key"):
        with TestClient(app):
            pass


def test_retry_settings_and_recovery_probe(monkeypatch):
    settings = Settings(_env_file=None, ai_provider="openrouter", ai_max_retries=2, openrouter_api_key="test-key")
    monkeypatch.setattr(provider, "get_settings", lambda: settings)
    assert provider.resolve_ai_config()["max_retries"] == 2
    with pytest.raises(ValidationError):
        Settings(_env_file=None, ai_timeout_seconds=float("inf"))

    now = 100.0
    monkeypatch.setattr(provider.time, "monotonic", lambda: now)
    breaker = provider.CircuitBreaker(failure_threshold=1, recovery_timeout_seconds=5)
    breaker.record_failure("ollama")
    assert breaker.state("ollama") == "OPEN"
    assert not breaker.allow_request("ollama")
    now += 5
    assert breaker.state("ollama") == "HALF_OPEN"
    assert breaker.allow_request("ollama")
    assert not breaker.allow_request("ollama")
    breaker.record_success("ollama")
    assert breaker.state("ollama") == "CLOSED"


def test_openrouter_fallback_requires_free_model(monkeypatch):
    settings = Settings(
        _env_file=None, ai_provider="ollama", ai_fallback_provider="openrouter",
        openrouter_api_key="test-only-key",
    )
    monkeypatch.setattr(provider, "get_settings", lambda: settings)
    assert provider.resolve_fallback_ai_config()["model"] == "openrouter/free"
    settings.ai_fallback_model = "google/gemini-2.5-flash"
    with pytest.raises(RuntimeError, match="OpenRouter fallback requires a free model"):
        provider.resolve_fallback_ai_config()
