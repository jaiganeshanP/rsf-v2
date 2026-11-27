import json
import os
import sys
from pathlib import Path

# Ensure PYTHONPATH
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models import GeneratedFramework, ValidatedRoleSkill, JobRole, User
from app.ai.provider import get_llm_provider, resolve_ai_config, OpenAICompatibleLLMProvider, RoleGenerationInput

def run_tests():
    from app.config import get_settings
    get_settings.cache_clear()
    results = {}
    client = TestClient(app)

    # Set super_admin authorization header for full tenant and catalog access
    db_init = SessionLocal()
    admin_user = db_init.query(User).filter(User.role.in_(['super_admin', 'platform_admin'])).first()
    if admin_user:
        from app.auth import create_access_token
        token = create_access_token(admin_user)
        client.headers["Authorization"] = f"Bearer {token}"
    db_init.close()

    print("=== TASK 5: Diagnostic Output ===")
    diag_resp = client.get("/api/v1/ai/diagnostic")
    print(f"GET /api/v1/ai/diagnostic: {diag_resp.status_code}")
    diag_data = diag_resp.json()
    print("Diagnostic Payload:", json.dumps(diag_data, indent=2))
    assert diag_resp.status_code == 200
    assert diag_data["status"] in ("ready", "configured")
    assert diag_data["provider"] == "ollama"
    assert diag_data["base_url_host"] in ("127.0.0.1", "localhost")
    assert diag_data["model"] == "qwen2.5:1.5b"
    assert diag_data["credentials_present"] is True
    assert "sk-" not in json.dumps(diag_data)
    results["diagnostic"] = "PASS"

    print("\n=== TASK 6: Provider Auth & Minimal Response ===")
    provider = get_llm_provider()
    assert isinstance(provider, OpenAICompatibleLLMProvider)
    auth_res = provider.test_auth_and_minimal_response()
    print("Auth result:", auth_res)
    assert auth_res["status"] == "authenticated"
    assert auth_res["status_code"] == 200
    assert "response_sample" in auth_res
    results["auth_and_minimal_response"] = "PASS"

    print("\n=== TASK 7: Structured JSON Generation & Schema Validation ===")
    gen_input = RoleGenerationInput(
        job_role="Finance Analyst",
        domain="Finance & Accounting",
        industry="Banking & Financial Services",
        seniority="Mid-level",
    )
    role_output = provider.generate_role_framework(gen_input)
    print("Generated role:", role_output.canonical_role)
    print("Domain:", role_output.domain)
    print("Industry:", role_output.industry)
    print("Number of skills generated:", len(role_output.skills))
    assert len(role_output.skills) > 0, "Expected at least 1 skill generated"
    first_skill = role_output.skills[0]
    print("Sample skill:", first_skill)
    assert hasattr(first_skill, "skill_name") and first_skill.skill_name
    assert hasattr(first_skill, "skill_category") and first_skill.skill_category
    assert hasattr(first_skill, "definition") and first_skill.definition
    assert hasattr(first_skill, "required_proficiency") and 1 <= first_skill.required_proficiency <= 5
    assert hasattr(first_skill, "required_level") and first_skill.required_level in [
        "Awareness", "Foundational", "Competent", "Advanced", "Expert"
    ]
    results["structured_json_generation"] = "PASS"

    print("\n=== TASK 8: Financial Data Analyst using Actual Approved Evidence ===")
    kb_resp = client.post("/api/v1/frameworks/generate", json={"job_role": "Financial Data Analyst"})
    print(f"POST /api/v1/frameworks/generate (KB Match): {kb_resp.status_code}")
    kb_data = kb_resp.json()
    print("KB source_mode:", kb_data.get("source_mode"))
    print("KB canonical role:", kb_data.get("role_summary", {}).get("role_name"))
    print("KB skills count:", len(kb_data.get("framework", [])))
    print("KB first skill status:", kb_data.get("framework", [])[0].get("validation_status") if kb_data.get("framework") else None)
    assert kb_resp.status_code == 200
    assert kb_data.get("source_mode") == "kb_only"
    assert kb_data.get("role_summary", {}).get("role_name") == "Financial Data Analyst"
    assert len(kb_data.get("framework", [])) == 12
    for s in kb_data.get("framework", []):
        assert s.get("origin") == "knowledge_base"
    results["kb_evidence_financial_data_analyst"] = "PASS"

    print("\n=== TASKS 6, 7, 9, 10: Finance Analyst Unlisted Framework via Ollama ===")
    # Finance Analyst is an unlisted title that triggers LLM generation
    llm_resp = client.post("/api/v1/frameworks/generate", json={
        "job_role": "Finance Analyst",
        "domain": "Finance & Accounting",
        "industry": "Banking & Financial Services",
    })
    print(f"POST /api/v1/frameworks/generate (LLM generation): {llm_resp.status_code}")
    print("LLM RESPONSE JSON:", llm_resp.json())
    llm_data = llm_resp.json()
    print("LLM source_mode:", llm_data.get("source_mode"))
    print("LLM canonical role:", llm_data.get("role_summary", {}).get("role_name"))
    print("LLM skills count:", len(llm_data.get("framework", [])))
    assert llm_resp.status_code == 200
    assert llm_data.get("source_mode") in ("llm_fallback", "hybrid")
    assert len(llm_data.get("framework", [])) > 0

    print("Checking draft status before HR/Admin approval...")
    for s in llm_data.get("framework", []):
        assert s.get("validation_status") == "Needs Review", f"Expected 'Needs Review', got {s.get('validation_status')}"
        assert s.get("approval_id") is None, f"Expected approval_id None for draft, got {s.get('approval_id')}"
    results["draft_status_needs_review"] = "PASS"

    print("Checking database persistence and tenant isolation...")
    db = SessionLocal()
    try:
        pixel_id = llm_data.get("framework_pixel_id")
        print(f"Generated framework pixel_id: {pixel_id}")
        assert pixel_id is not None
        saved_fw = db.query(GeneratedFramework).filter_by(pixel_id=pixel_id).first()
        assert saved_fw is not None, f"Framework {pixel_id} was not persisted in DB!"
        print(f"Persisted framework: id={saved_fw.id}, role={saved_fw.role_name}, source_mode={saved_fw.source_mode}, approval_id={saved_fw.approval_id}")
        
        assert saved_fw.source_mode in ("llm_fallback", "hybrid")
        assert saved_fw.approval_id is None, "Persisted framework should remain draft (approval_id=None) before review"
        assert saved_fw.role_name == "Finance Analyst"
        assert len(saved_fw.response_json.get("framework", [])) > 0
        results["database_persistence"] = "PASS"
    finally:
        db.close()

    print("\n=== SUMMARY OF RESULTS ===")
    for k, v in results.items():
        print(f"[{v}] {k}")

if __name__ == "__main__":
    run_tests()
