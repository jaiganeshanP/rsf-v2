import json
from unittest.mock import MagicMock, patch

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.provider import (
    LLMRoleFrameworkSchema,
    OpenAICompatibleLLMProvider,
    RoleGenerationInput,
    RoleGenerationOutput,
    GeneratedSkillProposal,
    resolve_ai_config,
)
from app.config import Settings
from app.main import app
from app.models import GeneratedFramework, User, ValidatedRoleSkill
from app.services.admin_portal import decide_framework_approval
from app.services.canonical_role_engine import resolve_role_input
from app.services.framework_generator import generate_role_framework


@pytest.fixture
def client():
    return TestClient(app)


def test_ollama_configuration_resolution(monkeypatch):
    """Verify resolve_ai_config handles Ollama provider correctly."""
    test_settings = Settings(
        ai_provider="ollama",
        llm_provider="ollama",
        ollama_base_url="http://127.0.0.1:11434/v1",
        ollama_model="qwen2.5:1.5b",
        ollama_api_key="ollama-local",
        ai_timeout_seconds=90.0,
        ai_max_retries=1,
        ai_max_tokens=800,
    )
    monkeypatch.setattr("app.ai.provider.get_settings", lambda: test_settings)

    cfg = resolve_ai_config()
    assert cfg["provider"] == "ollama"
    assert cfg["base_url"] == "http://127.0.0.1:11434/v1"
    assert cfg["model"] == "qwen2.5:1.5b"
    assert cfg["timeout"] == 90.0
    assert cfg["max_tokens"] == 800
    assert cfg["max_retries"] == 1


def test_ai_diagnostic_reports_ollama_ready(client: TestClient, monkeypatch):
    """Verify /api/v1/ai/diagnostic reports ready for local Ollama without requiring cloud credentials."""
    test_settings = Settings(
        ai_provider="ollama",
        llm_provider="ollama",
        ollama_base_url="http://127.0.0.1:11434/v1",
        ollama_model="qwen2.5:1.5b",
        ollama_api_key="ollama-local",
    )
    monkeypatch.setattr("app.ai.provider.get_settings", lambda: test_settings)

    resp = client.get("/api/v1/ai/diagnostic")
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] in ("ready", "configured")
    assert data["provider"] == "ollama"
    assert data["base_url_host"] in ("127.0.0.1", "localhost")
    assert data["model"] == "qwen2.5:1.5b"
    assert data["credentials_present"] is True


def test_ambiguous_role_foreman_detection(db_session: Session):
    """Ambiguous role 'foreman' without context must request industry/specialization clarification."""
    res_input = resolve_role_input(db_session, "foreman")
    assert res_input["is_ambiguous"] is True
    assert res_input["status"] == "ambiguous"
    assert len(res_input.get("candidates", [])) >= 4
    candidate_titles = [c["canonical_title"] for c in res_input["candidates"]]
    assert "Construction Foreman" in candidate_titles
    assert "Manufacturing Production Foreman" in candidate_titles

    # Framework generation without context triggers clarification_needed
    res = generate_role_framework(db_session, job_role="foreman")
    assert res["status"] == "clarification_needed"
    assert res["clarification"]["type"] == "ambiguous_role"
    assert len(res["clarification"]["candidates"]) >= 4
    assert res["framework_pixel_id"] is None
    assert res["framework"] == []


def test_disambiguated_foreman_generation_with_canonical_id(db_session: Session):
    """When user selects Construction Foreman candidate ID, framework generation proceeds."""
    mock_provider = MagicMock(spec=OpenAICompatibleLLMProvider)
    mock_provider.base_url = "http://127.0.0.1:11434/v1"
    mock_provider.is_local = True
    mock_provider.api_key = "ollama-local"
    mock_provider.generate_role_framework.return_value = RoleGenerationOutput(
        canonical_role="Construction Foreman",
        domain="Construction & Real Estate",
        industry="Construction & Civil Engineering",
        provider_name="openai-compatible",
        model_name="qwen2.5:1.5b",
        assumptions=["AI-generated construction supervision competencies."],
        skills=[
            GeneratedSkillProposal(
                skill_name="Jobsite Safety Enforcement",
                skill_category="Safety & Compliance",
                definition="Enforces OSHA standards, conducts daily toolbox talks, and ensures PPE adherence.",
                required_level="Advanced",
                required_proficiency=4,
            ),
            GeneratedSkillProposal(
                skill_name="Blueprint & Plan Reading",
                skill_category="Technical Execution",
                definition="Interprets architectural and structural drawings to coordinate trades and verify dimensions.",
                required_level="Advanced",
                required_proficiency=4,
            ),
            GeneratedSkillProposal(
                skill_name="Subcontractor Crew Coordination",
                skill_category="Operations & Management",
                definition="Manages daily shift assignments, trade handoffs, and construction milestone tracking.",
                required_level="Competent",
                required_proficiency=3,
            ),
            GeneratedSkillProposal(
                skill_name="Equipment & Material Staging",
                skill_category="Logistics & Equipment",
                definition="Coordinates delivery, staging, and inspection of heavy machinery and raw materials on site.",
                required_level="Competent",
                required_proficiency=3,
            ),
            GeneratedSkillProposal(
                skill_name="Quality Control Punch Listing",
                skill_category="Quality Assurance",
                definition="Inspects structural and finishing work against engineering specifications and punch lists.",
                required_level="Competent",
                required_proficiency=3,
            ),
        ],
    )

    res = generate_role_framework(
        db_session,
        job_role="foreman",
        canonical_role_id="CAN-AMB-FOREMAN-CONST",
        llm_provider=mock_provider,
    )
    assert res["status"] == "ok"
    assert res["framework_pixel_id"].startswith("TEMP-FW-")
    assert len(res["framework"]) == 5
    assert res["role_summary"]["role_name"] == "Construction Foreman"
    assert res["role_summary"]["domain"] == "Construction & Real Estate"

    # Evidence is not fabricated
    for skill in res["framework"]:
        assert skill["approval_id"] is None
        assert skill["validation_status"] == "Needs Review"
        assert skill["origin"] == "llm_suggested"
        assert skill["source_type"] == "AI"
        assert skill["trend_ratio"] is None
        assert skill["market_frequency"] is None


def test_unknown_role_ai_draft_workflow(db_session: Session):
    """Completely unknown role enters AI-assisted draft generation workflow."""
    mock_provider = MagicMock(spec=OpenAICompatibleLLMProvider)
    mock_provider.base_url = "http://127.0.0.1:11434/v1"
    mock_provider.is_local = True
    mock_provider.api_key = "ollama-local"
    mock_provider.generate_role_framework.return_value = RoleGenerationOutput(
        canonical_role="Autonomous Drone Fleet Operator",
        domain="Aerospace & Robotics",
        industry="Unmanned Aviation",
        provider_name="openai-compatible",
        model_name="qwen2.5:1.5b",
        assumptions=["Proposed draft competencies for emerging occupation."],
        skills=[
            GeneratedSkillProposal(
                skill_name="Flight Mission Planning",
                skill_category="Robotics & Flight Ops",
                definition="Plans BVLOS flight routes, airspace deconfliction, and battery contingency paths.",
                required_level="Competent",
                required_proficiency=3,
            ),
            GeneratedSkillProposal(
                skill_name="Telemetry & Sensor Monitoring",
                skill_category="Systems Engineering",
                definition="Monitors LiDAR, optical feeds, and RF signal strength across concurrent UAS sorties.",
                required_level="Advanced",
                required_proficiency=4,
            ),
            GeneratedSkillProposal(
                skill_name="Emergency Return Protocol Execution",
                skill_category="Safety & Flight Ops",
                definition="Executes autonomous return-to-base and controlled landing during link loss.",
                required_level="Advanced",
                required_proficiency=4,
            ),
            GeneratedSkillProposal(
                skill_name="Fleet Avionics Health Auditing",
                skill_category="Maintenance",
                definition="Conducts pre-flight avionics telemetry and propulsion integrity audits.",
                required_level="Competent",
                required_proficiency=3,
            ),
            GeneratedSkillProposal(
                skill_name="Airspace Regulatory Compliance",
                skill_category="Regulatory & Compliance",
                definition="Maintains FAA Part 107 logs and remote ID broadcast verifications.",
                required_level="Competent",
                required_proficiency=3,
            ),
        ],
    )

    res = generate_role_framework(
        db_session,
        job_role="Autonomous Drone Fleet Operator",
        llm_provider=mock_provider,
    )
    assert res["status"] == "ok"
    pixel_id = res["framework_pixel_id"]
    assert pixel_id.startswith("TEMP-FW-")
    assert res["source_mode"] == "llm_fallback"
    assert len(res["framework"]) == 5

    # Check persistence in PostgreSQL
    saved_fw = db_session.execute(
        select(GeneratedFramework).where(GeneratedFramework.pixel_id == pixel_id)
    ).scalar_one_or_none()
    assert saved_fw is not None
    assert saved_fw.approval_id is None
    assert saved_fw.source_mode == "llm_fallback"

    skills = db_session.execute(
        select(ValidatedRoleSkill).where(ValidatedRoleSkill.framework_pixel_id == pixel_id)
    ).scalars().all()
    assert len(skills) == 5
    for s in skills:
        assert s.validation_status == "Needs Review"
        assert s.source_type == "AI"


def test_ai_unavailable_produces_clear_503(db_session: Session):
    """Connection failure to Ollama produces clear 'AI provider unavailable' error (never 'offline provider')."""
    provider = OpenAICompatibleLLMProvider(
        api_key="ollama-local",
        base_url="http://127.0.0.1:59999/v1",  # Unused port to simulate service down
        model="qwen2.5:1.5b",
        timeout=2.0,
        max_retries=1,
    )

    with pytest.raises(Exception) as exc_info:
        generate_role_framework(
            db_session,
            job_role="Quantum Battery Nanotech Engineer",
            llm_provider=provider,
        )

    err_text = str(exc_info.value.detail if hasattr(exc_info.value, "detail") else exc_info.value)
    assert "AI provider unavailable" in err_text or "Connection to AI service failed" in err_text
    # Must NOT report "offline provider"
    assert "offline provider" not in err_text.lower()


def test_model_unavailable_produces_clear_503(monkeypatch):
    """When configured model is missing (HTTP 404 from provider), raises clear 'Model unavailable' error."""
    provider = OpenAICompatibleLLMProvider(
        api_key="ollama-local",
        base_url="http://127.0.0.1:11434/v1",
        model="nonexistent-model-xyz",
        timeout=5.0,
        max_retries=1,
    )

    mock_resp = MagicMock()
    mock_resp.status_code = 404
    mock_resp.raise_for_status.side_effect = httpx.HTTPStatusError("Model not found", request=MagicMock(), response=mock_resp)

    with patch("httpx.post", return_value=mock_resp):
        with pytest.raises(Exception) as exc_info:
            provider.generate_role_framework(RoleGenerationInput(job_role="Custom Unknown Role"))

        err_text = str(exc_info.value.detail if hasattr(exc_info.value, "detail") else exc_info.value)
        assert "Model unavailable" in err_text
        assert "nonexistent-model-xyz" in err_text


def test_invalid_model_output_produces_clear_502(monkeypatch):
    """Malformed non-JSON model output raises 'Invalid model output' (never 'offline provider')."""
    provider = OpenAICompatibleLLMProvider(
        api_key="ollama-local",
        base_url="http://127.0.0.1:11434/v1",
        model="qwen2.5:1.5b",
        timeout=5.0,
        max_retries=1,
    )

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "choices": [{"message": {"content": "This is plain text without any JSON."}}]
    }

    with patch("httpx.post", return_value=mock_resp):
        with pytest.raises(Exception) as exc_info:
            provider.generate_role_framework(RoleGenerationInput(job_role="Robotics Technician"))

        err_text = str(exc_info.value.detail if hasattr(exc_info.value, "detail") else exc_info.value)
        assert "Invalid model output" in err_text or "JSON" in err_text
        assert "offline provider" not in err_text.lower()


def test_pydantic_schema_strict_validation():
    """Verify LLMRoleFrameworkSchema strictly parses and normalizes levels and proficiencies."""
    raw_json = {
        "canonical_role": "Industrial Electrician",
        "domain": "Electrical & Utilities",
        "industry": "Energy & Utilities",
        "assumptions": ["Draft proposed skills."],
        "skills": [
            {
                "skill_name": "PLC Troubleshooting",
                "skill_category": "Automation",
                "definition": "Diagnoses ladder logic faults on Siemens and Allen-Bradley PLCs.",
                "required_level": "advanced",
                "required_proficiency": "4",
            },
            {
                "skill_name": "High Voltage Switchgear Maintenance",
                "skill_category": "Electrical Power",
                "definition": "Performs arc flash safety and breaker racking routines.",
                "required_level": "Expert",
                "required_proficiency": 5,
            },
        ],
    }

    model = LLMRoleFrameworkSchema.model_validate(raw_json)
    assert model.canonical_role == "Industrial Electrician"
    assert len(model.skills) == 2
    assert model.skills[0].required_level == "Advanced"
    assert model.skills[0].required_proficiency == 4
    assert model.skills[1].required_level == "Expert"
    assert model.skills[1].required_proficiency == 5


def test_hr_admin_review_and_approval_lifecycle(db_session: Session):
    """An AI-drafted framework with insufficient evidence can be reviewed and approved by HR/Admin."""
    import uuid
    unique_role = f"Bioinformatics Pipeline Engineer {uuid.uuid4().hex[:6]}"
    mock_provider = MagicMock(spec=OpenAICompatibleLLMProvider)
    mock_provider.base_url = "http://127.0.0.1:11434/v1"
    mock_provider.is_local = True
    mock_provider.api_key = "ollama-local"
    mock_provider.generate_role_framework.return_value = RoleGenerationOutput(
        canonical_role=unique_role,
        domain="Life Sciences",
        industry="Genomics & Biotech",
        provider_name="openai-compatible",
        model_name="qwen2.5:1.5b",
        assumptions=["Draft AI framework requiring validation."],
        skills=[
            GeneratedSkillProposal(
                skill_name="Nextflow Workflow Development",
                skill_category="Bioinformatics Tools",
                definition="Constructs reproducible containerized NGS pipelines using Nextflow and Singularity.",
                required_level="Advanced",
                required_proficiency=4,
            ),
            GeneratedSkillProposal(
                skill_name="Variant Calling Algorithm Optimization",
                skill_category="Genomics",
                definition="Optimizes GATK and DeepVariant workflows for high-throughput sequencing.",
                required_level="Advanced",
                required_proficiency=4,
            ),
            GeneratedSkillProposal(
                skill_name="Cloud Compute Orchestration",
                skill_category="Infrastructure",
                definition="Deploys scalable bioinformatics jobs across AWS Batch and GCP Life Sciences.",
                required_level="Competent",
                required_proficiency=3,
            ),
            GeneratedSkillProposal(
                skill_name="Biological Sequence Data Management",
                skill_category="Data Engineering",
                definition="Curates FASTQ, BAM, and VCF repositories following FAIR data principles.",
                required_level="Competent",
                required_proficiency=3,
            ),
            GeneratedSkillProposal(
                skill_name="Quality Control Metric Reporting",
                skill_category="Quality Assurance",
                definition="Assesses FastQC, MultiQC, and coverage uniformity metrics across cohorts.",
                required_level="Competent",
                required_proficiency=3,
            ),
        ],
    )

    # 1. Generate unverified draft
    res = generate_role_framework(
        db_session,
        job_role=unique_role,
        llm_provider=mock_provider,
    )
    pixel_id = res["framework_pixel_id"]
    assert len(res["framework"]) == 5
    assert res["framework"][0]["approval_id"] is None
    assert res["framework"][0]["validation_status"] == "Needs Review"

    # 2. Admin reviews and approves draft
    admin = db_session.execute(
        select(User).where(User.role.in_(["super_admin", "platform_admin"]))
    ).scalars().first()
    assert admin is not None

    approval_decision = decide_framework_approval(
        db=db_session,
        pixel_id=pixel_id,
        decision="Approved",
        reviewer_user_id=admin.id,
        decision_note="Validated by Genomics Subject Matter Expert.",
    )
    assert approval_decision["approval_status"] == "Approved"
    assert approval_decision["approval_id"].startswith("APR-")

    # 3. Subsequent request for this role now serves the approved publication directly
    approved_res = generate_role_framework(
        db_session,
        job_role=unique_role,
    )
    assert approved_res["status"] == "ok"
    assert approved_res["framework_pixel_id"] == pixel_id
    assert approved_res["framework"][0]["approval_id"] == approval_decision["approval_id"]
    assert approved_res["framework"][0]["validation_status"] == "Approved"
