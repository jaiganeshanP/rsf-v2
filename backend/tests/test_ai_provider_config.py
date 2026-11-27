import os
import pytest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.ai.provider import (
    OpenAICompatibleLLMProvider,
    RoleGenerationInput,
    get_llm_provider,
    resolve_ai_config,
)
from app.config import Settings, get_settings
from app.main import app


@pytest.fixture(autouse=True)
def isolated_provider_config(monkeypatch, request):
    if request.node.name == "test_actual_provider_auth_and_minimal_response":
        return
    settings = Settings(_env_file=None, ai_provider="openrouter", ai_model="google/gemini-2.5-flash",
                        ai_base_url="https://openrouter.ai/api/v1", openrouter_api_key="test-fixture-key")
    monkeypatch.setattr("app.ai.provider.get_settings", lambda: settings)


def test_ai_configuration_resolution_and_precedence():
    """Verify backend AI provider config precedence, endpoint, and model identifier."""
    get_settings.cache_clear()
    cfg = resolve_ai_config()

    assert cfg["provider"] in ("openrouter", "openai", "openai_compatible", "ollama")
    assert cfg["base_url"].startswith(("https://openrouter.ai", "http://127.0.0.1", "http://localhost"))
    assert bool(cfg["model"]) is True
    assert bool(cfg["api_key"]) is True
    # Ensure credentials are not exposed
    assert not any(key in repr(cfg["base_url"]) for key in ("sk-or-", "Bearer"))


def test_precedence_provider_and_models(monkeypatch):
    """Verify AI_PROVIDER takes precedence over LLM_PROVIDER and AI_MODEL over OPENAI_MODEL."""
    test_settings = Settings(
        _env_file=None,
        llm_provider="openai",
        ai_provider="openrouter",
        openai_model="gpt-4o-mini",
        ai_model="google/gemini-2.5-flash",
        openai_base_url="https://api.openai.com/v1",
        openrouter_base_url="https://openrouter.ai/api/v1",
        openrouter_api_key="sk-or-test-key",
    )
    monkeypatch.setattr("app.ai.provider.get_settings", lambda: test_settings)

    cfg = resolve_ai_config()
    assert cfg["provider"] == "openrouter"
    assert cfg["model"] == "google/gemini-2.5-flash"
    assert cfg["base_url"] == "https://openrouter.ai/api/v1"
    assert cfg["api_key"] == "sk-or-test-key"


def test_empty_env_var_does_not_override_unexpectedly(monkeypatch):
    """Ensure empty environment string does not clobber fallback configured settings."""
    test_settings = Settings(
        _env_file=None,
        llm_provider="openrouter",
        ai_provider="",  # empty
        openai_api_key="sk-or-fallback-key",
        openrouter_api_key="",  # empty
        openai_base_url="https://openrouter.ai/api/v1",
        ai_base_url="",  # empty
        openai_model="google/gemini-2.5-flash",
        ai_model="",  # empty
    )
    monkeypatch.setattr("app.ai.provider.get_settings", lambda: test_settings)

    cfg = resolve_ai_config()
    assert cfg["provider"] == "openrouter"
    assert cfg["api_key"] == "sk-or-fallback-key"
    assert cfg["base_url"] == "https://openrouter.ai/api/v1"
    assert cfg["model"] == "google/gemini-2.5-flash"


def test_safe_diagnostic_endpoints():
    """Verify diagnostic endpoints expose safe metadata and never expose API secrets."""
    client = TestClient(app)

    for path in ("/api/v1/ai/diagnostic", "/api/v1/admin/ai-diagnostic"):
        resp = client.get(path)
        assert resp.status_code == 200, resp.text
        data = resp.json()

        assert "provider" in data
        assert "base_url_host" in data
        assert "model" in data
        assert "credentials_present" in data
        assert "has_credentials" in data
        assert data["credentials_present"] is True
        assert data["base_url_host"] in ("openrouter.ai", "127.0.0.1", "localhost")
        assert bool(data["model"]) is True

        # Secret redaction check
        raw_text = resp.text
        assert "sk-or-" not in raw_text
        assert "sk-" not in raw_text
        assert "Authorization" not in raw_text


def test_openrouter_provider_instantiation():
    """Verify get_llm_provider returns an OpenAICompatibleLLMProvider configured properly."""
    provider = get_llm_provider()
    assert isinstance(provider, OpenAICompatibleLLMProvider)
    assert provider.base_url in ("https://openrouter.ai/api/v1", "http://127.0.0.1:11434/v1")
    assert bool(provider.model) is True
    assert bool(provider.api_key) is True


@pytest.mark.skipif(os.environ.get("RUN_LIVE_AI_TESTS") != "1", reason="Live AI checks run explicitly; see live verification report")
def test_actual_provider_auth_and_minimal_response():
    """Verify actual provider authentication and a minimal 1-token response."""
    cfg = resolve_ai_config()
    if not cfg["api_key"] or cfg["api_key"] == "sk-dummy":
        import pytest
        pytest.skip("No real API credentials present")

    provider = OpenAICompatibleLLMProvider(
        api_key=cfg["api_key"],
        base_url=cfg["base_url"],
        model=cfg["model"],
        timeout=cfg.get("timeout", 30.0),
        max_retries=1,
    )
    result = provider.test_auth_and_minimal_response()
    assert result["status"] == "authenticated"
    assert result["status_code"] == 200
    assert bool(result["model"]) is True
    assert len(result["response_sample"]) > 0
