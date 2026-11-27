from fastapi.testclient import TestClient

from app.ai import RoleGenerationInput, StubLLMProvider
from app.database import get_db
from app.main import app


class _HealthyDummyDB:
    def execute(self, *_args, **_kwargs):
        return 1


class _BrokenDummyDB:
    def execute(self, *_args, **_kwargs):
        raise RuntimeError("db unavailable")


def test_health_endpoints_ok():
    app.dependency_overrides[get_db] = lambda: _HealthyDummyDB()
    try:
        client = TestClient(app)
        for path in ("/health", "/api/v1/health"):
            resp = client.get(path)
            assert resp.status_code == 200
            body = resp.json()
            assert body["status"] == "ok"
            assert body["database"] == "connected"
    finally:
        app.dependency_overrides.clear()


def test_health_endpoint_degraded_returns_503():
    app.dependency_overrides[get_db] = lambda: _BrokenDummyDB()
    try:
        client = TestClient(app)
        resp = client.get("/api/v1/health")
        assert resp.status_code == 503
        body = resp.json()
        assert body["status"] == "degraded"
        assert body["database"] == "disconnected"
    finally:
        app.dependency_overrides.clear()


def test_stub_llm_provider_interface():
    provider = StubLLMProvider()
    output = provider.generate_role_framework(
        RoleGenerationInput(job_role="Java Developer", geography="India")
    )
    assert output.provider_name in ("stub", "curated_catalog")
    assert output.canonical_role == "Java Developer"
    assert len(output.skills) >= 5
    assert any(s.skill_name == "Java" for s in output.skills)
