import csv
import io
from datetime import date, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import create_access_token, hash_password
from app.database import Base, get_db
from app.importer import run_import
from app.main import app
from app.models import User, ValidatedRoleSkill
from app.services.market_research import seed_priority_market_jds
from app.services.validator import deduplicate_and_validate_rows, normalize_skill_name

WORKBOOK_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx"
)


@pytest.fixture()
def gen_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    with Session() as db:
        report = run_import(db, WORKBOOK_PATH)
        assert report.passed is True

    def override_db():
        with Session() as s:
            yield s

    app.dependency_overrides[get_db] = override_db
    try:
        # These tests inspect organisation benchmark frameworks and global imports.
        # Anonymous access is separately tested as catalog-only.
        client=TestClient(app)
        client.headers.update(_super_admin_headers(client))
        yield client
    finally:
        app.dependency_overrides.clear()


def _super_admin_headers(client: TestClient) -> dict[str, str]:
    db_gen = app.dependency_overrides[get_db]()
    db = next(db_gen)
    try:
        user = db.query(User).filter(User.email == "superadmin@rsf.local").first()
        if user is None:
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
    finally:
        db_gen.close()


def test_unlisted_framework_api_returns_draft_or_provider_unavailable(gen_client, monkeypatch):
    from unittest.mock import Mock
    from app.ai.provider import (
        GeneratedSkillProposal, OpenAICompatibleLLMProvider, RoleGenerationOutput, StubLLMProvider,
    )

    provider = Mock()
    provider.generate_role_framework.return_value = RoleGenerationOutput(
        "Plumber", "Skilled Trades", "Construction", "test", "test", [],
        [GeneratedSkillProposal("Pipe Pressure Testing", "Technical Methods",
                                "Test installed piping for leaks.", "Competent", 3)],
    )
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider", lambda: provider)
    response = gen_client.post("/api/v1/frameworks/generate", json={"job_role": "Plumber"})
    assert response.status_code == 200, response.text
    assert "insufficient_evidence" in response.json()["validation"]["codes"]
    assert response.json()["framework"][0]["validation_status"] == "Needs Review"

    gemini = OpenAICompatibleLLMProvider(
        api_key="sk-dummy",
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        model="gemini-test",
    )
    request = Mock(side_effect=AssertionError("Missing credentials must not reach Gemini"))
    monkeypatch.setattr(gemini, "_call_chat_completions", request)
    monkeypatch.setattr("app.services.framework_generator.get_llm_provider", lambda: gemini)
    response = gen_client.post("/api/v1/frameworks/generate", json={"job_role": "Plumber", "regenerate": True})
    assert response.status_code == 503
    assert "credentials missing" in response.json()["detail"]
    request.assert_not_called()

    monkeypatch.setattr("app.services.framework_generator.get_llm_provider", StubLLMProvider)
    response = gen_client.post("/api/v1/frameworks/generate", json={"job_role": "Plumber", "regenerate": True})
    assert response.status_code == 503
    assert "offline provider" in response.json()["detail"]


def test_skill_synonym_normalization_and_deduplication():
    assert normalize_skill_name("Structured Query Language") == "SQL"
    assert normalize_skill_name("k8s") == "Kubernetes"
    assert normalize_skill_name("MS Excel") == "Microsoft Excel"

    rows = [
        {
            "pixel_id": "PX-R001-S001",
            "role_name": "Financial Data Analyst",
            "domain": "Data & Analytics",
            "industry": "Banking & Financial Services",
            "approval_id": None,
            "skill_id": "S001",
            "skill_name": "SQL",
            "skill_category": "Programming & Query Languages",
            "definition": "Query data.",
            "required_level": "Advanced",
            "required_proficiency": 4,
            "importance": "High",
            "skill_trend": "Insufficient data",
            "trend_ratio": None,
            "origin": "knowledge_base",
        },
        {
            "pixel_id": "TEMP-PX-1",
            "role_name": "Financial Data Analyst",
            "domain": "Data & Analytics",
            "industry": "Banking & Financial Services",
            "approval_id": None,
            "skill_id": "TEMP-SKILL-1",
            "skill_name": "Structured Query Language",
            "skill_category": "Programming & Query Languages",
            "definition": "Dup SQL",
            "required_level": "Competent",
            "required_proficiency": 3,
            "importance": None,
            "skill_trend": "Insufficient data",
            "trend_ratio": None,
            "origin": "llm_suggested",
        },
    ]
    deduped, requires_review, warnings = deduplicate_and_validate_rows(rows)
    assert len(deduped) == 1
    assert deduped[0]["skill_id"] == "S001"
    assert len(requires_review) == 0
    assert any("Deduplicated 1" in w for w in warnings)


def test_kb_retrieval_no_company_required_and_insufficient_data_without_market_dataset(
    gen_client: TestClient,
):
    suggestions = gen_client.get("/api/v1/roles/suggestions?q=Financial").json()
    assert len(suggestions) >= 1
    assert any(s["role_name"] == "Financial Data Analyst" for s in suggestions)

    resp = gen_client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Financial Data Analyst"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["source_mode"] == "kb_only"
    assert body["role_summary"]["role_name"] == "Financial Data Analyst"
    assert body["role_summary"]["geography"] == "Global"
    role_specific_rows = [r for r in body["framework"] if r["skill_type"] == "Role-Specific"]
    common_rows = [r for r in body["framework"] if r["skill_type"] == "Common Foundational"]
    assert len(role_specific_rows) == 12  # Active skills only; S057 LIBOR excluded
    assert len(common_rows) == 0  # Generic foundational skills are not automatically injected

    for row in body["framework"]:
        assert row["confidence_score"] is None
        assert row["market_frequency"] is None
        assert row["approval_id"] is None
        assert row["skill_trend"] == "Insufficient data"
        assert row["trend_ratio"] is None
        assert row["skill_id"] != "S057"

    assert body["evidence"]["unique_postings"] == 0
    assert body["evidence"]["sources"] == []
    assert body["evidence"]["limitations"]


def test_ambiguity_clarification_flow(gen_client: TestClient):
    ambiguous = gen_client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Backend Developer"},
    )
    assert ambiguous.status_code == 200
    body = ambiguous.json()
    assert body["status"] == "clarification_needed"
    assert len(body["clarification"]["suggested_contexts"]) >= 2

    resolved = gen_client.post(
        "/api/v1/frameworks/generate",
        json={
            "job_role": "Backend Developer",
            "canonical_role_id": body["clarification"]["candidates"][0]["canonical_role_id"],
        },
    )
    assert resolved.status_code == 200
    assert resolved.json()["status"] == "ok"
    assert resolved.json()["role_summary"]["canonical_role_id"] == body["clarification"]["candidates"][0]["canonical_role_id"]


def test_llm_fallback_for_non_spreadsheet_roles_and_csv_export(gen_client: TestClient):
    for role in ("Java Developer", "Linux Administrator"):
        resp = gen_client.post(
            "/api/v1/frameworks/generate",
            json={"job_role": role, "geography": "India"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "ok"
        assert body["source_mode"] == "llm_fallback"
        assert body["framework_pixel_id"].startswith("TEMP-FW-")
        role_rows = [r for r in body["framework"] if r["skill_type"] == "Role-Specific"]
        common_rows = [r for r in body["framework"] if r["skill_type"] == "Common Foundational"]
        assert len(role_rows) >= 5
        assert len(common_rows) == 0
        assert len(body["validation"]["requires_review"]) == len(body["framework"])
        for row in role_rows:
            assert row["approval_id"] is None
            if row["canonical_skill_id"]:
                assert row["skill_id"] == row["canonical_skill_id"]
                assert row["identity_match_method"] in {"exact", "alias"}
            else:
                assert row["skill_id"].startswith(("SKL-", "TEMP-SKILL-"))
            assert row["skill_trend"] == "Insufficient data"
            assert row["trend_ratio"] is None
            assert row["confidence_score"] is None

        # Export CSV and verify exact columns including separated Trend vs Confidence Score
        csv_resp = gen_client.get(
            f"/api/v1/frameworks/{body['framework_pixel_id']}/export?format=csv"
        )
        assert csv_resp.status_code == 200
        reader = list(csv.reader(io.StringIO(csv_resp.text)))
        assert reader[0] == [
            "Pixel ID",
            "Role Name",
            "Domain",
            "Industry",
            "Approval ID",
            "Skill ID",
            "Skill Name",
            "Skill Category",
            "Skill Type",
            "Definition",
            "Skill Level",
            "Required Proficiency",
            "Importance",
            "Skill Trend",
            "Trend Ratio",
            "Market Frequency",
            "Confidence Score",
            "Source Type",
            "Validation Status",
            "Canonical Role ID",
        "Required Proficiency Description",
        "Role Seniority",
        "Role Pathway",
        ]
        assert len(reader) == len(body["framework"]) + 1


def test_market_posting_trend_ratio_and_period_over_period_classification(
    gen_client: TestClient,
):
    # Period 1: 2025-11-01 to 2026-04-30 (30 postings)
    # Period 2: 2026-05-01 to 2026-10-31 (30 postings)
    postings = []
    for i in range(30):
        skills = ["SQL"]  # stable ~100%
        if i < 20:
            skills.append("Microsoft Excel")  # 20/30 = 66.7% in P1
        if i < 5:
            skills.append("Python")  # 5/30 = 16.7% in P1
        postings.append(
            {
                "external_posting_id": f"P1-{i:03d}",
                "canonical_role": "Financial Data Analyst",
                "domain": "Data & Analytics",
                "industry": "Banking & Financial Services",
                "geography": "India",
                "posted_date": (date(2025, 11, 15) + timedelta(days=i * 3)).isoformat(),
                "skills": skills,
            }
        )

    for i in range(30):
        skills = ["Structured Query Language"]  # synonym -> SQL (30/30 = 100%)
        if i < 5:
            skills.append("Excel")  # synonym -> Microsoft Excel (5/30 = 16.7%, declining!)
        if i < 25:
            skills.append("Python")  # 25/30 = 83.3% (growing!)
        if i < 4:
            skills.append("Power BI")  # 4/30 = 13.3% in P2 from 0% in P1 (emerging!)
        postings.append(
            {
                "external_posting_id": f"P2-{i:03d}",
                "canonical_role": "Financial Data Analyst",
                "domain": "Data & Analytics",
                "industry": "Banking & Financial Services",
                "geography": "India",
                "posted_date": (date(2026, 5, 15) + timedelta(days=i * 3)).isoformat(),
                "skills": skills,
            }
        )

    headers = _super_admin_headers(gen_client)
    ingest = gen_client.post(
        "/api/v1/market-datasets/postings",
        headers=headers,
        json={
            "source_name": "Verified Job Feed",
            "source_type": "job_board",
            "license_note": "Licensed sample dataset",
            "postings": postings,
        },
    )
    assert ingest.status_code == 201
    assert ingest.json()["inserted"] == 60

    # Re-ingesting duplicate postings deduplicates cleanly
    dup_ingest = gen_client.post(
        "/api/v1/market-datasets/postings",
        headers=headers,
        json={
            "source_name": "Verified Job Feed",
            "source_type": "job_board",
            "postings": postings[:5],
        },
    )
    assert dup_ingest.status_code == 201
    assert dup_ingest.json()["inserted"] == 0
    assert dup_ingest.json()["deduplicated"] == 5

    gen = gen_client.post(
        "/api/v1/frameworks/generate",
        json={
            "job_role": "Financial Data Analyst",
            "industry": "Banking & Financial Services",
            "geography": "India",
            "start_date": "2025-11-01",
            "end_date": "2026-10-31",
        },
    )
    assert gen.status_code == 200
    body = gen.json()
    assert body["evidence"]["unique_postings"] == 60
    assert body["evidence"]["period_one_postings"] == 30
    assert body["evidence"]["period_two_postings"] == 30
    assert body["evidence"]["sources"] == ["Verified Job Feed"]

    by_skill = {row["skill_name"]: row for row in body["framework"]}
    assert by_skill["SQL"]["trend_ratio"] == 100.0
    assert by_skill["SQL"]["skill_trend"] == "Stable"
    assert by_skill["Python"]["trend_ratio"] == 50.0  # (5+25)/60
    assert by_skill["Python"]["skill_trend"] == "Growing"
    assert by_skill["Microsoft Excel"]["trend_ratio"] == 41.7  # (20+5)/60
    assert by_skill["Microsoft Excel"]["skill_trend"] == "Declining"
    assert by_skill["Power BI"]["trend_ratio"] == 6.7  # 4/60
    assert by_skill["Power BI"]["skill_trend"] == "Emerging"
    assert by_skill["SQL"]["mentions"] == 60
    assert by_skill["SQL"]["period_one_share"] == 100.0
    assert by_skill["SQL"]["period_two_share"] == 100.0

    # Filters & Market dataset summary endpoints
    filters = gen_client.get("/api/v1/filters").json()
    assert "Data & Analytics" in filters["domains"]
    assert "Banking & Financial Services" in filters["industries"]
    assert "India" in filters["geographies"]

    summary = gen_client.get("/api/v1/market-datasets/summary").json()
    assert summary["total_unique_postings"] == 60
    assert summary["segments"][0]["canonical_role"] == "Financial Data Analyst"

    # CSV upload deduplication test
    csv_payload = (
        "external_posting_id,canonical_role,domain,industry,geography,posted_date,raw_title,skills\n"
        "CSV-001,Java Developer,Software Engineering,Information Technology Services,Global,2026-06-01,Java Dev,Java;Spring Boot;SQL\n"
        "CSV-001,Java Developer,Software Engineering,Information Technology Services,Global,2026-06-01,Java Dev,Java;Spring Boot;SQL\n"
    )
    csv_res = gen_client.post(
        "/api/v1/market-datasets/upload-csv",
        headers=headers,
        json={
            "source_name": "CSV Test Feed",
            "source_type": "csv_upload",
            "csv_text": csv_payload,
        },
    )
    assert csv_res.status_code == 201
    assert csv_res.json()["inserted"] == 1
    assert csv_res.json()["deduplicated"] == 1


def test_fresher_two_layer_framework_and_experienced_seniority(gen_client: TestClient):
    # 1. Fresher selecting Java Developer receives 16 Common Foundational + Role-Specific skills
    fresher_resp = gen_client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Java Developer", "experience_level": "Fresher"},
    )
    assert fresher_resp.status_code == 200
    fresher_body = fresher_resp.json()
    assert fresher_body["status"] == "ok"
    assert fresher_body["role_summary"]["experience_level"] == "Fresher"
    assert fresher_body["role_summary"]["seniority"] == "Entry / Fresher"

    rows = fresher_body["framework"]
    common_rows = [r for r in rows if r["skill_type"] == "Common Foundational"]
    role_rows = [r for r in rows if r["skill_type"] == "Role-Specific"]
    assert len(common_rows) == 0
    expected_common_ids: set[str] = set()
    assert {r["skill_id"] for r in common_rows} == expected_common_ids
    role_skill_names = {r["skill_name"] for r in role_rows}
    assert {"Java", "OOP", "SQL", "Data Structures", "Spring Boot", "Git"}.issubset(
        role_skill_names
    )
    # Proficiency for Fresher role-specific skills is calibrated (never Expert 5)
    assert all(r["required_proficiency"] <= 3 for r in role_rows)

    # 2. Experienced Senior Java Developer gets seniority-calibrated Role-Specific skills + Experienced Common Foundational skills
    senior_resp = gen_client.post(
        "/api/v1/frameworks/generate",
        json={
            "job_role": "Java Developer",
            "experience_level": "Experienced",
            "seniority": "Senior",
        },
    )
    assert senior_resp.status_code == 200
    senior_body = senior_resp.json()
    assert senior_body["role_summary"]["experience_level"] == "Experienced"
    assert senior_body["role_summary"]["seniority"] == "Senior"
    senior_rows = senior_body["framework"]
    senior_role_rows = [r for r in senior_rows if r["skill_type"] == "Role-Specific"]
    senior_common_rows = [r for r in senior_rows if r["skill_type"] == "Common Foundational"]
    assert len(senior_role_rows) >= 5
    assert len(senior_common_rows) == 0
    java_senior = next(r for r in senior_role_rows if r["skill_name"] == "Java")
    java_fresher = next(r for r in role_rows if r["skill_name"] == "Java")
    assert java_senior["required_proficiency"] > java_fresher["required_proficiency"]


def test_role_validation_blocks_generic_and_cross_domain_noise():
    bad_rows = [
        {
            "pixel_id": "PX-SEO-BAD1",
            "role_name": "SEO Analyst",
            "domain": "Digital Marketing",
            "industry": "Cross-Industry",
            "approval_id": None,
            "skill_id": "BAD-1",
            "skill_name": "SEO Analyst Core Domain Execution",
            "skill_category": "Domain & Functional",
            "definition": "Invalid generic placeholder.",
            "required_level": "Competent",
            "required_proficiency": 3,
            "importance": None,
            "skill_trend": "Insufficient data",
            "trend_ratio": None,
            "origin": "llm_suggested",
        },
        {
            "pixel_id": "PX-SEO-BAD2",
            "role_name": "SEO Analyst",
            "domain": "Digital Marketing",
            "industry": "Cross-Industry",
            "approval_id": None,
            "skill_id": "BAD-2",
            "skill_name": "Active Directory",
            "skill_category": "Infrastructure",
            "definition": "Off-domain Windows sysadmin skill.",
            "required_level": "Competent",
            "required_proficiency": 3,
            "importance": None,
            "skill_trend": "Insufficient data",
            "trend_ratio": None,
            "origin": "llm_suggested",
        },
        {
            "pixel_id": "PX-SEO-OK1",
            "role_name": "SEO Analyst",
            "domain": "Digital Marketing",
            "industry": "Cross-Industry",
            "approval_id": None,
            "skill_id": "OK-1",
            "skill_name": "On-Page SEO",
            "skill_category": "Core Domain",
            "definition": "Optimize page structure for organic search.",
            "required_level": "Advanced",
            "required_proficiency": 4,
            "importance": None,
            "skill_trend": "Insufficient data",
            "trend_ratio": None,
            "origin": "llm_suggested",
        },
    ]
    cleaned, _review, warnings = deduplicate_and_validate_rows(bad_rows, role_name="SEO Analyst")
    assert [r["skill_name"] for r in cleaned] == ["On-Page SEO"]
    assert any("Excluded invalid/off-role skill" in w for w in warnings)


def test_demo_jds_are_excluded_from_five_role_generation_and_persistence(gen_client: TestClient):
    db=next(app.dependency_overrides[get_db]())
    assert seed_priority_market_jds(db)["inserted_postings"]==300
    expected={"SEO Analyst":"On-Page SEO","Windows Administrator":"Active Directory","Linux Administrator":"Linux Administration","Java Developer":"Java","Data Analyst":"SQL"}
    for name,skill in expected.items():
        for experience in ("Fresher","Experienced"):
            response=gen_client.post("/api/v1/frameworks/generate",json={"job_role":name,"experience_level":experience})
            assert response.status_code==200,response.text
            body=response.json();assert body["status"]=="ok"
            assert body["evidence"]["unique_postings"]==0
            assert skill in {r["skill_name"] for r in body["framework"]}
            assert not any(r["skill_type"]=="Common Foundational" for r in body["framework"])
            assert all(r["trend_ratio"] is None and r["confidence_score"] is None for r in body["framework"])
            saved=db.query(ValidatedRoleSkill).filter_by(framework_pixel_id=body["framework_pixel_id"]).all()
            assert len(saved)==len(body["framework"])
            assert all(1<=r.required_proficiency<=5 for r in saved)


def test_skill_trend_formula_dedup_explicit_jd_no_ai(gen_client: TestClient):
    """Verify Skill Trend (%) counts each unique verified original JD once per explicit skill mention."""
    # 60 unique verified JDs for Data Analyst:
    # - All 60 explicitly mention SQL repeatedly in jd_text (should count 60, NOT 180)
    # - 30 mention Python explicitly (50.0%)
    # - 15 mention Power BI explicitly (25.0%)
    # Plus 5 duplicate JD texts with different external_posting_ids (must be deduplicated)
    # Plus 5 unverified ai_predicted postings mentioning Tableau (must be excluded)
    verified_postings = []
    for i in range(60):
        is_p1 = i < 30
        posted_dt = (
            date(2025, 11, 10) + timedelta(days=i * 4)
            if is_p1
            else date(2026, 5, 10) + timedelta(days=(i - 30) * 4)
        )
        parts = [f"Hiring Data Analyst #{i + 1}. Required: SQL, Structured Query Language, SQL queries."]
        if i < 30:
            parts.append("Must know Python and Python scripting.")
        if i < 15:
            parts.append("Experience with Power BI dashboards.")
        verified_postings.append(
            {
                "external_posting_id": f"VER-{i:03d}",
                "canonical_role": "Data Analyst",
                "domain": "Data & Analytics",
                "industry": "Information Technology Services",
                "geography": "Global",
                "posted_date": posted_dt.isoformat(),
                "jd_text": " ".join(parts),
                "skills": [],  # verify explicit extraction directly from jd_text without AI
            }
        )

    headers = _super_admin_headers(gen_client)
    res1 = gen_client.post(
        "/api/v1/market-datasets/postings",
        headers=headers,
        json={
            "source_name": "Verified Careers Board",
            "source_type": "job_board",
            "postings": verified_postings,
        },
    )
    assert res1.status_code == 201
    assert res1.json()["inserted"] == 60

    # Re-upload exact duplicate JD texts under different external IDs and source name
    dup_payload = [
        {
            **verified_postings[i],
            "external_posting_id": f"DUP-ALT-{i:03d}",
        }
        for i in range(5)
    ]
    res_dup = gen_client.post(
        "/api/v1/market-datasets/postings",
        headers=headers,
        json={
            "source_name": "Mirror Aggregator",
            "source_type": "job_board",
            "postings": dup_payload,
        },
    )
    assert res_dup.status_code == 201
    assert res_dup.json()["inserted"] == 0
    assert res_dup.json()["deduplicated"] == 5

    # Upload unverified AI-predicted postings mentioning Tableau (must not affect verified trend)
    ai_payload = [
        {
            "external_posting_id": f"AI-PRED-{i:03d}",
            "canonical_role": "Data Analyst",
            "domain": "Data & Analytics",
            "industry": "Information Technology Services",
            "geography": "Global",
            "posted_date": date(2026, 6, 1 + i).isoformat(),
            "jd_text": f"AI predicted Data Analyst #{i}: Tableau",
            "skills": ["Tableau"],
        }
        for i in range(5)
    ]
    res_ai = gen_client.post(
        "/api/v1/market-datasets/postings",
        headers=headers,
        json={
            "source_name": "Synthetic Predictor",
            "source_type": "ai_predicted",
            "postings": ai_payload,
        },
    )
    assert res_ai.status_code == 201

    gen = gen_client.post(
        "/api/v1/frameworks/generate",
        json={
            "job_role": "Data Analyst",
            "industry": "Information Technology Services",
            "geography": "Global",
            "start_date": "2025-11-01",
            "end_date": "2026-10-31",
        },
    )
    assert gen.status_code == 200
    body = gen.json()
    assert body["evidence"]["unique_postings"] == 60
    assert "Number of unique original job descriptions" in body["evidence"]["calculation_method"]

    by_skill = {row["skill_name"]: row for row in body["framework"]}
    assert by_skill["SQL"]["mentions"] == 60
    assert by_skill["SQL"]["trend_ratio"] == 100.0
    assert by_skill["Python"]["mentions"] == 30
    assert by_skill["Python"]["trend_ratio"] == 50.0
    assert by_skill["Power BI"]["mentions"] == 15
    assert by_skill["Power BI"]["trend_ratio"] == 25.0
    assert "Tableau" not in by_skill


def _role_headers(role: str, email: str) -> dict[str, str]:
    db_gen = app.dependency_overrides[get_db]()
    db = next(db_gen)
    try:
        user = db.query(User).filter(User.email == email).first()
        if user is None:
            user = User(
                email=email,
                full_name=role,
                hashed_password=hash_password("TestPass123!"),
                role=role,
                is_active=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        return {"Authorization": f"Bearer {create_access_token(user)}"}
    finally:
        db_gen.close()


def test_super_admin_only_rbac_for_sources_validation_and_csv(gen_client: TestClient):
    """Global Sources, Validation/Admin, and Market CSV write/delete are restricted to Super Admin."""
    super_headers = _super_admin_headers(gen_client)
    hr_headers = _role_headers("hr_admin", "hr.rbac@rsf.local")
    mgr_headers = _role_headers("manager", "mgr.rbac@rsf.local")

    # Unauthenticated -> 401
    assert gen_client.get("/api/v1/collection/overview",headers={"Authorization":""}).status_code == 401
    assert gen_client.get("/api/v1/collection/sources",headers={"Authorization":""}).status_code == 401
    assert gen_client.get("/api/v1/admin/frameworks",headers={"Authorization":""}).status_code == 401
    assert (
        gen_client.post(
            "/api/v1/market-datasets/upload-csv",
            headers={"Authorization":""},
            json={"source_name": "X", "csv_text": "a,b\n1,2"},
        ).status_code
        == 401
    )

    # Non-Super Admin (hr_admin & manager) -> 403
    for h in (hr_headers, mgr_headers):
        assert gen_client.get("/api/v1/collection/overview", headers=h).status_code == 403
        assert gen_client.get("/api/v1/collection/sources", headers=h).status_code == 403
        assert gen_client.get("/api/v1/admin/frameworks", headers=h).status_code == 403
        assert (
            gen_client.post(
                "/api/v1/market-datasets/upload-csv",
                headers=h,
                json={"source_name": "X", "csv_text": "a,b\n1,2"},
            ).status_code
            == 403
        )
        assert (
            gen_client.delete("/api/v1/market-datasets/sources/1", headers=h).status_code
            == 403
        )

    # Super Admin -> allowed
    assert gen_client.get("/api/v1/collection/overview", headers=super_headers).status_code == 200
    assert gen_client.get("/api/v1/collection/sources", headers=super_headers).status_code == 200
    assert gen_client.get("/api/v1/admin/frameworks", headers=super_headers).status_code == 200


def test_csv_file_upload_validation_summary_and_dataset_deletion(gen_client: TestClient):
    """Verify .csv file upload, column/row validation, import summary, and dataset deletion."""
    headers = _super_admin_headers(gen_client)

    # 1. Reject non-CSV extension
    bad_ext = gen_client.post(
        "/api/v1/market-datasets/upload-csv-file",
        headers=headers,
        data={"source_name": "Bad File", "source_type": "job_board"},
        files={"file": ("postings.txt", b"hello", "text/plain")},
    )
    assert bad_ext.status_code == 422

    # 2. Reject missing required columns
    bad_cols = gen_client.post(
        "/api/v1/market-datasets/upload-csv-file",
        headers=headers,
        data={"source_name": "Missing Cols", "source_type": "job_board"},
        files={"file": ("postings.csv", b"foo,bar\n1,2\n", "text/csv")},
    )
    assert bad_cols.status_code == 422
    assert "Missing required CSV column" in bad_cols.json()["detail"]

    # 3. Upload valid + duplicate + failed row CSV file
    csv_bytes = (
        "external_posting_id,canonical_role,industry,geography,posted_date,experience_requirements,jd_text,skills\n"
        "CSVF-1,Data Analyst,Information Technology Services,Global,2026-06-01,2+ years,Analyze data with SQL and Python.,SQL;Python\n"
        ",Data Analyst,Information Technology Services,Global,2026-06-02,,Junior analyst using Excel and SQL.,Microsoft Excel;SQL\n"
        "CSVF-1,Data Analyst,Information Technology Services,Global,2026-06-01,2+ years,Analyze data with SQL and Python.,SQL;Python\n"
        "CSVF-BAD,Data Analyst,,Global,2026-06-03,,Missing industry row,SQL\n"
    ).encode("utf-8")

    up = gen_client.post(
        "/api/v1/market-datasets/upload-csv-file",
        headers=headers,
        data={"source_name": "Bulk CSV Dataset", "source_type": "licensed_dataset"},
        files={"file": ("bulk_jds.csv", csv_bytes, "text/csv")},
    )
    assert up.status_code == 201
    summary = up.json()
    assert summary["total_received"] == 4
    assert summary["inserted"] == 2
    assert summary["deduplicated"] == 1
    assert summary["failed"] == 1
    assert len(summary["errors"]) == 1

    # 4. Manage imported datasets: verify source_details & delete
    ds_summary = gen_client.get("/api/v1/market-datasets/summary").json()
    src = next(s for s in ds_summary["source_details"] if s["name"] == "Bulk CSV Dataset")
    assert src["posting_count"] == 2

    del_res = gen_client.delete(
        f"/api/v1/market-datasets/sources/{src['id']}",
        headers=headers,
    )
    assert del_res.status_code == 204
    ds_after = gen_client.get("/api/v1/market-datasets/summary").json()
    assert all(s["name"] != "Bulk CSV Dataset" for s in ds_after["source_details"])


def test_fresher_preserves_official_role_requirements_without_lsrw_injection(
    gen_client: TestClient,
):
    from app.services.common_foundational_skills import is_mandatory_work_experience_skill

    assert is_mandatory_work_experience_skill("3+ years of professional experience") is True
    assert is_mandatory_work_experience_skill("SQL", "Write SQL queries") is False

    fresher_resp = gen_client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Financial Data Analyst", "experience_level": "Fresher"},
    )
    assert fresher_resp.status_code == 200
    fresher_rows = fresher_resp.json()["framework"]
    fresher_common = {r["skill_name"] for r in fresher_rows if r["skill_type"] == "Common Foundational"}
    assert not fresher_common
    assert len(fresher_rows)==12
    assert all(r.get("source_mapping_pixel_id") for r in fresher_rows)


def test_taxonomy_18_domains_multi_stack_and_super_admin_extensibility(gen_client: TestClient):
    """Verify 18 IT domains, Full Stack 6 stacks, multi-stack generation, and Super Admin extensibility."""
    tax_resp = gen_client.get("/api/v1/taxonomy")
    assert tax_resp.status_code == 200
    domains = tax_resp.json()["domains"]
    assert len(domains) >= 18

    fs_dom = next(d for d in domains if d["name"] == "Full Stack Development")
    fs_role = next(r for r in fs_dom["roles"] if r["name"] == "Full Stack Developer")
    stack_names = {s["name"] for s in fs_role["stacks"]}
    assert {
        "Java Full Stack",
        "Python Full Stack",
        "PHP Full Stack",
        "MERN Stack",
        "MEAN Stack",
        ".NET Full Stack",
    }.issubset(stack_names)

    # Multi-stack selection under Full Stack Developer
    gen_resp = gen_client.post(
        "/api/v1/frameworks/generate",
        json={
            "job_role": "Full Stack Developer",
            "domain": "Full Stack Development",
            "tech_stacks": ["Java Full Stack", "MERN Stack"],
            "experience_level": "Experienced",
        },
    )
    assert gen_resp.status_code == 200
    gen_body = gen_resp.json()
    assert set(gen_body["role_summary"]["tech_stacks"]) == {"Java Full Stack", "MERN Stack"}
    skill_names = {r["skill_name"] for r in gen_body["framework"]}
    assert {"Java", "Spring Boot", "MongoDB", "Express.js", "React", "Node.js"}.issubset(skill_names)
    assert "total_market_postings" in gen_body["evidence"]

    # Super Admin can add new domain, role, and stack; non-Super Admin gets 403
    hr_headers = _role_headers("hr_admin", "hr.tax@rsf.local")
    super_headers = _super_admin_headers(gen_client)

    assert (
        gen_client.post(
            "/api/v1/taxonomy/domains",
            headers=hr_headers,
            json={"name": "Quantum Computing"},
        ).status_code
        == 403
    )

    dom_add = gen_client.post(
        "/api/v1/taxonomy/domains",
        headers=super_headers,
        json={"name": "Quantum Computing", "description": "Quantum algorithms and Qiskit"},
    )
    assert dom_add.status_code == 201
    new_dom_id = dom_add.json()["id"]

    role_add = gen_client.post(
        "/api/v1/taxonomy/roles",
        headers=super_headers,
        json={"domain_id": new_dom_id, "name": "Quantum Software Engineer"},
    )
    assert role_add.status_code == 201
    new_role_id = role_add.json()["id"]

    stack_add = gen_client.post(
        "/api/v1/taxonomy/stacks",
        headers=super_headers,
        json={
            "role_id": new_role_id,
            "name": "Qiskit Python",
            "skills": [
                {
                    "skill_name": "Qiskit",
                    "skill_category": "Quantum Frameworks",
                    "skill_group": "Framework",
                    "requirement_type": "Mandatory",
                    "base_proficiency": 4,
                }
            ],
        },
    )
    assert stack_add.status_code == 201

    custom_gen = gen_client.post(
        "/api/v1/frameworks/generate",
        json={
            "job_role": "Quantum Software Engineer",
            "domain": "Quantum Computing",
            "tech_stacks": ["Qiskit Python"],
        },
    )
    assert custom_gen.status_code == 200
    assert any(r["skill_name"] == "Qiskit" for r in custom_gen.json()["framework"])


def test_data_management_permissions_templates_excel_preview_confirm_and_rollback(
    gen_client: TestClient,
):
    """Verify Section 9: RBAC, 10 datasets, .csv/.xlsx templates/exports, preview, error report, confirm, and rollback."""
    from openpyxl import Workbook

    super_headers = _super_admin_headers(gen_client)
    hr_headers = _role_headers("hr_admin", "hr.dm@rsf.local")
    mgr_headers = _role_headers("manager", "mgr.dm@rsf.local")

    # Regular users / unauthenticated blocked
    assert gen_client.get("/api/v1/data-management/datasets",headers={"Authorization":""}).status_code == 401
    assert gen_client.get("/api/v1/data-management/datasets", headers=mgr_headers).status_code == 403

    hr_datasets=gen_client.get("/api/v1/data-management/datasets",headers=hr_headers)
    assert [d["dataset_type"] for d in hr_datasets.json()["datasets"]]==["skills"]
    assert gen_client.get("/api/v1/data-management/export/domains?format=csv",headers=hr_headers).status_code==403
    # Platform administrators retain global dataset administration
    ds_resp = gen_client.get("/api/v1/data-management/datasets", headers=super_headers)
    assert ds_resp.status_code == 200
    assert len(ds_resp.json()["datasets"]) == 10

    # Download .xlsx template and .csv export
    tpl = gen_client.get("/api/v1/data-management/templates/skills?format=xlsx", headers=super_headers)
    assert tpl.status_code == 200
    assert "spreadsheetml" in tpl.headers["content-type"]

    exp = gen_client.get("/api/v1/data-management/export/domains?format=csv", headers=super_headers)
    assert exp.status_code == 200
    assert "Full Stack Development" in exp.text

    # Build an Excel (.xlsx) upload for short_forms with 1 valid, 1 duplicate, 1 error row
    wb = Workbook()
    ws = wb.active
    ws.append(["short_form", "full_form", "category"])
    ws.append(["GKE", "Google Kubernetes Engine", "Cloud"])
    ws.append(["GKE", "Google Kubernetes Engine", "Cloud"])  # duplicate
    ws.append(["", "Missing Short Form", "Cloud"])  # error
    buf = io.BytesIO()
    wb.save(buf)

    prev = gen_client.post(
        "/api/v1/data-management/preview",
        headers=super_headers,
        data={"dataset_type": "short_forms", "overwrite_existing": "false"},
        files={
            "file": (
                "short_forms.xlsx",
                buf.getvalue(),
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    assert prev.status_code == 200
    pbody = prev.json()
    assert pbody["total_rows"] == 3
    assert pbody["valid_rows"] == 1
    assert pbody["duplicate_rows"] == 1
    assert pbody["error_rows"] == 1
    batch_uid = pbody["batch_uid"]

    # Download error report CSV
    err_csv = gen_client.get(
        f"/api/v1/data-management/batches/{batch_uid}/errors.csv",
        headers=super_headers,
    )
    assert err_csv.status_code == 200
    assert "Missing required value" in err_csv.text

    # Confirm import as Admin
    conf = gen_client.post(f"/api/v1/data-management/confirm/{batch_uid}", headers=super_headers)
    assert conf.status_code == 200
    assert conf.json()["batch"]["status"] == "COMMITTED"
    assert conf.json()["batch"]["inserted_count"] == 1

    # Rollback restricted to Super Admin only
    assert (
        gen_client.post(
            f"/api/v1/data-management/rollback/{batch_uid}", headers=hr_headers
        ).status_code
        == 403
    )
    rb = gen_client.post(f"/api/v1/data-management/rollback/{batch_uid}", headers=super_headers)
    assert rb.status_code == 200
    assert rb.json()["status"] == "ROLLED_BACK"


def test_p0_2_chro_ca_ee_generation_coverage(gen_client: TestClient):
    """P0.2 verification: CHRO, CA, and Electrical Engineer generate structured competencies without HTTP 503."""
    # 1. CAN-HR-CHRO
    chro_res = gen_client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "CAN-HR-CHRO"},
    )
    assert chro_res.status_code == 200, f"CHRO generation failed: {chro_res.text}"
    chro_data = chro_res.json()
    assert chro_data["status"] == "ok"
    chro_skills = {s["skill_name"] for s in chro_data["framework"]}
    assert "Strategic Workforce Planning" in chro_skills
    assert "Executive Succession" in chro_skills
    assert "Compensation Committee Governance" in chro_skills
    assert "Organizational Design" in chro_skills

    # 2. CAN-FIN-CA
    ca_res = gen_client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "CAN-FIN-CA"},
    )
    assert ca_res.status_code == 200, f"CA generation failed: {ca_res.text}"
    ca_data = ca_res.json()
    assert ca_data["status"] == "ok"
    ca_skills = {s["skill_name"] for s in ca_data["framework"]}
    assert "Statutory Financial Audit" in ca_skills
    assert "IFRS/GAAP Compliance" in ca_skills
    assert "Corporate Taxation" in ca_skills
    assert "Financial Risk Management" in ca_skills

    # 3. Electrical Engineer
    ee_res = gen_client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Electrical Engineer"},
    )
    assert ee_res.status_code == 200, f"EE generation failed: {ee_res.text}"
    ee_data = ee_res.json()
    assert ee_data["status"] == "ok"
    ee_skills = {s["skill_name"] for s in ee_data["framework"]}
    assert "Power Distribution Systems" in ee_skills
    assert "Circuit Analysis" in ee_skills
    assert "Embedded Systems" in ee_skills
    assert "PLC Programming" in ee_skills
    assert "Industrial Safety" in ee_skills

