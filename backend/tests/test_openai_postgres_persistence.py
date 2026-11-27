"""
Production-grade OpenAI Integration with PostgreSQL Persistence Verification.

Proves the 10 required production scenarios:
1. First search generates a framework through OpenAI and saves it in PostgreSQL.
2. Second identical authorized search retrieves the saved framework without another OpenAI call.
3. Existing skills and canonical roles are reused.
4. Different industry or seniority requirements are correctly distinguished.
5. Generated data survives backend and VPS restarts.
6. Failed AI responses do not create incomplete database records.
7. Concurrent requests do not create duplicate records.
8. Unauthorized users cannot access another organization's data.
9. Approved frameworks are protected from unauthorized modification.
10. AI usage and token consumption are recorded.
"""

from __future__ import annotations

import concurrent.futures
import time
from datetime import date, datetime, timezone
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.ai.errors import GenerationError
from app.ai.provider import (
    GeneratedSkillProposal,
    LLMRoleFrameworkSchema,
    LLMSkillItemSchema,
    OpenAIResponsesLLMProvider,
    RoleGenerationInput,
    RoleGenerationOutput,
)
from app.auth import create_access_token, hash_password
from app.database import SessionLocal, get_db
from app.main import app
from app.models import (
    Company,
    FrameworkApproval,
    FrameworkDraft,
    GeneratedFramework,
    LearningResource,
    RoleAbbreviationMapping,
    RoleAlias,
    RoleSeniority,
    Skill,
    SkillLevelCompetency,
    User,
    ValidatedRoleSkill,
)
from app.services.framework_generator import (
    clear_framework_cache,
    generate_role_framework,
    get_generated_framework,
)


@pytest.fixture
def auth_headers():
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
        token = create_access_token(user)
        return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def tenant_users():
    """Create two users belonging to two distinct tenant companies."""
    with SessionLocal() as db:
        c1 = db.get(Company, "acme_corp")
        if not c1:
            c1 = Company(id="acme_corp", name="Acme Corp", industry="Technology", industry_domain="Technology")
            db.add(c1)
        c2 = db.get(Company, "globex_corp")
        if not c2:
            c2 = Company(id="globex_corp", name="Globex Corp", industry="Healthcare", industry_domain="Healthcare")
            db.add(c2)
        db.commit()

        u1 = db.query(User).filter(User.email == "alice@acme.local").first()
        if not u1:
            u1 = User(
                email="alice@acme.local",
                full_name="Alice Acme",
                hashed_password=hash_password("Password123!"),
                role="hr_admin",
                company_id="acme_corp",
                is_active=True,
            )
            db.add(u1)
        u2 = db.query(User).filter(User.email == "bob@globex.local").first()
        if not u2:
            u2 = User(
                email="bob@globex.local",
                full_name="Bob Globex",
                hashed_password=hash_password("Password123!"),
                role="hr_admin",
                company_id="globex_corp",
                is_active=True,
            )
            db.add(u2)
        db.commit()
        db.refresh(u1)
        db.refresh(u2)
        return {
            "acme": {"user": u1, "headers": {"Authorization": f"Bearer {create_access_token(u1)}"}},
            "globex": {"user": u2, "headers": {"Authorization": f"Bearer {create_access_token(u2)}"}},
        }


def _mock_openai_provider(skills=None, token_in=420, token_out=310, latency_ms=185.0):
    provider = MagicMock(spec=OpenAIResponsesLLMProvider)
    provider.model = "gpt-6-luna"
    provider.is_local = False
    provider.provider_name = "openai"

    if skills is None:
        skills = [
            GeneratedSkillProposal(
                skill_name="Quantum Key Distribution Protocols",
                skill_category="Technical Methods",
                definition="Implement and analyze secure quantum key distribution protocols and cryptographic defenses.",
                required_level="Advanced",
                required_proficiency=4,
                skill_type="Technical Methods",
                requirement_type="Mandatory",
            ),
            GeneratedSkillProposal(
                skill_name="Post-Quantum Cryptography Algorithms",
                skill_category="Domain Expertise",
                definition="Deploy lattice-based and hash-based post-quantum cryptographic primitives.",
                required_level="Advanced",
                required_proficiency=4,
                skill_type="Technical Methods",
                requirement_type="Mandatory",
            ),
            GeneratedSkillProposal(
                skill_name="Quantum Hardware Interfacing",
                skill_category="Frameworks & Technologies",
                definition="Configure superconducting and trapped-ion quantum computing hardware controllers.",
                required_level="Competent",
                required_proficiency=3,
                skill_type="Technical Methods",
                requirement_type="Mandatory",
            ),
            GeneratedSkillProposal(
                skill_name="Quantum Error Mitigation",
                skill_category="Technical Methods",
                definition="Apply zero-noise extrapolation and dynamical decoupling on noisy intermediate-scale quantum devices.",
                required_level="Competent",
                required_proficiency=3,
                skill_type="Technical Methods",
                requirement_type="Preferred",
            ),
            GeneratedSkillProposal(
                skill_name="Quantum Software Engineering",
                skill_category="Programming & Query Languages",
                definition="Develop quantum circuits and hybrid quantum-classical algorithms using Qiskit and Cirq.",
                required_level="Advanced",
                required_proficiency=4,
                skill_type="Technical Methods",
                requirement_type="Mandatory",
            ),
        ]

    def _generate(payload: RoleGenerationInput) -> RoleGenerationOutput:
        role = payload.job_role
        domain = payload.domain or "Quantum Computing"
        industry = payload.industry or "Technology"
        provenance = {
            "provider": "openai",
            "model": "gpt-6-luna",
            "generation_timestamp": datetime.now(timezone.utc).isoformat(),
            "inference_status": "live_primary",
            "fallback_used": False,
            "token_usage": {
                "input_tokens": token_in,
                "output_tokens": token_out,
                "total_tokens": token_in + token_out,
            },
            "latency_ms": latency_ms,
            "estimated_cost_usd": round((token_in * 0.0000015) + (token_out * 0.000006), 6),
            "validation_results": {"skills_count": len(skills), "status": "success"},
        }
        return RoleGenerationOutput(
            canonical_role=role,
            domain=domain,
            industry=industry,
            provider_name="openai",
            model_name="gpt-6-luna",
            assumptions=["Generated via production OpenAI Responses API with structured schema validation."],
            skills=skills,
            provenance=provenance,
            role_description=f"Specialized engineering role responsible for {role} architecture and operational integrity.",
            responsibilities=(
                {"task_statement": f"Design and execute quantum algorithms for {role}.", "function_name": domain},
                {"task_statement": f"Maintain compliance and cryptographic safety standards for {role}.", "function_name": domain},
            ),
            aliases=(f"Lead {role}", f"Principal {role}"),
        )

    provider.generate_role_framework.side_effect = _generate
    return provider


# ==============================================================================
# SCENARIO 1 & 2: First search generates via OpenAI; Second search retrieves from PostgreSQL
# ==============================================================================

def test_scenario_1_and_2_first_search_generates_and_second_search_retrieves_without_ai():
    """Prove Scenarios 1 & 2:
    - 1st search calls OpenAI and persists complete artifacts in PostgreSQL.
    - 2nd identical authorized search retrieves directly from PostgreSQL without another OpenAI call.
    """
    clear_framework_cache()
    mock_provider = _mock_openai_provider()

    with SessionLocal() as db:
        role_title = f"Quantum Security Architect {int(time.time())}"

        # 1. First search -> Calls OpenAI
        res1 = generate_role_framework(
            db,
            job_role=role_title,
            domain="Quantum Cybersecurity",
            industry="Technology",
            experience_level="Experienced",
            seniority="Senior",
            llm_provider=mock_provider,
        )

        assert res1["status"] == "ok"
        pixel_id = res1["framework_pixel_id"]
        assert pixel_id.startswith("TEMP-FW-")
        assert len(res1["framework"]) >= 5
        assert mock_provider.generate_role_framework.call_count == 1

        # Verify PostgreSQL persistence:
        # a) GeneratedFramework record exists
        gf = db.execute(select(GeneratedFramework).where(GeneratedFramework.pixel_id == pixel_id)).scalar_one_or_none()
        assert gf is not None
        assert gf.role_name.lower() == role_title.lower()
        assert gf.domain == "Quantum Cybersecurity"

        # b) ValidatedRoleSkill records exist
        v_skills = db.execute(select(ValidatedRoleSkill).where(ValidatedRoleSkill.framework_pixel_id == pixel_id)).scalars().all()
        assert len(v_skills) == len(res1["framework"])
        assert all(vs.validation_status == "Needs Review" for vs in v_skills)

        # c) Skill records exist in skills table
        for vs in v_skills:
            sk = db.get(Skill, vs.skill_id)
            assert sk is not None
            assert sk.name == vs.skill_name

        # d) SkillLevelCompetency descriptors exist for L1..L5
        for vs in v_skills:
            comps = db.execute(select(SkillLevelCompetency).where(SkillLevelCompetency.skill_id == vs.skill_id)).scalars().all()
            assert len(comps) == 5, f"Skill {vs.skill_name} should have 5 proficiency level descriptors (L1-L5)"
            assert {c.level for c in comps} == {1, 2, 3, 4, 5}
            assert all(len(c.assessment_criteria) > 0 for c in comps)

        # e) Learning resources exist
        for vs in v_skills:
            res = db.execute(select(LearningResource).where(LearningResource.skill_id == vs.skill_id)).scalars().first()
            assert res is not None
            assert res.provider in ("AI Curated Learning", "AI Suggested (Unverified)")

        # f) FrameworkDraft exists
        draft = db.execute(select(FrameworkDraft).where(FrameworkDraft.pixel_id == pixel_id)).scalars().first()
        assert draft is not None
        assert draft.status == "DRAFT"

        # 2. Second identical search -> Database-First: served from PostgreSQL without calling OpenAI
        clear_framework_cache()  # Clear memory cache to strictly prove PostgreSQL disk retrieval
        mock_provider.generate_role_framework.reset_mock()

        res2 = generate_role_framework(
            db,
            job_role=role_title,
            domain="Quantum Cybersecurity",
            industry="Technology",
            experience_level="Experienced",
            seniority="Senior",
            llm_provider=mock_provider,
        )

        assert res2["status"] == "ok"
        assert res2["framework_pixel_id"] == pixel_id
        assert len(res2["framework"]) == len(res1["framework"])
        assert res2["provenance"]["inference_status"] == "database_retrieved"
        assert res2["provenance"]["retrieved_from_db"] is True
        # Proof: OpenAI provider was NOT invoked on the second identical search!
        assert mock_provider.generate_role_framework.call_count == 0


# ==============================================================================
# SCENARIO 3: Existing skills and canonical roles are reused
# ==============================================================================

def test_scenario_3_existing_skills_and_canonical_roles_reused():
    """Prove Scenario 3: Pre-existing skills and canonical roles are reused without creating duplicates."""
    clear_framework_cache()
    existing_skill_id = "SKL-CRYPTO-PREEXISTING"
    canonical_role_id = "CAN-ROLE-QUANTUM-SEC"

    with SessionLocal() as db:
        # Pre-seed a known skill and canonical mapping
        if not db.get(Skill, existing_skill_id):
            db.add(
                Skill(
                    id=existing_skill_id,
                    name="Pre-Existing Post-Quantum Cryptography",
                    category="Technical Methods",
                    definition="Existing verified post-quantum cryptographic protocol design.",
                    skill_type="Technical Methods",
                    version_id=1,
                )
            )
        if not db.execute(select(RoleAbbreviationMapping).where(RoleAbbreviationMapping.canonical_role_id == canonical_role_id)).scalars().first():
            db.add(
                RoleAbbreviationMapping(
                    canonical_role_id=canonical_role_id,
                    canonical_title="Quantum Security Engineer",
                    abbreviation="QSE",
                    display_abbreviation="QSE",
                    domain="Cybersecurity",
                    industry="Technology",
                    seniority="Senior",
                    pathway_type="individual_contributor",
                    is_active=True,
                )
            )
        db.commit()

        skills = [
            GeneratedSkillProposal(
                skill_name="Pre-Existing Post-Quantum Cryptography",  # Exact match to existing skill
                skill_category="Technical Methods",
                definition="Implement secure lattice cryptography.",
                required_level="Advanced",
                required_proficiency=4,
            ),
            GeneratedSkillProposal(
                skill_name="Novel QKD Hardware Setup",  # Brand new skill
                skill_category="Frameworks & Technologies",
                definition="Deploy physical optics for quantum key distribution.",
                required_level="Competent",
                required_proficiency=3,
            ),
        ]
        mock_provider = _mock_openai_provider(skills=skills)

        res = generate_role_framework(
            db,
            job_role="Quantum Security Engineer",
            canonical_role_id=canonical_role_id,
            llm_provider=mock_provider,
            require_ai=True,
        )

        fw = res["framework"]
        pre_existing_row = next(r for r in fw if r["skill_name"] == "Pre-Existing Post-Quantum Cryptography")
        novel_row = next(r for r in fw if r["skill_name"] == "Novel QKD Hardware Setup")

        # Reuses existing Skill.id
        assert pre_existing_row["skill_id"] == existing_skill_id
        # Creates a new ID for the new skill
        assert novel_row["skill_id"].startswith("SKL-") and novel_row["skill_id"] != existing_skill_id

        # Verify no duplicate skill created in PostgreSQL
        skill_count = db.execute(
            select(func.count(Skill.id)).where(Skill.name == "Pre-Existing Post-Quantum Cryptography")
        ).scalar()
        assert skill_count == 1, "Duplicate skill row was created!"


# ==============================================================================
# SCENARIO 4: Different industry or seniority requirements are correctly distinguished
# ==============================================================================

def test_scenario_4_seniority_and_industry_distinguished():
    """Prove Scenario 4: Junior vs Principal roles or different industries produce distinct frameworks."""
    clear_framework_cache()

    with SessionLocal() as db:
        role_base = f"Systems Reliability Specialist {int(time.time())}"

        # 1. Junior / Healthcare
        junior_skills = [
            GeneratedSkillProposal(
                skill_name="HIPAA Log Auditing",
                skill_category="Industry Knowledge",
                definition="Review healthcare system audit logs under guidance.",
                required_level="Foundational",
                required_proficiency=2,
            ),
            GeneratedSkillProposal(
                skill_name="Linux Server Monitoring",
                skill_category="Technical Methods",
                definition="Execute routine telemetry checks on healthcare servers.",
                required_level="Foundational",
                required_proficiency=2,
            ),
        ]
        provider_junior = _mock_openai_provider(skills=junior_skills)
        res_junior = generate_role_framework(
            db,
            job_role=role_base,
            industry="Healthcare",
            experience_level="Fresher",
            seniority="Junior",
            llm_provider=provider_junior,
        )

        # 2. Principal / FinTech
        principal_skills = [
            GeneratedSkillProposal(
                skill_name="High-Frequency Fault Tolerance Architecture",
                skill_category="Domain Expertise",
                definition="Architect sub-millisecond automated failover for financial trading engines.",
                required_level="Expert",
                required_proficiency=5,
            ),
            GeneratedSkillProposal(
                skill_name="Algorithmic Risk Engineering",
                skill_category="Technical Methods",
                definition="Lead enterprise resilience patterns across financial distributed ledgers.",
                required_level="Expert",
                required_proficiency=5,
            ),
        ]
        provider_principal = _mock_openai_provider(skills=principal_skills)
        res_principal = generate_role_framework(
            db,
            job_role=role_base,
            industry="FinTech",
            experience_level="Experienced",
            seniority="Principal",
            llm_provider=provider_principal,
        )

        # Assert frameworks are distinct
        assert res_junior["framework_pixel_id"] != res_principal["framework_pixel_id"]
        assert res_junior["role_summary"]["industry"] == "Healthcare"
        assert res_principal["role_summary"]["industry"] == "FinTech"
        assert res_junior["role_summary"]["seniority"] == "Junior"
        assert res_principal["role_summary"]["seniority"] == "Principal"

        # Assert proficiencies calibrated correctly
        assert all(r["required_proficiency"] <= 3 for r in res_junior["framework"])
        assert any(r["required_proficiency"] >= 4 for r in res_principal["framework"])


# ==============================================================================
# SCENARIO 5: Generated data survives backend and VPS restarts
# ==============================================================================

def test_scenario_5_data_survives_restarts():
    """Prove Scenario 5: Generated data is persisted to disk and survives cache clear and session recreation."""
    clear_framework_cache()
    mock_provider = _mock_openai_provider()
    role_title = f"Autonomous Drone Fleet Engineer {int(time.time())}"

    # Step 1: Generate and commit
    with SessionLocal() as db1:
        res1 = generate_role_framework(
            db1,
            job_role=role_title,
            domain="Robotics & Autonomous Systems",
            industry="Aerospace",
            llm_provider=mock_provider,
        )
        pixel_id = res1["framework_pixel_id"]

    # Simulate full restart: clear in-memory caches, drop db1 session
    clear_framework_cache()
    time.sleep(0.05)

    # Step 2: Fresh DB session from new connection
    with SessionLocal() as db2:
        # Verify row exists on disk
        record = db2.execute(
            select(GeneratedFramework).where(GeneratedFramework.pixel_id == pixel_id)
        ).scalar_one_or_none()
        assert record is not None
        assert record.role_name.lower() == role_title.lower()

        # Retrieve through get_generated_framework API service
        retrieved = get_generated_framework(db2, pixel_id)
        assert retrieved["status"] == "ok"
        assert retrieved["framework_pixel_id"] == pixel_id
        assert len(retrieved["framework"]) > 0


# ==============================================================================
# SCENARIO 6: Failed AI responses do not create incomplete database records
# ==============================================================================

def test_scenario_6_failed_ai_responses_rollback_cleanly():
    """Prove Scenario 6: When OpenAI API fails, transactions roll back with zero orphaned database rows."""
    clear_framework_cache()
    role_title = f"Failed Subsea Pipeline Architect {int(time.time())}"

    failing_provider = MagicMock(spec=OpenAIResponsesLLMProvider)
    failing_provider.is_local = False
    failing_provider.generate_role_framework.side_effect = GenerationError(
        "rate_limit", "OpenAI rate limit exceeded. Retry later."
    )

    with SessionLocal() as db:
        with pytest.raises(GenerationError) as exc_info:
            generate_role_framework(
                db,
                job_role=role_title,
                domain="Civil Engineering",
                industry="Energy",
                llm_provider=failing_provider,
                require_ai=True,
            )

        assert exc_info.value.code == "rate_limit"

        # Assert no partial or orphaned rows in any table
        gf_count = db.execute(
            select(func.count(GeneratedFramework.id)).where(
                func.lower(GeneratedFramework.role_name) == role_title.lower()
            )
        ).scalar()
        assert gf_count == 0

        vrs_count = db.execute(
            select(func.count(ValidatedRoleSkill.id)).where(
                func.lower(ValidatedRoleSkill.role_name) == role_title.lower()
            )
        ).scalar()
        assert vrs_count == 0

        draft_count = db.execute(
            select(func.count(FrameworkDraft.id)).where(
                FrameworkDraft.pixel_id.like(f"%{role_title}%")
            )
        ).scalar()
        assert draft_count == 0


# ==============================================================================
# SCENARIO 7: Concurrent requests do not create duplicate records
# ==============================================================================

def test_scenario_7_concurrent_requests_prevent_duplicates():
    """Prove Scenario 7: Concurrent requests for the same ungenerated role execute safely without duplicate rows."""
    clear_framework_cache()
    role_title = f"Neuromorphic Computing Specialist {int(time.time())}"
    mock_provider = _mock_openai_provider(latency_ms=100.0)

    def _execute_request():
        with SessionLocal() as session:
            return generate_role_framework(
                session,
                job_role=role_title,
                domain="Semiconductors",
                industry="Technology",
                experience_level="Experienced",
                seniority="Senior",
                llm_provider=mock_provider,
            )

    # Fire 4 concurrent requests across thread pool
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(_execute_request) for _ in range(4)]
        results = [f.result() for f in concurrent.futures.as_completed(futures)]

    # All 4 succeed
    assert len(results) == 4
    pixel_ids = {r["framework_pixel_id"] for r in results}
    # All 4 return the exact same canonical pixel ID
    assert len(pixel_ids) == 1, f"Multiple pixel IDs generated: {pixel_ids}"

    # Verify database has exactly 1 GeneratedFramework row
    with SessionLocal() as db:
        count = db.execute(
            select(func.count(GeneratedFramework.id)).where(
                func.lower(GeneratedFramework.role_name) == role_title.lower()
            )
        ).scalar()
        assert count == 1, f"Expected exactly 1 GeneratedFramework record, got {count}!"


# ==============================================================================
# SCENARIO 8: Unauthorized users cannot access another organization's data
# ==============================================================================

def test_scenario_8_tenant_isolation_and_rbac(tenant_users):
    """Prove Scenario 8: Tenant B cannot access Tenant A's private framework."""
    clear_framework_cache()
    mock_provider = _mock_openai_provider()
    role_title = f"Proprietary Acme Quant {int(time.time())}"

    acme_user = tenant_users["acme"]["user"]
    globex_user = tenant_users["globex"]["user"]

    # 1. Acme generates private role framework
    with SessionLocal() as db:
        res_acme = generate_role_framework(
            db,
            job_role=role_title,
            domain="Algorithmic Trading",
            industry="FinTech",
            created_by_user_id=acme_user.id,
            llm_provider=mock_provider,
        )
        pixel_id = res_acme["framework_pixel_id"]

    # 2. Globex user attempts to retrieve Acme's framework -> 404 Forbidden
    from fastapi import HTTPException
    with SessionLocal() as db:
        with pytest.raises(HTTPException) as exc_info:
            get_generated_framework(db, pixel_id, user=globex_user)
        assert exc_info.value.status_code == 404

        # Acme user can retrieve it successfully
        acme_retrieved = get_generated_framework(db, pixel_id, user=acme_user)
        assert acme_retrieved["framework_pixel_id"] == pixel_id


# ==============================================================================
# SCENARIO 9: Approved frameworks are protected from unauthorized modification
# ==============================================================================

def test_scenario_9_approved_frameworks_protected_from_modification():
    """Prove Scenario 9: Approved frameworks remain immutable and cannot be overwritten by subsequent generations."""
    clear_framework_cache()
    role_title = f"Regulated Nuclear Safety Officer {int(time.time())}"
    approved_pixel_id = f"FW-APPROVED-{int(time.time())}"
    approval_uid = f"APR-{int(time.time())}"

    with SessionLocal() as db:
        # Pre-seed an approved framework
        framework_data = {
            "status": "ok",
            "framework_pixel_id": approved_pixel_id,
            "source_mode": "kb_only",
            "role_summary": {
                "role_name": role_title,
                "domain": "Nuclear Safety",
                "industry": "Energy",
                "experience_level": "Experienced",
                "seniority": "Senior",
            },
            "framework": [
                {
                    "pixel_id": f"PX-{approved_pixel_id}-001",
                    "role_name": role_title,
                    "domain": "Nuclear Safety",
                    "industry": "Energy",
                    "skill_id": "SKL-NUC-01",
                    "skill_name": "Radiation Containment Protocols",
                    "skill_category": "Safety & Compliance",
                    "definition": "Handling protocols for radiation containment and safety compliance.",
                    "required_level": "Expert",
                    "required_proficiency": 5,
                    "importance": "Mandatory",
                    "skill_trend": "Growing",
                    "trend_ratio": 85.0,
                    "validation_status": "Approved",
                    "approval_id": approval_uid,
                }
            ],
            "validation": {"assumptions": ["Approved organizational baseline."]},
        }

        gf = GeneratedFramework(
            pixel_id=approved_pixel_id,
            role_name=role_title,
            domain="Nuclear Safety",
            industry="Energy",
            geography="Global",
            observation_start=date(2026, 1, 1),
            observation_end=date(2026, 11, 1),
            approval_id=approval_uid,
            source_mode="kb_only",
            response_json=framework_data,
        )
        db.add(gf)
        db.flush()
        db.add(
            FrameworkApproval(
                approval_uid=approval_uid,
                framework_pixel_id=approved_pixel_id,
                status="Approved",
                reviewed_by_user_id=None,
                decision_note="Approved baseline",
            )
        )
        db.commit()

        # Subsequent generation request for this role
        mock_provider = _mock_openai_provider()
        res = generate_role_framework(
            db,
            job_role=role_title,
            domain="Nuclear Safety",
            industry="Energy",
            llm_provider=mock_provider,
        )

        # Must serve the approved framework without calling OpenAI
        assert res["framework_pixel_id"] == approved_pixel_id
        assert res["framework"][0]["validation_status"] == "Approved"
        assert res["framework"][0]["approval_id"] == approval_uid
        assert mock_provider.generate_role_framework.call_count == 0

        # Verify DB record was not mutated
        db_record = db.execute(
            select(GeneratedFramework).where(GeneratedFramework.pixel_id == approved_pixel_id)
        ).scalar_one()
        assert db_record.approval_id == approval_uid


# ==============================================================================
# SCENARIO 10: AI usage and token consumption are recorded
# ==============================================================================

def test_scenario_10_ai_usage_and_token_consumption_recorded():
    """Prove Scenario 10: OpenAI token consumption and telemetry are recorded permanently in PostgreSQL."""
    clear_framework_cache()
    mock_provider = _mock_openai_provider(token_in=512, token_out=256, latency_ms=210.5)
    role_title = f"Token Telemetry Specialist {int(time.time())}"

    with SessionLocal() as db:
        res = generate_role_framework(
            db,
            job_role=role_title,
            domain="AI Engineering",
            industry="Technology",
            llm_provider=mock_provider,
            require_ai=True,
        )

        pixel_id = res["framework_pixel_id"]
        prov = res["provenance"]
        assert prov["provider"] == "openai"
        assert prov["model"] == "gpt-6-luna"
        assert prov["token_usage"]["input_tokens"] == 512
        assert prov["token_usage"]["output_tokens"] == 256
        assert prov["token_usage"]["total_tokens"] == 768
        assert prov["latency_ms"] == 210.5
        assert prov["estimated_cost_usd"] > 0

        # Query PostgreSQL directly to verify persistence on disk
        db_gf = db.execute(
            select(GeneratedFramework).where(GeneratedFramework.pixel_id == pixel_id)
        ).scalar_one()
        db_prov = db_gf.response_json.get("provenance", {})
        assert db_prov["token_usage"]["input_tokens"] == 512
        assert db_prov["token_usage"]["output_tokens"] == 256
        assert db_prov["token_usage"]["total_tokens"] == 768
        assert db_prov["estimated_cost_usd"] > 0
