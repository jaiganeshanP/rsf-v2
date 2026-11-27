"""Redacted live checks: never convert authentication into generation success."""
import json
from pathlib import Path
import httpx
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from app.ai.provider import get_llm_provider, resolve_ai_config, RoleGenerationInput
from app.auth import create_access_token
from app.database import SessionLocal
from app.main import app
from app.models import User

report = {"configuration": {k:v for k,v in resolve_ai_config().items() if k != "api_key"}}
try:
    cfg = resolve_ai_config()
    catalog = httpx.get(cfg["base_url"] + "/models", timeout=15)
    catalog.raise_for_status()
    available = any(item.get("id") == cfg["model"] for item in catalog.json().get("data", []))
    report["model_catalogue"] = {"result": "PASS" if available else "FAIL", "http_status": catalog.status_code, "selected_model_listed": available}
except Exception as error:
    report["model_catalogue"] = {"result": "NOT VERIFIED", "error_type": type(error).__name__}

with SessionLocal() as db:
    tables = ["role_skill_mappings", "assessment_attempts", "skills", "job_roles", "generated_frameworks"]
    existing_tables = set(db.execute(text("select tablename from pg_tables where schemaname='public'")).scalars())
    report["counts_before"] = {name: db.scalar(text(f"select count(*) from {name}")) for name in tables if name in existing_tables}
    report["digests_before"] = {name: db.scalar(text(f"select md5(coalesce(string_agg(md5(row_to_json(t)::text), '' order by md5(row_to_json(t)::text)), '')) from {name} t")) for name in report["counts_before"]}
    report["approval_audit"] = [dict(r._mapping) for r in db.execute(text("select g.pixel_id,g.canonical_role_id,g.role_name,g.approval_id,a.status,g.created_by_user_id from generated_frameworks g left join framework_approvals a on a.approval_uid=g.approval_id where g.approval_id is not null order by g.id"))]
    admin = db.scalar(select(User).where(User.role.in_(["super_admin", "platform_admin"]), User.is_active == True))
    headers = {"Authorization": "Bearer " + create_access_token(admin)} if admin else {}

provider = get_llm_provider()
try:
    result = provider.test_auth_and_minimal_response()
    report["minimal_invocation"] = {"result": "PASS" if result.get("response_sample") else "FAIL", **result}
except httpx.HTTPStatusError as error:
    report["minimal_invocation"] = {"result": "FAIL", "http_status": error.response.status_code}
except Exception as error:
    report["minimal_invocation"] = {"result": "FAIL", "error_type": type(error).__name__}

try:
    result = provider.generate_role_framework(RoleGenerationInput(job_role="Food Safety Officer", evidence_skills=("HACCP & Critical Control Point (CCP) Management", "Food Law & Statutory Regulatory Compliance")))
    report["live_ai_framework"] = {"result": "PASS", "provider": result.provider_name, "model": result.model_name, "skill_count": len(result.skills)}
except Exception as error:
    report["live_ai_framework"] = {"result": "FAIL", "error_type": type(error).__name__, "http_status": getattr(error, "status_code", None), "detail": getattr(error, "detail", None)}

with TestClient(app) as client:
    for title, cid in [("Financial Data Analyst", "OFFICIAL-R001"), ("Chief Financial Officer", "CAN-FIN-CFO")]:
        response = client.post("/api/v1/frameworks/generate", json={"job_role": title, "canonical_role_id": cid}, headers=headers)
        payload = response.json()
        report.setdefault("real_framework_requests", []).append(dict(result="PASS" if response.status_code == 200 and payload.get("framework") else "FAIL", http_status=response.status_code, requested_role=title, canonical_role_id=(payload.get("role_summary") or {}).get("canonical_role_id"), pixel_id=payload.get("framework_pixel_id"), skill_count=len(payload.get("framework", [])), detail=payload.get("detail")))
with SessionLocal() as db:
    report["counts_after"] = {name: db.scalar(text(f"select count(*) from {name}")) for name in report["counts_before"]}
    report["digests_after"] = {name: db.scalar(text(f"select md5(coalesce(string_agg(md5(row_to_json(t)::text), '' order by md5(row_to_json(t)::text)), '')) from {name} t")) for name in report["counts_before"]}
    report["existing_records_unchanged"] = report["digests_before"] == report["digests_after"]
out = Path(__file__).resolve().parents[2] / "backend/docs/reports/provider-fix-20261119/live-verification.json"
out.write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
