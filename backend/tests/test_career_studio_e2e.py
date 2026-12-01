"""Comprehensive verification & latency benchmark for Career Intelligence & Resume Studio."""

from __future__ import annotations

import statistics
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import create_engine, inspect
from app.auth import create_access_token
from app.models import Company, Department, Employee, JobRole, RoleSkillMapping, Skill, User
from app.models_career_studio import CandidateCVExtraction, ResumeDocument, UserOnboardingState
from app.services.cv_intelligence import extract_structured_cv
from app.services.cv_upload import extract_cv_text
from app.services.resume_studio_service import (
    build_resume_template,
    export_resume_docx,
    export_resume_pdf,
    rewrite_resume_section,
    score_resume_against_target,
)


def _auth_headers(user: User) -> dict[str, str]:
    token = create_access_token(user)
    return {"Authorization": f"Bearer {token}"}


def _seed_test_entities(db_session):
    tag = uuid.uuid4().hex[:6].upper()
    comp_a = Company(id=f"CMP-{tag}-A", name=f"Career Studio Corp {tag} A", industry="Technology", industry_domain="Software")
    comp_b = Company(id=f"CMP-{tag}-B", name=f"Career Studio Corp {tag} B", industry="Finance", industry_domain="FinTech")
    dept_a = Department(id=f"DEP-{tag}-A", company_id=comp_a.id, name="Engineering")
    dept_b = Department(id=f"DEP-{tag}-B", company_id=comp_b.id, name="Engineering")
    role_a = JobRole(
        id=f"ROL-{tag}-A",
        company_id=comp_a.id,
        department_id=dept_a.id,
        job_title="Python Backend Engineer",
        job_family="Engineering",
        career_level="Junior",
        industry="Technology",
    )
    role_b = JobRole(
        id=f"ROL-{tag}-B",
        company_id=comp_b.id,
        department_id=dept_b.id,
        job_title="FinTech Data Analyst",
        job_family="Data",
        career_level="Mid",
        industry="Finance",
    )
    skill_py = Skill(id=f"SKL-{tag}-PY", name="Python", category="Programming", definition="Python", skill_type="Technical")
    skill_pg = Skill(id=f"SKL-{tag}-PG", name="PostgreSQL", category="Database", definition="PostgreSQL", skill_type="Technical")
    skill_k8s = Skill(id=f"SKL-{tag}-K8", name="Kubernetes", category="Cloud", definition="Kubernetes", skill_type="Technical")
    db_session.add_all([comp_a, comp_b, dept_a, dept_b, role_a, role_b, skill_py, skill_pg, skill_k8s])
    db_session.flush()
    db_session.add_all([
        RoleSkillMapping(
            pixel_id=f"PX-{tag}-1", role_id=role_a.id, skill_id=skill_py.id, company_id=comp_a.id,
            department_id=dept_a.id, industry="Technology", required_level=3,
            requirement_type="Mandatory", importance="Mandatory", lifecycle_status="Active",
            skill_trend="Current", demand_direction="Growing", observation_period="2026-Q1",
            trend_rationale="Core language", confidence_score=0.95,
        ),
        RoleSkillMapping(
            pixel_id=f"PX-{tag}-2", role_id=role_a.id, skill_id=skill_pg.id, company_id=comp_a.id,
            department_id=dept_a.id, industry="Technology", required_level=2,
            requirement_type="Mandatory", importance="Mandatory", lifecycle_status="Active",
            skill_trend="Current", demand_direction="Stable", observation_period="2026-Q1",
            trend_rationale="Core DB", confidence_score=0.9,
        ),
        RoleSkillMapping(
            pixel_id=f"PX-{tag}-3", role_id=role_a.id, skill_id=skill_k8s.id, company_id=comp_a.id,
            department_id=dept_a.id, industry="Technology", required_level=2,
            requirement_type="Preferred", importance="Medium", lifecycle_status="Active",
            skill_trend="Emerging", demand_direction="Growing", observation_period="2026-Q1",
            trend_rationale="Cloud ops", confidence_score=0.85,
        ),
        RoleSkillMapping(
            pixel_id=f"PX-{tag}-4", role_id=role_b.id, skill_id=skill_py.id, company_id=comp_b.id,
            department_id=dept_b.id, industry="Finance", required_level=3,
            requirement_type="Mandatory", importance="Mandatory", lifecycle_status="Active",
            skill_trend="Current", demand_direction="Stable", observation_period="2026-Q1",
            trend_rationale="Analytics", confidence_score=0.9,
        ),
    ])
    emp_a = Employee(
        id=f"EMP-{tag}-A",
        company_id=comp_a.id,
        department_id=dept_a.id,
        role_id=role_a.id,
        full_name="Asha Candidate",
        email=f"asha.{tag}@example.com",
    )
    emp_b = Employee(
        id=f"EMP-{tag}-B",
        company_id=comp_b.id,
        department_id=dept_b.id,
        role_id=role_b.id,
        full_name="Bob OtherTenant",
        email=f"bob.{tag}@example.com",
    )
    db_session.add_all([emp_a, emp_b])
    db_session.flush()

    user_a = User(
        email=f"asha.{tag}@example.com",
        full_name="Asha Candidate",
        hashed_password="x",
        role="employee",
        company_id=comp_a.id,
        employee_id=emp_a.id,
        is_active=True,
        is_verified=True,
    )
    user_b = User(
        email=f"bob.{tag}@example.com",
        full_name="Bob OtherTenant",
        hashed_password="x",
        role="employee",
        company_id=comp_b.id,
        employee_id=emp_b.id,
        is_active=True,
        is_verified=True,
    )
    db_session.add_all([user_a, user_b])
    db_session.flush()
    return user_a, user_b, role_a, role_b, emp_a


def test_cv_extraction_deduplication_and_evidence():
    sample_cv = """
    Jane Doe
    jane.doe@example.com | +1 555-123-4567 | https://github.com/janedoe

    SUMMARY
    Motivated computer science graduate with Python and React projects.

    EDUCATION
    B.Tech in Computer Science, 2025

    SKILLS
    Python, python, React, React.js, PostgreSQL, SQL

    PROJECTS
    Built an ATS-friendly resume parser using Python and FastAPI.
    """
    extracted = extract_structured_cv(sample_cv)
    assert extracted["personal_info"]["email"] == "jane.doe@example.com"
    assert extracted["verified"] is False
    assert extracted["review_required"] is True
    skill_names = [s["name"].lower() for s in extracted["skills"]]
    assert skill_names.count("python") == 1
    assert len(extracted["projects"]) >= 1
    assert "https://github.com/janedoe" in extracted["portfolio_links"]


def test_fresher_and_experienced_resume_templates_and_ats_scoring():
    fresher = build_resume_template(track="fresher", creation_method="scratch")
    assert "career_objective" in fresher["section_order"]
    assert "academic_projects" in fresher["section_order"]

    experienced = build_resume_template(track="experienced", creation_method="scratch")
    assert "professional_summary" in experienced["section_order"]
    assert "employment_history" in experienced["section_order"]

    experienced["personal_info"]["full_name"] = "Alex Rivera"
    experienced["technical_skills"] = ["Python", "FastAPI"]
    score = score_resume_against_target(
        experienced,
        track="experienced",
        target_skills=["Python", "FastAPI", "Kubernetes"],
        job_description="Looking for a Python FastAPI engineer with Kubernetes experience.",
    )
    assert score["auto_inserted_missing_skills"] is False
    assert "kubernetes" in score["missing_skills"]
    assert 0.0 <= score["overall_score"] <= 100.0


def test_responsible_ai_rewrite_asks_for_missing_facts():
    empty_res = rewrite_resume_section(section_name="professional_summary", original_text="")
    assert empty_res["needs_user_input"] is True
    assert "Please provide factual details" in empty_res["question"]

    ok_res = rewrite_resume_section(
        section_name="professional_summary",
        original_text="Built REST APIs in Python",
        target_role="Backend Engineer",
    )
    assert ok_res["needs_user_input"] is False
    assert "Backend Engineer" in ok_res["rewritten_text"]


def test_pdf_and_docx_export_roundtrip_readable_by_parsers():
    content = build_resume_template(track="fresher", creation_method="scratch")
    content["personal_info"] = {"full_name": "Priya Nair", "email": "priya@example.com", "phone": "", "location": "Bengaluru"}
    content["career_objective"] = "Seeking an entry-level Backend Engineer role."
    content["technical_skills"] = ["Python", "PostgreSQL", "FastAPI"]
    content["academic_projects"] = ["Built a Career Intelligence platform."]

    pdf_bytes = export_resume_pdf(content)
    assert pdf_bytes.startswith(b"%PDF-")
    extracted_pdf_text = extract_cv_text("resume.pdf", pdf_bytes)
    assert "Priya Nair" in extracted_pdf_text
    assert "Python" in extracted_pdf_text

    docx_bytes = export_resume_docx(content)
    assert docx_bytes.startswith(b"PK")
    extracted_docx_text = extract_cv_text("resume.docx", docx_bytes)
    assert "Priya Nair" in extracted_docx_text
    assert "PostgreSQL" in extracted_docx_text


def test_end_to_end_api_deduplication_isolation_versioning_and_onboarding(client, db_session):
    # Verify schema tables exist in PostgreSQL
    inspector = inspect(db_session.bind)
    tables = set(inspector.get_table_names())
    assert {"candidate_cv_extractions", "resume_documents", "user_onboarding_states"} <= tables

    user_a, user_b, role_a, role_b, emp_a = _seed_test_entities(db_session)
    headers_a = _auth_headers(user_a)
    headers_b = _auth_headers(user_b)

    # 1. Upload CV #1 (PDF) and verify extraction + deduplication on repeat upload
    cv1 = build_resume_template(track="experienced", creation_method="scratch")
    cv1["personal_info"] = {"full_name": "Asha Candidate", "email": "asha.cs@example.com", "phone": "", "location": "Bengaluru"}
    cv1["technical_skills"] = ["Python", "PostgreSQL"]
    pdf1 = export_resume_pdf(cv1)

    r1 = client.post(
        "/api/career-studio/cv/extract",
        headers=headers_a,
        data={"consent": "true"},
        files={"file": ("asha_v1.pdf", pdf1, "application/pdf")},
    )
    assert r1.status_code == 200, r1.text
    d1 = r1.json()
    assert d1["deduplicated"] is False
    assert d1["verified"] is False

    # Repeat upload of identical CV bytes must deduplicate cleanly
    r1_dup = client.post(
        "/api/career-studio/cv/extract",
        headers=headers_a,
        data={"consent": "true"},
        files={"file": ("asha_v1_copy.pdf", pdf1, "application/pdf")},
    )
    assert r1_dup.status_code == 200
    assert r1_dup.json()["deduplicated"] is True
    assert r1_dup.json()["id"] == d1["id"]

    # Upload CV #2 with overlapping Python skill + new React skill -> deduplicated canonical skills + multiple evidence records
    cv2 = build_resume_template(track="experienced", creation_method="scratch")
    cv2["personal_info"] = {"full_name": "Asha Candidate", "email": "asha.cs@example.com", "phone": "", "location": "Bengaluru"}
    cv2["technical_skills"] = ["python", "React"]
    pdf2 = export_resume_pdf(cv2)

    r2 = client.post(
        "/api/career-studio/cv/extract",
        headers=headers_a,
        data={"consent": "true"},
        files={"file": ("asha_v2.pdf", pdf2, "application/pdf")},
    )
    assert r2.status_code == 200

    skills_res = client.get("/api/career-studio/cv/skills", headers=headers_a)
    assert skills_res.status_code == 200
    skills_list = skills_res.json()["skills"]
    py_skills = [s for s in skills_list if s["name"].lower() == "python"]
    assert len(py_skills) == 1
    assert len(py_skills[0]["evidence_records"]) == 2

    # 2. Role recommendation + contextual journey links + non-auto target switch
    rec_res = client.post(
        "/api/career-studio/roles/recommend",
        headers=headers_a,
        json={"candidate_skills": ["Python", "PostgreSQL"], "years_of_experience": 2.0, "is_fresher": False},
    )
    assert rec_res.status_code == 200
    rec_data = rec_res.json()
    assert rec_data["auto_switched_role"] is False
    assert len(rec_data["recommendations"]) >= 1
    first_rec = rec_data["recommendations"][0]
    assert "compatibility_score" in first_rec and "market_attractiveness_score" in first_rec
    assert first_rec["journey_links"]["fulfil_my_gap"] == f"/learning/path/{emp_a.id}/{role_a.id}"
    assert first_rec["journey_links"]["create_tailored_cv"].startswith(f"/resume-studio?roleId={role_a.id}")

    # 3. Resume creation (cv_upload + profile_autofill), finalization protection, versioning, PDF/DOCX export, and tenant isolation
    res_cv = client.post(
        "/api/career-studio/resumes",
        headers=headers_a,
        json={
            "title": "Asha Backend CV",
            "track": "experienced",
            "creation_method": "cv_upload",
            "extraction_id": d1["id"],
            "target_role_id": role_a.id,
            "target_role_name": role_a.job_title,
        },
    )
    assert res_cv.status_code == 201
    resume_id = res_cv.json()["id"]

    # Tenant isolation: User B must get 403 accessing User A's resume
    assert client.get(f"/api/career-studio/resumes/{resume_id}", headers=headers_b).status_code == 403
    assert client.get(f"/api/career-studio/resumes/{resume_id}/export/pdf", headers=headers_b).status_code == 403

    # Finalize and verify 409 overwrite guard
    fin = client.put(
        f"/api/career-studio/resumes/{resume_id}",
        headers=headers_a,
        json={"is_finalized": True, "confirm_finalized_update": True},
    )
    assert fin.status_code == 200
    blocked = client.put(
        f"/api/career-studio/resumes/{resume_id}",
        headers=headers_a,
        json={"title": "Mutated Without Confirm"},
    )
    assert blocked.status_code == 409

    # Create v2 from finalized v1
    v2 = client.post(
        "/api/career-studio/resumes",
        headers=headers_a,
        json={
            "title": "Asha Backend CV v2",
            "track": "experienced",
            "creation_method": "profile_autofill",
            "parent_version_id": resume_id,
        },
    )
    assert v2.status_code == 201
    assert v2.json()["version_number"] == 2

    # Export PDF and DOCX via API
    pdf_dl = client.get(f"/api/career-studio/resumes/{resume_id}/export/pdf", headers=headers_a)
    assert pdf_dl.status_code == 200 and pdf_dl.content.startswith(b"%PDF-")
    docx_dl = client.get(f"/api/career-studio/resumes/{resume_id}/export/docx", headers=headers_a)
    assert docx_dl.status_code == 200 and docx_dl.content.startswith(b"PK")

    # 4. Onboarding state persistence
    ob0 = client.get("/api/career-studio/onboarding", headers=headers_a)
    assert ob0.status_code == 200 and ob0.json()["should_auto_launch"] is True
    ob1 = client.put(
        "/api/career-studio/onboarding",
        headers=headers_a,
        json={"status": "completed", "completed_steps": ["emp-profile", "emp-resume"], "tour_version": "3.0.0"},
    )
    assert ob1.status_code == 200 and ob1.json()["should_auto_launch"] is False


def test_latency_p50_p95_benchmarks(client, db_session):
    user_a, _, role_a, _, _ = _seed_test_entities(db_session)
    headers_a = _auth_headers(user_a)

    content = build_resume_template(track="experienced", creation_method="scratch")
    content["technical_skills"] = ["Python", "PostgreSQL", "FastAPI"]
    pdf_bytes = export_resume_pdf(content)

    # Benchmark deterministic ATS scoring
    ats_ms: list[float] = []
    for _ in range(25):
        t0 = time.perf_counter()
        score_resume_against_target(content, track="experienced", target_skills=["Python", "PostgreSQL", "Kubernetes"])
        ats_ms.append((time.perf_counter() - t0) * 1000.0)

    # Benchmark role recommendation API
    rec_ms: list[float] = []
    for _ in range(15):
        t0 = time.perf_counter()
        res = client.post(
            "/api/career-studio/roles/recommend",
            headers=headers_a,
            json={"candidate_skills": ["Python", "PostgreSQL"], "years_of_experience": 1.5},
        )
        assert res.status_code == 200
        rec_ms.append((time.perf_counter() - t0) * 1000.0)

    # Benchmark CV extraction
    cv_ms: list[float] = []
    for _ in range(10):
        t0 = time.perf_counter()
        text = extract_cv_text("bench.pdf", pdf_bytes)
        extract_structured_cv(text)
        cv_ms.append((time.perf_counter() - t0) * 1000.0)

    for label, samples in [("ats_score", ats_ms), ("role_recommend_api", rec_ms), ("cv_extract", cv_ms)]:
        p50 = statistics.median(samples)
        p95 = sorted(samples)[max(0, int(len(samples) * 0.95) - 1)]
        print(f"BENCHMARK {label}: p50={p50:.2f}ms p95={p95:.2f}ms")
        assert p50 < 250.0
        assert p95 < 500.0
