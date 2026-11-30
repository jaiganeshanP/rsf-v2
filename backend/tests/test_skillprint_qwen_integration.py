"""Comprehensive verification suite for Skillprint reference integration and local Qwen2.5 GGUF runtime."""
from __future__ import annotations

import os
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai.errors import GenerationError
from app.ai.provider import OpenAICompatibleLLMProvider, RoleGenerationInput, get_llm_provider, resolve_ai_config
from app.auth import create_access_token
from app.config import get_settings
from app.database import SessionLocal
from app.main import app
from app.models import DataChangeHistory, RoleSkillMapping, Skill, SkillCandidateTerm, User
from app.services.canonical_role_engine import resolve_role_input
from app.services.kb_retrieval import _ROLE_CACHE, search_roles_expanded
from app.services.skill_taxonomy_matcher import classify_skill_term, seed_skillprint_catalogue


@pytest.fixture(scope="module", autouse=True)
def require_isolated_postgres():
    test_url = os.environ.get("TEST_DATABASE_URL")
    if not test_url or test_url != get_settings().database_url or not test_url.startswith("postgresql"):
        pytest.skip("Set DATABASE_URL and TEST_DATABASE_URL to the same isolated PostgreSQL test database")


@pytest.fixture(scope="module")
def db():
    session = SessionLocal()
    seed_skillprint_catalogue(session)
    session.commit()
    _ROLE_CACHE["timestamp"] = 0.0
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


# ---------------------------------------------------------------------------
# Phase 2: Local Ollama Qwen2.5 1.5B Integration
# ---------------------------------------------------------------------------

@pytest.mark.skipif(
    os.environ.get("AI_PROVIDER", "").lower() == "stub",
    reason="Live-provider health is intentionally excluded from deterministic regression",
)
def test_phase2_local_qwen_diagnostic_and_health(client: TestClient):
    cfg = resolve_ai_config()
    assert cfg["provider"] == "ollama"
    assert cfg["model"] == "qwen2.5:1.5b"
    assert cfg["base_url"] == get_settings().ollama_base_url.rstrip("/")

    diag = client.get("/api/v1/ai/diagnostic")
    assert diag.status_code == 200
    d_json = diag.json()
    assert d_json["provider"] == "ollama"
    assert d_json["model"] == "qwen2.5:1.5b"
    assert d_json["credentials_present"] is True

    health = client.get("/api/v1/ai/health")
    assert health.status_code == 200
    h_json = health.json()
    assert h_json["status"] == "healthy"
    assert h_json["primary"]["reachable"] is True
    assert h_json["primary"]["inference_verified"] is True
    assert h_json["primary"]["model"] == "qwen2.5:1.5b"


def test_phase2_timeout_never_fabricates_framework():
    tp = OpenAICompatibleLLMProvider(
        api_key="local-gguf",
        base_url=get_settings().local_gguf_base_url,
        model="qwen2.5:1.5b",
        timeout=0.02,
        max_retries=1,
        max_tokens=512,
    )
    tp.provider_name = "local_gguf"
    with pytest.raises(GenerationError) as exc:
        tp.generate_role_framework(RoleGenerationInput(job_role="Cryogenic Lattice Systems Architect", allow_unverified_proposals=True))
    assert exc.value.code == "ai_unavailable"
    assert exc.value.status_code == 503


@pytest.mark.skipif(
    os.environ.get("AI_PROVIDER", "").lower() == "stub",
    reason="Live-provider generation is verified separately with the configured Ollama runtime",
)
def test_phase2_live_qwen_unknown_role_generation_and_invalid_role_rejection(client: TestClient):
    # Valid unknown role triggers real Ollama Qwen2.5 draft generation
    resp = client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Quantum Cloud Governance Architect", "geography": "Global"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["status"] == "ok"
    assert 5 <= len(body["framework"]) <= 7
    assert body["provenance"]["model"] == "qwen2.5:1.5b"
    assert body["framework"][0]["approval_id"] is None
    assert body["framework"][0]["validation_status"] == "Needs Review"

    # Invalid/nonsensical roles must NOT generate fabricated frameworks
    for bad_role in ("Invalid Role Xyz123", "asdfgh qwerty", "zzxxccvv789"):
        bad_resp = client.post(
            "/api/v1/frameworks/generate",
            json={"job_role": bad_role},
        )
        assert bad_resp.status_code == 422, f"Expected 422 rejection for {bad_role}, got {bad_resp.status_code}: {bad_resp.text}"


# ---------------------------------------------------------------------------
# Phase 3: Deterministic Universal Role Resolution
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("company_id", [None, "C001"])
def test_phase3_acceptance_exact_and_alias_isolation(db: Session, company_id: str | None):
    cases = [
        ("Credit Risk Analyst", "Credit Risk Analyst"),
        ("BI Analyst", "Business Intelligence Analyst"),
        ("Business Intelligence Analyst", "Business Intelligence Analyst"),
        ("Backend Developer", "Backend Developer"),
        ("ML Engineer", "Machine Learning Engineer"),
        (".NET Developer", ".NET Developer"),
    ]
    for query, expected_title in cases:
        res = resolve_role_input(db, query, company_id=company_id)
        assert res["status"] in ("exact", "unambiguous"), f"{query} status={res.get('status')}"
        assert res["canonical_title"] == expected_title, f"{query} -> {res.get('canonical_title')}"

        search = search_roles_expanded(db, q=query, company_id=company_id)
        titles = [item["role_name"] for item in search["results"]]
        assert titles == [expected_title], f"Expected [{expected_title!r}] ONLY for {query!r} (company={company_id}), got {titles}"


def test_phase3_explicit_role_id_respects_tenant_scope(db: Session):
    visible = search_roles_expanded(db, q="OFFICIAL-R001", company_id="C001")
    assert [row["canonical_role_id"] for row in visible["results"]] == ["OFFICIAL-R001"]
    hidden = search_roles_expanded(db, q="OFFICIAL-R001", company_id="C002")
    assert hidden["results"] == []
    assert hidden["resolution"]["can_generate"] is False


def test_phase3_ambiguity_unknown_and_invalid_states(db: Session):
    for ambig in ("PM", "Auditor", "Developer", "Engineer"):
        r = resolve_role_input(db, ambig)
        assert r["status"] == "ambiguous"
        assert r["is_ambiguous"] is True
        assert len(r["candidates"]) >= 2

    # Use alternating consonant-vowel tokens so synthetic role passes phonotactic plausibility checks
    vowels = "aeiou"
    consonants = "bcdfghjklmnprstvwz"
    alpha_tag = "".join(consonants[int(c, 16) % len(consonants)] + vowels[int(c, 16) % len(vowels)] for c in uuid4().hex[:3]).capitalize()
    unique_uncached_role = f"Quantum Photonic Lattice Architect {alpha_tag}"
    unknown_valid = search_roles_expanded(db, q=unique_uncached_role)
    assert unknown_valid["results"] == []
    assert unknown_valid["resolution"]["status"] == "unknown"
    assert unknown_valid["resolution"]["can_generate"] is True

    for bad in ("Invalid Role Xyz123", "asdfgh qwerty"):
        invalid_res = search_roles_expanded(db, q=bad)
        assert invalid_res["results"] == []
        assert invalid_res["resolution"]["is_plausible"] is False
        assert invalid_res["resolution"]["can_generate"] is False


# ---------------------------------------------------------------------------
# Phase 4: Skill Taxonomy Integration, Extraction & Admin Review
# ---------------------------------------------------------------------------

def test_phase4_skill_classification_and_hierarchy(db: Session):
    assert classify_skill_term(db, "Python")["classification"] == "exact"
    assert classify_skill_term(db, "postgres")["classification"] == "synonym"
    assert classify_skill_term(db, "postgres")["matched_skill"]["name"] == "PostgreSQL"
    assert classify_skill_term(db, "k8s")["classification"] == "abbreviation"
    assert classify_skill_term(db, "k8s")["matched_skill"]["name"] == "Kubernetes"
    assert classify_skill_term(db, "C#")["classification"] in ("exact", "variant")

    django_cls = classify_skill_term(db, "Django")
    assert any(p["skill_name"] == "Python" for p in django_cls["parent_skills"])

    torch_cls = classify_skill_term(db, "PyTorch")
    assert any(p["skill_name"] == "Deep Learning" for p in torch_cls["parent_skills"])
    assert any(r["skill_name"] == "TensorFlow" for r in torch_cls["related_skills"])

    ebpf_cls = classify_skill_term(db, "eBPF")
    assert ebpf_cls["classification"] == "new_candidate"


def test_phase4_posting_extraction_review_four_eyes_and_pixel_preservation(client: TestClient, db: Session):
    admins = list(db.scalars(select(User).where(User.role.in_(["super_admin", "platform_admin"])).order_by(User.id)))
    assert len(admins) >= 2, "Need at least 2 platform/super admins to test 4-eyes approval"
    admin1, admin2 = admins[0], admins[1]
    hr_c1 = db.scalar(select(User).where(User.company_id == "C001", User.role == "hr_admin"))
    hr_c2 = db.scalar(select(User).where(User.company_id == "C002", User.role == "hr_admin"))
    assert hr_c1 and hr_c2

    h1 = {"Authorization": f"Bearer {create_access_token(admin1)}"}
    h2 = {"Authorization": f"Bearer {create_access_token(admin2)}"}
    hc1 = {"Authorization": f"Bearer {create_access_token(hr_c1)}"}
    hc2 = {"Authorization": f"Bearer {create_access_token(hr_c2)}"}

    pixel_before = db.scalar(select(func.count(RoleSkillMapping.pixel_id)))
    sample_pixel = db.scalar(select(RoleSkillMapping.pixel_id).where(RoleSkillMapping.role_id == "R001").limit(1))
    assert sample_pixel and sample_pixel.startswith("PX-R001-")

    unique_term = f"ZetaMesh{uuid4().hex[:6].upper()}"
    # Global posting extract stages new candidate without adding to Skill table yet
    ext = client.post(
        "/api/v1/skills/taxonomy/extract",
        headers=h1,
        json={
            "title": "Senior Platform Engineer",
            "jd_text": f"Must have experience with k8s, postgres, Python, and {unique_term} telemetry mesh.",
            "explicit_skills": ["PyTorch", unique_term],
            "stage_candidates": True,
            "source_name": "Pytest Extraction Suite",
        },
    )
    assert ext.status_code == 200, ext.text
    ext_data = ext.json()
    matched_names = {m["skill_name"] for m in ext_data["matched_skills"]}
    assert {"Kubernetes", "PostgreSQL", "Python", "PyTorch"}.issubset(matched_names)
    assert db.scalar(select(Skill).where(Skill.name == unique_term)) is None

    cand = db.scalar(select(SkillCandidateTerm).where(SkillCandidateTerm.term == unique_term, SkillCandidateTerm.company_id.is_(None)))
    assert cand is not None
    assert cand.status == "Pending"

    # Admin 1 proposes global skill candidate
    prop = client.post(
        f"/api/v1/skills/candidates/{cand.id}/triage",
        headers=h1,
        json={"action": "propose", "category": "Frameworks & Technologies", "reason": "Verified across platform team"},
    )
    assert prop.status_code == 200
    assert prop.json()["candidate"]["status"] == "Proposed"

    # Admin 1 cannot self-approve (4-eyes principle)
    self_app = client.post(
        f"/api/v1/skills/candidates/{cand.id}/triage",
        headers=h1,
        json={"action": "approve", "reason": "Self approve attempt"},
    )
    assert self_app.status_code == 409

    # Independent Admin 2 approves with parent relationship -> persists authoritative Skill + Audit log
    python_skill = db.scalar(select(Skill).where(Skill.name == "Python"))
    app_res = client.post(
        f"/api/v1/skills/candidates/{cand.id}/triage",
        headers=h2,
        json={"action": "approve", "parent_skill_id": python_skill.id if python_skill else None, "reason": "Approved by 2nd reviewer"},
    )
    assert app_res.status_code == 200, app_res.text
    created_id = app_res.json()["candidate"]["created_skill_id"]
    assert created_id and created_id.startswith("CS")
    assert db.scalar(select(Skill).where(Skill.id == created_id)) is not None
    assert db.scalar(select(DataChangeHistory).where(DataChangeHistory.entity_id == cand.id, DataChangeHistory.change_type == "approve")) is not None

    # Tenant Isolation check: HR of C001 stages a company candidate, HR of C002 cannot see or approve it
    tenant_term = f"TenantMesh{uuid4().hex[:6].upper()}"
    t_ext = client.post(
        "/api/v1/skills/taxonomy/extract",
        headers=hc1,
        json={
            "title": "Internal Data Engineer",
            "jd_text": f"Hands on with {tenant_term} and SQL pipelines.",
            "explicit_skills": [tenant_term],
            "stage_candidates": True,
        },
    )
    assert t_ext.status_code == 200
    c1_cands = client.get("/api/v1/skills/candidates", headers=hc1).json()["candidates"]
    c2_cands = client.get("/api/v1/skills/candidates", headers=hc2).json()["candidates"]
    c1_target = next((x for x in c1_cands if x["term"] == tenant_term), None)
    assert c1_target is not None
    assert not any(x["term"] == tenant_term for x in c2_cands)

    cross_deny = client.post(
        f"/api/v1/skills/candidates/{c1_target['id']}/triage",
        headers=hc2,
        json={"action": "approve", "reason": "Cross tenant attempt"},
    )
    assert cross_deny.status_code == 404

    # Existing Pixel IDs remain untouched
    pixel_after = db.scalar(select(func.count(RoleSkillMapping.pixel_id)))
    assert pixel_after == pixel_before
    assert db.get(RoleSkillMapping, sample_pixel) is not None


@pytest.mark.parametrize("overwrite", [False, True])
def test_posting_import_stages_only_review_candidates(db: Session, overwrite: bool):
    from app.models import MarketJobPosting
    from app.services.data_management import confirm_data_import, preview_data_import

    reviewer = db.scalar(select(User).where(User.role.in_(["super_admin", "platform_admin"])).limit(1))
    assert reviewer
    suffix = uuid4().hex[:8]
    term = f"MeshFabric{suffix}"
    external_id = f"RSF-VERIFY-{suffix}"
    content = (
        "external_posting_id,canonical_role,industry,posted_date,jd_text,skills\n"
        f"{external_id},Backend Developer,Technology,2026-11-20,"
        f"Python and PostgreSQL for {term},Python;postgres;{term}\n"
    )
    preview = preview_data_import(
        db, dataset_type="job_descriptions", filename="taxonomy.csv",
        raw_bytes=content.encode(), overwrite_existing=overwrite, user=reviewer,
    )
    assert preview["valid_rows"] == 1, preview
    result = confirm_data_import(db, preview["batch_uid"])
    assert result["batch"]["inserted_count"] == 1
    with SessionLocal() as persisted:
        assert persisted.scalar(select(MarketJobPosting.id).where(
            MarketJobPosting.external_posting_id == external_id
        ))
        staged = persisted.scalar(select(SkillCandidateTerm).where(SkillCandidateTerm.term == term))
        assert staged and staged.status == "Pending"
        assert staged.source_batch_uid == preview["batch_uid"]
        assert persisted.scalar(select(Skill.id).where(Skill.name == term)) is None
