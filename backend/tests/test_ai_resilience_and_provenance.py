import json
from unittest.mock import MagicMock, patch
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.errors import GenerationError
from app.ai.provider import (
    GeneratedSkillProposal,
    OpenAICompatibleLLMProvider,
    ResilientLLMProvider,
    RoleGenerationInput,
    RoleGenerationOutput,
    resolve_ai_config,
    resolve_fallback_ai_config,
)
from app.main import app
from app.models import GeneratedFramework, ValidatedRoleSkill
from app.services.framework_generator import clear_framework_cache, generate_role_framework


@pytest.fixture(autouse=True)
def clean_cache():
    clear_framework_cache()
    yield
    clear_framework_cache()


@pytest.fixture
def client():
    return TestClient(app)


def test_resilient_provider_primary_success():
    """When primary provider succeeds, fallback is not called and provenance records live primary."""
    primary = MagicMock(spec=OpenAICompatibleLLMProvider)
    primary.api_key = "ollama-local"
    primary.base_url = "http://127.0.0.1:11434/v1"
    primary.model = "qwen2.5:1.5b"
    primary.timeout = 30.0
    primary.max_retries = 1
    primary.max_tokens = 512
    primary.is_local = True
    primary.generate_role_framework.return_value = RoleGenerationOutput(
        canonical_role="Subsea Acoustic Calibration Specialist",
        domain="Engineering",
        industry="Marine",
        provider_name="ollama",
        model_name="qwen2.5:1.5b",
        assumptions=["Draft proposals."],
        skills=[
            GeneratedSkillProposal("Sonar Calibration", "Technical Methods", "Calibrate sonar transducers and acoustic beacons.", "Advanced", 4),
            GeneratedSkillProposal("Hydrophone Array Testing", "Technical Methods", "Perform underwater hydrophone array signal checks.", "Competent", 3),
            GeneratedSkillProposal("Acoustic Telemetry Analysis", "Technical Methods", "Analyze acoustic telemetry packet loss in deep water.", "Advanced", 4),
            GeneratedSkillProposal("Underwater Sensor Deployment", "Technical Methods", "Deploy oceanographic acoustic sensors safely.", "Competent", 3),
            GeneratedSkillProposal("Marine Noise Baseline Auditing", "Technical Methods", "Audit ambient marine noise levels for regulatory compliance.", "Competent", 3),
        ],
    )

    fallback = MagicMock(spec=OpenAICompatibleLLMProvider)
    fallback.api_key = "test-key"
    fallback.base_url = "https://openrouter.ai/api/v1"
    fallback.model = "google/gemini-2.5-flash"
    fallback.timeout = 30.0
    fallback.max_retries = 1
    fallback.max_tokens = 512

    resilient = ResilientLLMProvider(
        primary=primary,
        fallback=fallback,
        primary_name="ollama",
        fallback_name="openrouter",
    )

    inp = RoleGenerationInput(job_role="Subsea Acoustic Calibration Specialist")
    out = resilient.generate_role_framework(inp)

    assert out.provenance is not None
    assert out.provenance["provider"] == "ollama"
    assert out.provenance["model"] == "qwen2.5:1.5b"
    assert out.provenance["inference_status"] == "live_primary"
    assert out.provenance["fallback_used"] is False
    fallback.generate_role_framework.assert_not_called()


def test_resilient_provider_fails_over_to_fallback():
    """When primary provider fails with ConnectError, failover invokes fallback and provenance records fallback."""
    primary = MagicMock(spec=OpenAICompatibleLLMProvider)
    primary.api_key = "ollama-local"
    primary.base_url = "http://127.0.0.1:11434/v1"
    primary.model = "qwen2.5:1.5b"
    primary.timeout = 30.0
    primary.max_retries = 1
    primary.max_tokens = 512
    primary.is_local = True
    primary.generate_role_framework.side_effect = GenerationError(
        "ai_unavailable", "AI provider unavailable: configured service is unreachable."
    )

    fallback = MagicMock(spec=OpenAICompatibleLLMProvider)
    fallback.api_key = "test-key"
    fallback.base_url = "https://openrouter.ai/api/v1"
    fallback.model = "google/gemini-2.5-flash"
    fallback.timeout = 30.0
    fallback.max_retries = 1
    fallback.max_tokens = 512
    fallback.generate_role_framework.return_value = RoleGenerationOutput(
        canonical_role="Subsea Acoustic Calibration Specialist",
        domain="Engineering",
        industry="Marine",
        provider_name="openrouter",
        model_name="google/gemini-2.5-flash",
        assumptions=["Fallback proposals."],
        skills=[
            GeneratedSkillProposal("Sonar Calibration", "Technical Methods", "Calibrate sonar transducers and acoustic beacons.", "Advanced", 4),
            GeneratedSkillProposal("Hydrophone Array Testing", "Technical Methods", "Perform underwater hydrophone array signal checks.", "Competent", 3),
            GeneratedSkillProposal("Acoustic Telemetry Analysis", "Technical Methods", "Analyze acoustic telemetry packet loss in deep water.", "Advanced", 4),
            GeneratedSkillProposal("Underwater Sensor Deployment", "Technical Methods", "Deploy oceanographic acoustic sensors safely.", "Competent", 3),
            GeneratedSkillProposal("Marine Noise Baseline Auditing", "Technical Methods", "Audit ambient marine noise levels for regulatory compliance.", "Competent", 3),
        ],
    )

    resilient = ResilientLLMProvider(
        primary=primary,
        fallback=fallback,
        primary_name="ollama",
        fallback_name="openrouter",
    )

    inp = RoleGenerationInput(job_role="Subsea Acoustic Calibration Specialist")
    out = resilient.generate_role_framework(inp)

    assert out.provenance is not None
    assert out.provenance["provider"] == "openrouter"
    assert out.provenance["model"] == "google/gemini-2.5-flash"
    assert out.provenance["inference_status"] == "live_fallback"
    assert out.provenance["fallback_used"] is True
    assert primary.generate_role_framework.called
    assert fallback.generate_role_framework.called


def test_resilient_provider_both_fail_raises_clean_business_error():
    """When both primary and fallback fail, raises business-friendly ai_unavailable error without raw daemon details."""
    primary = MagicMock(spec=OpenAICompatibleLLMProvider)
    primary.api_key = "ollama-local"
    primary.base_url = "http://127.0.0.1:11434/v1"
    primary.model = "qwen2.5:1.5b"
    primary.timeout = 30.0
    primary.max_retries = 1
    primary.max_tokens = 512
    primary.generate_role_framework.side_effect = GenerationError(
        "ai_unavailable", "AI provider unavailable: configured service is unreachable."
    )

    fallback = MagicMock(spec=OpenAICompatibleLLMProvider)
    fallback.api_key = "test-key"
    fallback.base_url = "https://openrouter.ai/api/v1"
    fallback.model = "google/gemini-2.5-flash"
    fallback.timeout = 30.0
    fallback.max_retries = 1
    fallback.max_tokens = 512
    fallback.generate_role_framework.side_effect = httpx.ConnectError("Connection refused")

    resilient = ResilientLLMProvider(
        primary=primary,
        fallback=fallback,
        primary_name="ollama",
        fallback_name="openrouter",
    )

    inp = RoleGenerationInput(job_role="Subsea Acoustic Calibration Specialist")
    with pytest.raises(GenerationError) as exc_info:
        resilient.generate_role_framework(inp)

    err = str(exc_info.value.detail)
    assert "AI provider unavailable" in err
    assert "Retry or submit a framework for manual HR/Admin review" in err
    assert "ollama serve" not in err
    assert "11434" not in err


def test_provenance_persisted_in_postgresql(db_session: Session):
    """Generated framework records provenance in generated_frameworks.response_json."""
    mock_provider = MagicMock(spec=OpenAICompatibleLLMProvider)
    mock_provider.model = "qwen2.5:1.5b"
    mock_provider.is_local = True
    mock_provider.api_key = "ollama-local"
    mock_provider.generate_role_framework.return_value = RoleGenerationOutput(
        canonical_role="Quantum Cryptography Engineer",
        domain="Information Security",
        industry="Technology",
        provider_name="ollama",
        model_name="qwen2.5:1.5b",
        assumptions=["AI proposal."],
        skills=[
            GeneratedSkillProposal("Quantum Key Distribution", "Technical Methods", "Implement BB84 and continuous-variable QKD protocols.", "Advanced", 4),
            GeneratedSkillProposal("Post-Quantum Cryptography Algorithms", "Technical Methods", "Implement NIST lattice-based Kyber and Dilithium schemes.", "Advanced", 4),
            GeneratedSkillProposal("Quantum Entropy Validation", "Technical Methods", "Validate hardware true random number generator entropy sources.", "Competent", 3),
            GeneratedSkillProposal("Cryptographic Agility Engineering", "Technical Methods", "Design hybrid classic-quantum TLS negotiation layers.", "Advanced", 4),
            GeneratedSkillProposal("Quantum Attack Surface Auditing", "Technical Methods", "Audit side-channel leakage across single-photon detectors.", "Competent", 3),
        ],
        provenance={
            "provider": "ollama",
            "model": "qwen2.5:1.5b",
            "generation_timestamp": "2026-11-24T12:00:00Z",
            "inference_status": "live_primary",
            "fallback_used": False,
        },
    )

    res = generate_role_framework(
        db_session,
        job_role="Quantum Cryptography Engineer",
        llm_provider=mock_provider,
        regenerate=True,
    )

    assert res["status"] == "ok"
    assert "provenance" in res
    assert res["provenance"]["provider"] == "ollama"
    assert res["provenance"]["inference_status"] == "live_primary"
    assert res["provenance"]["fallback_used"] is False

    # Check PostgreSQL database persistence
    pixel_id = res["framework_pixel_id"]
    gf = db_session.execute(
        select(GeneratedFramework).where(GeneratedFramework.pixel_id == pixel_id)
    ).scalar_one_or_none()
    assert gf is not None
    assert "provenance" in gf.response_json
    assert gf.response_json["provenance"]["provider"] == "ollama"


def test_ai_health_endpoint(client: TestClient):
    """GET /api/v1/ai/health returns active health status."""
    resp = client.get("/api/v1/ai/health")
    assert resp.status_code == 200
    data = resp.json()
    assert "status" in data
    assert "primary" in data
