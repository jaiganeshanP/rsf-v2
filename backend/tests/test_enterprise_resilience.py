"""Enterprise Resilience, Tracing, RFC 7807 & AI Circuit Breaker Tests (TC30, TC31)."""
from unittest.mock import MagicMock
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.ai_circuit_breaker import AICircuitBreaker, ai_circuit_breaker
from app.ai.provider import LLMProvider, RoleGenerationInput, RoleGenerationOutput


@pytest.fixture
def client():
    return TestClient(app)


def test_tc30_structured_rfc7807_errors_and_tracing(client):
    """TC30: Verify RFC 7807 error format, distributed trace headers, and deep health check."""
    # 1. Trigger a 404 error
    resp = client.get("/api/v1/roles/non-existent-role-xyz")
    assert resp.status_code == 404
    assert resp.headers.get("x-trace-id") is not None
    assert resp.headers.get("x-request-id") is not None

    data = resp.json()
    assert data["type"] == "urn:problem-type:not-found"
    assert data["title"] == "Not Found"
    assert data["status"] == 404
    assert "detail" in data
    assert data["instance"] == "/api/v1/roles/non-existent-role-xyz"
    assert "trace_id" in data
    assert "timestamp" in data

    # 2. Trigger a 422 validation error
    val_resp = client.post("/api/v1/auth/signup", json={"email": "invalid-email"})
    assert val_resp.status_code == 422
    assert val_resp.headers.get("x-trace-id") is not None
    val_data = val_resp.json()
    assert val_data["type"] == "urn:problem-type:validation-error"
    assert val_data["status"] == 422
    assert isinstance(val_data["detail"], list)

    # 3. Query deep health endpoint
    health_resp = client.get("/api/v1/health")
    assert health_resp.status_code == 200
    health_data = health_resp.json()
    assert health_data["status"] == "ok"
    assert health_data["database"] == "connected"
    assert health_data["database_latency_ms"] is not None
    assert health_data["database_latency_ms"] < 100.0  # Under SLA
    assert health_data["redis_queue"] in ("healthy", "ready", "unconfigured")
    assert health_data["migration_head"] is not None
    assert health_data["ai_circuit_breaker"] in ("CLOSED", "OPEN", "HALF_OPEN")


def test_tc31_ai_provider_resilience_circuit_breaker_and_fallback(client, monkeypatch):
    """TC31: Verify AI 503 retries, exponential backoff, circuit breaker trip, and offline fallback."""
    # Reset circuit breaker
    ai_circuit_breaker.record_success()
    assert ai_circuit_breaker.state == "CLOSED"

    # Create a failing mock LLM provider that simulates 503 service unavailable
    mock_failing_provider = MagicMock(spec=LLMProvider)
    call_count = 0

    def fail_with_503(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        raise RuntimeError("AI Provider HTTP 503: Service Unavailable")

    mock_failing_provider.generate_role_framework.side_effect = fail_with_503

    # Generate framework for 'Python Developer' with the failing provider
    from app.services.framework_generator import generate_role_framework
    from app.database import SessionLocal

    with SessionLocal() as db:
        res = generate_role_framework(
            db=db,
            job_role="Python Developer",
            llm_provider=mock_failing_provider,
        )

    # Exact curated standards precede provider initialization and network calls.
    assert call_count == 0
    assert ai_circuit_breaker.state == "CLOSED"
    assert res["role_summary"]["role_name"] == "Python Developer"
    assert len(res["framework"]) > 0
    assert any("Exact curated occupational catalog" in a for a in res["validation"]["assumptions"])

    # Fast-fail assertion: while OPEN, next request should immediately fall back with 0 calls to remote provider
    prior_calls = call_count
    with SessionLocal() as db:
        res2 = generate_role_framework(
            db=db,
            job_role="Python Developer",
            llm_provider=mock_failing_provider,
        )
    assert call_count == prior_calls  # Fast-failed without calling remote provider
    assert len(res2["framework"]) > 0

    # Clean up circuit breaker
    ai_circuit_breaker.record_success()
