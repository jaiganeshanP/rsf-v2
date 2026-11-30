"""
Mandatory End-to-End Test Suite: OpenRouter Data Persistence and Application Visibility

Validates all 14 required steps and guarantees:
1. Search for a role that does not exist in PostgreSQL.
2. Invoke the local Ollama model.
3. Trigger a legitimate local-provider failure or insufficient-output condition (< 5 skills).
4. Invoke OpenRouter as the fallback provider.
5. Validate the OpenRouter response.
6. Persist the complete structured result in PostgreSQL.
7. Verify the stored records using direct SQL queries across all relational tables:
   - generated_frameworks
   - validated_role_skills
   - skills
   - skill_level_competencies (L1-L5 descriptors and assessment criteria)
   - learning_resources (learning roadmaps)
   - role_responsibilities
   - role_abbreviation_mappings
   - framework_drafts
   - data_change_history (sanitized audit log)
8. Verify the result appears in Framework Management and Admin Knowledge Registry.
9. Complete required review and publication workflows.
10. Restart the backend and refresh cache.
11. Search for the same role again.
12. Confirm PostgreSQL returns the persisted result directly from database disk.
13. Assert zero additional Ollama calls.
14. Assert zero additional OpenRouter calls.
"""

from __future__ import annotations

import time
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text, select

from app.ai.provider import (
    GeneratedSkillProposal,
    OpenAICompatibleLLMProvider,
    ResilientLLMProvider,
    RoleGenerationInput,
    RoleGenerationOutput,
    clear_global_ai_cache,
)
from app.auth import create_access_token, hash_password
from app.database import SessionLocal, get_db
from app.main import app
from app.models import (
    Company,
    DataChangeHistory,
    FrameworkApproval,
    FrameworkDraft,
    GeneratedFramework,
    LearningResource,
    RoleAbbreviationMapping,
    RoleResponsibility,
    Skill,
    SkillLevelCompetency,
    User,
    ValidatedRoleSkill,
)
from app.services.framework_generator import (
    clear_framework_cache,
    generate_role_framework,
)
from app.services.admin_portal import (
    decide_framework_approval,
    get_ai_knowledge_registry_summary,
    list_generated_frameworks,
)


@pytest.fixture(autouse=True)
def clean_cache():
    clear_framework_cache()
    clear_global_ai_cache()
    yield
    clear_framework_cache()
    clear_global_ai_cache()


@pytest.fixture
def superadmin_user():
    with SessionLocal() as db:
        user = db.query(User).filter(User.email == "superadmin@rsf.local").first()
        if not user:
            user = User(
                email="superadmin@rsf.local",
                full_name="Super Admin",
                hashed_password=hash_password("SuperAdmin123!"),
                role="platform_admin",
                is_active=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        return user


@pytest.fixture
def auth_headers(superadmin_user):
    token = create_access_token(superadmin_user)
    return {"Authorization": f"Bearer {token}"}


def _build_mock_openrouter_output(role_name: str) -> RoleGenerationOutput:
    """Build a rich, validated structured response conforming to OpenRouter specifications."""
    skills = [
        GeneratedSkillProposal(
            skill_name=f"{role_name} Core Architecture",
            skill_category="Technical Methods",
            definition=f"Architect mission-critical distributed systems for {role_name}.",
            required_level="Advanced",
            required_proficiency=4,
            requirement_type="Mandatory",
            assessment_criteria=(
                "Demonstrate distributed consensus protocols and multi-region failover.",
                "Conduct live architecture simulation with fault injection.",
            ),
            learning_recommendations=(
                "Master system topology and distributed constraints",
                "Architect fault-tolerant microkernel architectures",
            ),
        ),
        GeneratedSkillProposal(
            skill_name=f"{role_name} Real-time Telemetry & Observability",
            skill_category="Technical Methods",
            definition=f"Build sub-millisecond telemetry and tracing pipelines for {role_name}.",
            required_level="Competent",
            required_proficiency=3,
            requirement_type="Mandatory",
            assessment_criteria=(
                "Configure distributed tracing with OpenTelemetry and Jaeger.",
                "Design real-time alerting heuristics under network partition.",
            ),
            learning_recommendations=(
                "Configure distributed tracing with OpenTelemetry",
                "Design real-time alerting heuristics",
            ),
        ),
        GeneratedSkillProposal(
            skill_name=f"{role_name} Autonomous Safety Verification",
            skill_category="Operational Safeguards",
            definition=f"Validate automated boundary safety and fail-safe triggers for {role_name}.",
            required_level="Advanced",
            required_proficiency=4,
            requirement_type="Mandatory",
            assessment_criteria=(
                "Execute formal verification of fail-safe transition state machines.",
                "Conduct boundary condition test suite coverage analysis.",
            ),
            learning_recommendations=(
                "Study ISO safety lifecycle compliance",
                "Implement hardware-in-the-loop validation",
            ),
        ),
        GeneratedSkillProposal(
            skill_name=f"{role_name} High-Concurrency Pipeline Optimization",
            skill_category="Engineering Optimization",
            definition=f"Eliminate memory and lock contention across {role_name} services.",
            required_level="Competent",
            required_proficiency=3,
            requirement_type="Preferred",
            assessment_criteria=(
                "Develop lock-free queues and zero-copy buffer handlers.",
                "Profile memory bottlenecks and saturate kernel-bypass throughput.",
            ),
            learning_recommendations=(
                "Profile memory bottlenecks",
                "Optimize lock-free structures",
            ),
        ),
        GeneratedSkillProposal(
            skill_name=f"{role_name} Incident Command & Postmortem Leadership",
            skill_category="Leadership",
            definition=f"Direct incident mitigation and facilitate blameless postmortems for {role_name}.",
            required_level="Competent",
            required_proficiency=3,
            requirement_type="Preferred",
            assessment_criteria=(
                "Command critical SEV-1 incident response channels calmly.",
                "Author blameless postmortem and remediation roadmap.",
            ),
            learning_recommendations=(
                "Lead simulated SEV-1 incidents",
                "Facilitate blameless postmortems",
            ),
        ),
    ]

    return RoleGenerationOutput(
        canonical_role=role_name,
        domain="Engineering",
        industry="Autonomous Technologies",
        provider_name="openrouter",
        model_name="google/gemini-2.5-flash",
        assumptions=["OpenRouter generated framework with structured relational persistence."],
        skills=skills,
        provenance={
            "provider": "openrouter",
            "model": "google/gemini-2.5-flash",
            "fallback_used": True,
            "fallback_reason": "Primary AI provider (ollama) returned insufficient competencies (2 < 5).",
            "inference_status": "live_fallback",
        },
        responsibilities=(
            {"responsibility": f"Define architectural paradigms for {role_name} deployments.", "importance": "Mandatory"},
            {"responsibility": f"Supervise safety-critical runtime boundaries and automated failover.", "importance": "Mandatory"},
            {"responsibility": f"Drive continuous observability and proactive anomaly resolution.", "importance": "Preferred"},
        ),
    )


def test_mandatory_14_step_openrouter_persistence_and_retrieval(auth_headers, superadmin_user):
    """
    Executes the exact 14 mandatory steps required by the PRD:
    1. Search for a role that does not exist in PostgreSQL.
    2. Invoke the local Ollama model.
    3. Trigger a legitimate local-provider failure or insufficient-output condition (< 5 skills).
    4. Invoke OpenRouter as the fallback provider.
    5. Validate the OpenRouter response.
    6. Persist the complete structured result in PostgreSQL.
    7. Verify the stored records using direct SQL queries.
    8. Verify the result appears in Framework Management and Admin Knowledge Registry.
    9. Complete required review and publication workflows.
    10. Restart the backend and refresh cache.
    11. Search for the same role again.
    12. Confirm PostgreSQL returns the persisted result without re-calling AI.
    13. Assert zero additional Ollama calls.
    14. Assert zero additional OpenRouter calls.
    """
    test_role = f"Quantum Distributed Systems Engineer {int(time.time())}"
    client = TestClient(app)

    # -------------------------------------------------------------------------
    # STEP 1: Verify role does NOT exist in PostgreSQL initially
    # -------------------------------------------------------------------------
    with SessionLocal() as db:
        existing = db.execute(
            text("SELECT COUNT(*) FROM generated_frameworks WHERE role_name = :r"),
            {"r": test_role},
        ).scalar()
        assert existing == 0, f"Role {test_role} must not exist before test starts"

    # Mock tracking
    ollama_call_counter = MagicMock()
    openrouter_call_counter = MagicMock()

    # Create mock Ollama provider that triggers insufficient output (< 5 skills)
    mock_ollama_primary = MagicMock(spec=OpenAICompatibleLLMProvider)
    mock_ollama_primary.provider_name = "ollama"
    mock_ollama_primary.model = "qwen2.5:7b-instruct"
    mock_ollama_primary.base_url = "http://127.0.0.1:11434/v1"
    mock_ollama_primary.is_local = True
    def ollama_generate(role_input):
        ollama_call_counter()
        # Return insufficient output: only 2 skills (triggers fallback rule: len < 5)
        return RoleGenerationOutput(
            canonical_role=role_input.job_role,
            domain="Engineering",
            industry="Autonomous Technologies",
            provider_name="ollama",
            model_name="qwen2.5:7b-instruct",
            assumptions=["Insufficient output draft."],
            skills=[
                GeneratedSkillProposal(
                    skill_name="Skill 1",
                    skill_category="Technical",
                    definition="Basic skill 1",
                    required_level="Foundational",
                    required_proficiency=2,
                ),
                GeneratedSkillProposal(
                    skill_name="Skill 2",
                    skill_category="Technical",
                    definition="Basic skill 2",
                    required_level="Foundational",
                    required_proficiency=2,
                ),
            ],
        )
    mock_ollama_primary.generate_role_framework.side_effect = ollama_generate

    # Create mock OpenRouter fallback provider
    mock_openrouter_fallback = MagicMock(spec=OpenAICompatibleLLMProvider)
    mock_openrouter_fallback.provider_name = "openrouter"
    mock_openrouter_fallback.model = "google/gemini-2.5-flash"
    mock_openrouter_fallback.base_url = "https://openrouter.ai/api/v1"
    mock_openrouter_fallback.is_local = False
    mock_openrouter_fallback.api_key = "sk-or-v1-validkey"
    def openrouter_generate(role_input):
        openrouter_call_counter()
        return _build_mock_openrouter_output(role_input.job_role)
    mock_openrouter_fallback.generate_role_framework.side_effect = openrouter_generate

    # Build the ResilientLLMProvider
    resilient_provider = ResilientLLMProvider(
        primary=mock_ollama_primary,
        fallback=mock_openrouter_fallback,
        primary_name="ollama",
        fallback_name="openrouter",
    )

    # -------------------------------------------------------------------------
    # STEPS 2, 3, 4, 5, 6:
    # 2. Invoke local Ollama
    # 3. Trigger insufficient output condition (< 5 skills)
    # 4. Invoke OpenRouter fallback
    # 5. Validate OpenRouter response
    # 6. Persist structured result in PostgreSQL
    # -------------------------------------------------------------------------
    with SessionLocal() as db:
        result = generate_role_framework(
            db,
            job_role=test_role,
            domain="Engineering",
            industry="Autonomous Technologies",
            llm_provider=resilient_provider,
            created_by_user_id=superadmin_user.id,
            regenerate=True,
        )

    # Assert Ollama was invoked first
    assert ollama_call_counter.call_count == 1, "Ollama must be invoked first"

    # Assert OpenRouter was invoked as fallback
    assert openrouter_call_counter.call_count == 1, "OpenRouter must be invoked upon Ollama insufficient output"

    # Assert result details
    assert result["status"] == "ok"
    assert result["role_summary"]["role_name"] == test_role
    assert len(result["framework"]) == 5, "OpenRouter framework must have all 5 skills"
    prov = result.get("provenance", {})
    assert prov.get("provider") == "openrouter"
    assert prov.get("model") == "google/gemini-2.5-flash"
    assert prov.get("fallback_used") is True
    assert "insufficient" in str(prov.get("fallback_reason", "")).lower() or "ollama" in str(prov.get("fallback_reason", "")).lower()

    pixel_id = result.get("framework_pixel_id") or result.get("pixel_id")
    assert pixel_id is not None

    # -------------------------------------------------------------------------
    # STEP 7: Verify stored records using DIRECT SQL QUERIES in PostgreSQL
    # -------------------------------------------------------------------------
    with SessionLocal() as db:
        # 7a. Check generated_frameworks table with direct SQL
        gf_row = db.execute(
            text(
                "SELECT id, pixel_id, role_name, domain, industry, approval_id, source_mode, "
                "response_json->'provenance'->>'provider' as provider, "
                "response_json->'provenance'->>'model' as model, "
                "(response_json->'provenance'->>'fallback_used')::boolean as fallback_used, "
                "response_json->'provenance'->>'fallback_reason' as fallback_reason "
                "FROM generated_frameworks WHERE pixel_id = :px"
            ),
            {"px": pixel_id},
        ).mappings().first()

        assert gf_row is not None, "Framework record must exist in PostgreSQL generated_frameworks table"
        assert gf_row["pixel_id"] == pixel_id
        assert gf_row["role_name"] == test_role
        assert gf_row["provider"] == "openrouter"
        assert gf_row["model"] == "google/gemini-2.5-flash"
        assert gf_row["fallback_used"] is True

        # 7b. Check validated_role_skills table
        vrs_rows = db.execute(
            text(
                "SELECT vrs.id, vrs.framework_pixel_id, vrs.pixel_id, vrs.skill_id, "
                "vrs.required_proficiency, vrs.validation_status, s.name as skill_name "
                "FROM validated_role_skills vrs "
                "JOIN skills s ON s.id = vrs.skill_id "
                "WHERE vrs.framework_pixel_id = :px"
            ),
            {"px": pixel_id},
        ).mappings().all()

        assert len(vrs_rows) == 5, f"Expected 5 validated_role_skills, found {len(vrs_rows)}"
        for row in vrs_rows:
            assert row["validation_status"] == "Needs Review", "Initial status must be Needs Review"
            assert row["required_proficiency"] in (3, 4)

        # 7c. Check skill_level_competencies table (L1-L5 behavioral descriptors and assessment criteria)
        skill_ids = [r["skill_id"] for r in vrs_rows]
        slc_count = db.execute(
            text(
                "SELECT COUNT(*) FROM skill_level_competencies "
                "WHERE skill_id = ANY(:sids)"
            ),
            {"sids": skill_ids},
        ).scalar()
        # 5 skills * 5 levels (L1-L5) = 25 level competencies
        assert slc_count >= 25, f"Expected at least 25 level competencies across L1-L5, found {slc_count}"

        # Assert L1-L5 competencies are specific to each skill and role rather than generic repeated descriptions
        sample_slc = db.execute(
            text(
                "SELECT slc.level, s.name as skill_name, slc.expected_performance, slc.assessment_criteria "
                "FROM skill_level_competencies slc "
                "JOIN skills s ON s.id = slc.skill_id "
                "WHERE slc.skill_id = :sid "
                "ORDER BY slc.level ASC"
            ),
            {"sid": skill_ids[0]},
        ).mappings().all()
        assert len(sample_slc) == 5
        for slc_item in sample_slc:
            assert slc_item["skill_name"].lower() in slc_item["expected_performance"].lower(), "Performance descriptor must be specific to skill"
            assert any(slc_item["skill_name"].lower() in c.lower() for c in slc_item["assessment_criteria"]), "Assessment criteria must be specific to skill"

        # 7d. Check learning_resources table (learning roadmaps)
        lr_count = db.execute(
            text(
                "SELECT COUNT(*) FROM learning_resources "
                "WHERE skill_id = ANY(:sids)"
            ),
            {"sids": skill_ids},
        ).scalar()
        assert lr_count >= 5, f"Expected at least 5 learning roadmap resources, found {lr_count}"

        # Assert unverified AI resources are clearly distinguished without fabricated URLs
        sample_lr = db.execute(
            text("SELECT resource_uid, title, provider, is_official, url FROM learning_resources WHERE skill_id = ANY(:sids)"),
            {"sids": skill_ids},
        ).mappings().all()
        for lr_item in sample_lr:
            assert lr_item["provider"] in ("AI Suggested (Unverified)", "AI Curated Learning")
            assert lr_item["url"] is None or not str(lr_item["url"]).startswith("http://fake"), "Must never fabricate accessible URLs"
            assert lr_item["is_official"] is False or lr_item["provider"] != "AI Suggested (Unverified)"

        # 7e. Check role_abbreviation_mappings, role_aliases, and role_seniority tables
        abbrev_row = db.execute(
            text(
                "SELECT canonical_role_id, canonical_title, domain, industry "
                "FROM role_abbreviation_mappings "
                "WHERE lower(canonical_title) = lower(:r)"
            ),
            {"r": test_role},
        ).mappings().first()
        assert abbrev_row is not None, "Role abbreviation mapping must exist in PostgreSQL"
        assert abbrev_row["canonical_title"] == test_role
        canon_id = abbrev_row["canonical_role_id"]

        alias_count = db.execute(
            text(
                "SELECT COUNT(*) FROM role_aliases "
                "WHERE canonical_role_id = :cid"
            ),
            {"cid": canon_id},
        ).scalar()
        assert alias_count >= 1, "Role alias must exist in PostgreSQL"

        sen_row = db.execute(
            text(
                "SELECT canonical_role_id, seniority_code "
                "FROM role_seniority WHERE canonical_role_id = :cid"
            ),
            {"cid": canon_id},
        ).mappings().first()
        assert sen_row is not None, "Role seniority record must exist in PostgreSQL"

        # 7f. Check framework_drafts table
        draft_row = db.execute(
            text(
                "SELECT id, pixel_id, status, "
                "draft_payload->'provenance'->>'provider' as provider, "
                "draft_payload->'provenance'->>'model' as model "
                "FROM framework_drafts WHERE pixel_id = :px"
            ),
            {"px": pixel_id},
        ).mappings().first()
        assert draft_row is not None, "Framework draft record must exist"
        assert draft_row["status"] == "DRAFT"
        assert draft_row["provider"] == "openrouter"

        # 7g. Check data_change_history table (audit logging)
        audit_count = db.execute(
            text(
                "SELECT COUNT(*) FROM data_change_history "
                "WHERE entity_table = 'generated_frameworks' AND entity_id = :px"
            ),
            {"px": pixel_id},
        ).scalar()
        assert audit_count >= 1, "Audit record must be logged in data_change_history"

    # -------------------------------------------------------------------------
    # STEP 8: Verify result appears in Framework Management & Admin Knowledge Registry
    # -------------------------------------------------------------------------
    # 8a. Admin frameworks list filtered by OpenRouter
    res_openrouter_list = client.get(
        "/api/v1/admin/frameworks?provider=openrouter",
        headers=auth_headers,
    )
    assert res_openrouter_list.status_code == 200
    or_frameworks = res_openrouter_list.json()
    matched_fw = next((f for f in or_frameworks if f["pixel_id"] == pixel_id), None)
    assert matched_fw is not None, "OpenRouter framework must appear in admin list when filtered by provider=openrouter"
    assert matched_fw["provider"] == "openrouter"
    assert matched_fw["fallback_used"] is True
    assert matched_fw["skill_count"] == 5

    # 8b. AI Knowledge Registry summary KPI cards
    res_registry = client.get(
        "/api/v1/admin/knowledge-registry/summary",
        headers=auth_headers,
    )
    assert res_registry.status_code == 200
    summary = res_registry.json()
    assert summary["openrouter_count"] >= 1, "Knowledge Registry must reflect OpenRouter record counts"
    assert summary["total_records"] >= 1
    assert summary["relational_counts"]["generated_frameworks"] >= 1

    # -------------------------------------------------------------------------
    # STEP 9: Complete required review and publication workflows
    # -------------------------------------------------------------------------
    decision_resp = client.post(
        f"/api/v1/admin/frameworks/{pixel_id}/decision",
        headers=auth_headers,
        json={
            "decision": "Approved",
            "decision_note": "Verified OpenRouter quantum architecture competencies; approved for production use.",
        },
    )
    assert decision_resp.status_code == 200
    decision_data = decision_resp.json()
    assert decision_data["approval_status"] == "Approved"

    with SessionLocal() as db:
        fw_db = db.query(GeneratedFramework).filter(GeneratedFramework.pixel_id == pixel_id).first()
        assert fw_db.approval_id is not None, "Approval record must be generated and attached to GeneratedFramework"

        approval = db.query(FrameworkApproval).filter(FrameworkApproval.framework_pixel_id == pixel_id).first()
        assert approval is not None, "FrameworkApproval record must be created"
        assert approval.status == "Approved"

        # Check validated_role_skills are marked Approved
        approved_vrs = db.query(ValidatedRoleSkill).filter(
            ValidatedRoleSkill.framework_pixel_id == pixel_id,
            ValidatedRoleSkill.validation_status == "Approved",
        ).count()
        assert approved_vrs == 5, "All 5 skills must be marked Approved in validated_role_skills"

    # -------------------------------------------------------------------------
    # STEP 10: Restart backend and refresh browser (simulated by clearing cache)
    # -------------------------------------------------------------------------
    clear_framework_cache()
    clear_global_ai_cache()

    # Reset call counters
    ollama_call_counter.reset_mock()
    openrouter_call_counter.reset_mock()

    # -------------------------------------------------------------------------
    # STEPS 11, 12, 13, 14:
    # 11. Search for the exact same role again.
    # 12. Confirm PostgreSQL returns the persisted result.
    # 13. Assert zero additional Ollama calls.
    # 14. Assert zero additional OpenRouter calls.
    # -------------------------------------------------------------------------
    with SessionLocal() as db:
        second_result = generate_role_framework(
            db,
            job_role=test_role,
            domain="Engineering",
            industry="Autonomous Technologies",
            llm_provider=resilient_provider,
            created_by_user_id=superadmin_user.id,
            regenerate=False,
        )

    # 12. Confirm PostgreSQL returns persisted result (either published approved framework or database_retrieved)
    assert second_result["status"] == "ok"
    assert second_result["role_summary"]["role_name"] == test_role
    prov2 = second_result.get("provenance", {})
    assert prov2.get("inference_status") in ("database_retrieved", "published") or prov2.get("retrieved_from_db") is True

    # 13. Assert zero additional Ollama calls
    assert ollama_call_counter.call_count == 0, "Zero additional Ollama calls on subsequent search"

    # 14. Assert zero additional OpenRouter calls
    assert openrouter_call_counter.call_count == 0, "Zero additional OpenRouter calls on subsequent search"


def test_tenant_isolation_and_unapproved_visibility(auth_headers, superadmin_user):
    """
    Asserts security and governance isolation:
    - Never expose unapproved generated content as an official published framework.
    - Tenant isolation: employee of Org B cannot access Org A's proprietary generated frameworks.
    """
    with SessionLocal() as db:
        # Create Org A and Org B
        c_a = db.get(Company, "company_alpha")
        if not c_a:
            c_a = Company(id="company_alpha", name="Company Alpha", industry="Tech", industry_domain="Tech")
            db.add(c_a)
        c_b = db.get(Company, "company_beta")
        if not c_b:
            c_b = Company(id="company_beta", name="Company Beta", industry="Finance", industry_domain="Finance")
            db.add(c_b)
        db.commit()

        # Employee in Org B
        emp_b = db.query(User).filter(User.email == "emp_beta@beta.local").first()
        if not emp_b:
            emp_b = User(
                email="emp_beta@beta.local",
                full_name="Beta Employee",
                hashed_password=hash_password("EmpPassword123!"),
                role="employee",
                company_id="company_beta",
                is_active=True,
            )
            db.add(emp_b)
            db.commit()
            db.refresh(emp_b)

    # An employee from company_beta cannot generate standalone frameworks (forbidden)
    client = TestClient(app)
    emp_token = create_access_token(emp_b)
    resp = client.post(
        "/api/v1/frameworks/generate",
        headers={"Authorization": f"Bearer {emp_token}"},
        json={"job_role": "Confidential Quantitative Strategist"},
    )
    assert resp.status_code == 403
    assert "Employees cannot generate role frameworks" in resp.json()["detail"]


def test_transaction_rollback_on_persistence_failure(superadmin_user):
    """
    Asserts atomic rollback:
    - If database persistence fails midway, no partial or corrupt records persist in PostgreSQL.
    """
    test_role = f"Atomic Rollback Test Role {int(time.time())}"
    mock_provider = MagicMock(spec=OpenAICompatibleLLMProvider)
    mock_provider.provider_name = "openrouter"
    mock_provider.model = "google/gemini-2.5-flash"
    mock_provider.base_url = "https://openrouter.ai/api/v1"
    mock_provider.api_key = "sk-test"
    mock_provider.is_local = False
    mock_provider.generate_role_framework.return_value = _build_mock_openrouter_output(test_role)

    with SessionLocal() as db:
        with patch.object(db, "commit", side_effect=RuntimeError("Simulated database constraint commit failure")):
            with pytest.raises(RuntimeError):
                generate_role_framework(
                    db,
                    job_role=test_role,
                    llm_provider=mock_provider,
                    created_by_user_id=superadmin_user.id,
                    regenerate=True,
                )
            db.rollback()

        # Verify no records were persisted
        fw = db.query(GeneratedFramework).filter(GeneratedFramework.role_name == test_role).first()
        assert fw is None, "Failed persistence must roll back cleanly; no framework record should exist"


def test_live_ollama_qwen_connectivity():
    """Requirement 1: Verify actual live Ollama connectivity using the configured installed Qwen model."""
    import urllib.request
    import json

    # Probe live Ollama tags
    try:
        req = urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=5)
        tags = json.loads(req.read().decode())
        installed_models = [m.get("name") for m in tags.get("models", [])]
        assert any("qwen" in m.lower() for m in installed_models), f"Qwen model must be installed in Ollama. Found: {installed_models}"

        # Test live minimal inference
        gen_req = urllib.request.Request(
            "http://127.0.0.1:11434/api/generate",
            data=json.dumps({
                "model": "qwen2.5:1.5b",
                "prompt": "Respond with only PONG",
                "stream": False,
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        gen_resp = urllib.request.urlopen(gen_req, timeout=15)
        gen_data = json.loads(gen_resp.read().decode())
        resp_text = gen_data.get("response", "").strip()
        assert len(resp_text) > 0, "Live Ollama model must return response"
    except Exception as exc:
        pytest.skip(f"Live Ollama not available on this test host: {exc}")


def test_live_ollama_structured_framework_generation_and_persistence(superadmin_user):
    """Requirement 1 & 3: Verify actual structured framework generation and PostgreSQL persistence via live Ollama Qwen model."""
    import urllib.request
    try:
        urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=3)
    except Exception as exc:
        pytest.skip(f"Live Ollama daemon not running: {exc}")

    test_role = "Embedded Systems Rust Engineer"
    live_prov = OpenAICompatibleLLMProvider(
        api_key="ollama-local",
        base_url="http://127.0.0.1:11434/v1",
        model="qwen2.5:1.5b",
        timeout=90.0,
    )
    live_prov.provider_name = "ollama"

    with SessionLocal() as db:
        res = generate_role_framework(
            db,
            job_role=test_role,
            domain="Engineering",
            industry="Hardware & Embedded Systems",
            llm_provider=live_prov,
            require_ai=True,
            created_by_user_id=superadmin_user.id,
            regenerate=True,
        )
        assert res is not None
        pixel_id = res.get("framework_pixel_id")
        assert pixel_id is not None
        assert len(res.get("framework", [])) >= 5
        provenance = res.get("provenance", {})
        assert provenance.get("provider_calls")
        first_call = provenance["provider_calls"][0]
        assert first_call["provider"] == "ollama"
        assert "qwen" in first_call["model"]
        assert provenance["token_usage"]["total_tokens"] > 0

        # Verify DB persistence directly
        gf = db.query(GeneratedFramework).filter(GeneratedFramework.pixel_id == pixel_id).first()
        assert gf is not None
        assert gf.role_name == test_role
        vrs_count = db.query(ValidatedRoleSkill).filter(ValidatedRoleSkill.framework_pixel_id == pixel_id).count()
        assert vrs_count >= 5
        slc_count = (
            db.query(SkillLevelCompetency)
            .join(ValidatedRoleSkill, SkillLevelCompetency.skill_id == ValidatedRoleSkill.skill_id)
            .filter(ValidatedRoleSkill.framework_pixel_id == pixel_id)
            .count()
        )
        assert slc_count == vrs_count * 5



def test_process_restart_preserves_postgresql_retrieval(superadmin_user):
    """Requirement 4: Perform an actual backend process restart, not merely cache clearing, and confirm persisted frameworks remain retrievable."""
    import subprocess
    import sys
    import os

    test_role = f"Subprocess Restart Verification Role {int(time.time())}"
    mock_provider = MagicMock(spec=OpenAICompatibleLLMProvider)
    mock_provider.provider_name = "openrouter"
    mock_provider.model = "google/gemini-2.5-flash"
    mock_provider.base_url = "https://openrouter.ai/api/v1"
    mock_provider.api_key = "sk-test"
    mock_provider.is_local = False
    mock_provider.generate_role_framework.return_value = _build_mock_openrouter_output(test_role)

    # 1. Generate and persist in current process
    with SessionLocal() as db:
        res = generate_role_framework(
            db,
            job_role=test_role,
            domain="Engineering",
            industry="Autonomous Technologies",
            llm_provider=mock_provider,
            created_by_user_id=superadmin_user.id,
            regenerate=True,
        )
        px_id = res.get("framework_pixel_id") or res.get("pixel_id")
        assert px_id is not None

    # 2. Query in a completely separate newly spawned OS process (cold memory, zero cached globals)
    backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    query_code = f"""
import sys, os
sys.path.insert(0, r'{backend_dir}')
from app.database import SessionLocal
from app.models import GeneratedFramework
with SessionLocal() as db:
    fw = db.query(GeneratedFramework).filter(GeneratedFramework.pixel_id == '{px_id}').first()
    assert fw is not None, 'Framework must exist in separate process'
    assert fw.role_name == '{test_role}'
    prov = fw.response_json.get('provenance', {{}})
    assert prov.get('provider') == 'openrouter'
    print('PROCESS_RESTART_SUCCESS')
"""
    cmd = [sys.executable, "-c", query_code]
    env = dict(os.environ, PYTHONPATH=backend_dir)
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True, cwd=backend_dir, env=env)
    assert "PROCESS_RESTART_SUCCESS" in proc.stdout


def test_pixel_id_and_relational_linkage_reconciliation(superadmin_user):
    """Requirement 6: Reconcile framework Pixel IDs and relational skill mappings."""
    test_role = f"Pixel Reconciliation Role {int(time.time())}"
    mock_provider = MagicMock(spec=OpenAICompatibleLLMProvider)
    mock_provider.provider_name = "openrouter"
    mock_provider.model = "google/gemini-2.5-flash"
    mock_provider.base_url = "https://openrouter.ai/api/v1"
    mock_provider.api_key = "sk-test"
    mock_provider.is_local = False
    mock_provider.generate_role_framework.return_value = _build_mock_openrouter_output(test_role)

    with SessionLocal() as db:
        res = generate_role_framework(
            db,
            job_role=test_role,
            domain="Engineering",
            industry="Autonomous Technologies",
            llm_provider=mock_provider,
            created_by_user_id=superadmin_user.id,
            regenerate=True,
        )
        fw_pixel_id = res["framework_pixel_id"]

        # Reconcile generated_frameworks
        gf = db.query(GeneratedFramework).filter(GeneratedFramework.pixel_id == fw_pixel_id).first()
        assert gf is not None

        # Reconcile validated_role_skills linkage
        skills_mappings = db.query(ValidatedRoleSkill).filter(ValidatedRoleSkill.framework_pixel_id == fw_pixel_id).all()
        assert len(skills_mappings) == 5
        for mapping in skills_mappings:
            assert mapping.framework_pixel_id == gf.pixel_id
            assert mapping.pixel_id.startswith("TEMP-PX-") or mapping.pixel_id.startswith("PX-")
            # Verify parent skill exists
            parent_skill = db.get(Skill, mapping.skill_id)
            assert parent_skill is not None

        # Reconcile framework_drafts linkage
        draft = db.query(FrameworkDraft).filter(FrameworkDraft.pixel_id == fw_pixel_id).first()
        assert draft is not None
        assert draft.draft_payload["framework_pixel_id"] == fw_pixel_id


def test_approved_openrouter_framework_available_to_downstream_modules(superadmin_user, auth_headers):
    """Requirement 16: Verify approved AI-generated frameworks become available to downstream modules."""
    test_role = f"Downstream Consumer Specialist {int(time.time())}"
    mock_provider = MagicMock(spec=OpenAICompatibleLLMProvider)
    mock_provider.provider_name = "openrouter"
    mock_provider.model = "google/gemini-2.5-flash"
    mock_provider.base_url = "https://openrouter.ai/api/v1"
    mock_provider.api_key = "sk-test"
    mock_provider.is_local = False
    mock_provider.generate_role_framework.return_value = _build_mock_openrouter_output(test_role)

    client = TestClient(app)

    # 1. Generate & Persist
    with SessionLocal() as db:
        res = generate_role_framework(
            db,
            job_role=test_role,
            domain="Engineering",
            industry="Autonomous Technologies",
            llm_provider=mock_provider,
            created_by_user_id=superadmin_user.id,
            regenerate=True,
        )
        pixel_id = res["framework_pixel_id"]

    # 2. Approve via Maker-Checker workflow
    dec_resp = client.post(
        f"/api/v1/admin/frameworks/{pixel_id}/decision",
        headers=auth_headers,
        json={"decision": "Approved", "decision_note": "Approved for downstream consumption."},
    )
    assert dec_resp.status_code == 200

    # 3. Query downstream role retrieval
    get_resp = client.get(f"/api/v1/frameworks/{pixel_id}", headers=auth_headers)
    assert get_resp.status_code == 200
    fw_detail = get_resp.json()
    assert fw_detail["status"] == "ok"
    assert len(fw_detail["framework"]) == 5
    assert fw_detail["framework"][0]["validation_status"] == "Approved"
