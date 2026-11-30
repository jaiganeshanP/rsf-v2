from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.importer import run_import
from app.main import app
from app.seed_demo import DEMO_PASSWORD, run_seed_demo
from app.services.search_synonyms import (
    expand_search_terms,
    get_flat_expanded_terms,
    matches_expanded_terms,
    normalize_query,
)

WORKBOOK_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx"
)


@pytest.fixture(scope="module")
def search_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    with Session() as db:
        assert run_import(db, WORKBOOK_PATH).passed is True
        run_seed_demo(db)

    def override_db():
        with Session() as s:
            yield s

    app.dependency_overrides[get_db] = override_db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_synonym_expansion_and_word_boundaries():
    assert normalize_query("  JR   DEV ") == "jr dev"
    assert "junior" in get_flat_expanded_terms("JR")
    assert "senior" in get_flat_expanded_terms("sr")
    assert "quality assurance" in get_flat_expanded_terms("QA")
    assert "business analyst" in get_flat_expanded_terms("BA")
    assert "project manager" in get_flat_expanded_terms("PM")
    assert "full stack developer" in get_flat_expanded_terms("FULL STACK")
    assert "bachelor of engineering" in get_flat_expanded_terms("BE")
    assert "master of computer applications" in get_flat_expanded_terms("MCA")

    # Word boundary prevents "BE" from falsely matching "Developer"
    be_groups = expand_search_terms("BE")
    assert not matches_expanded_terms(["Backend Developer", "Software"], be_groups)
    assert matches_expanded_terms(["BE Computer Science", "Java"], be_groups)

    # Multi-token "JR DEV" matches "Junior Java Developer" and "Jr Python Developer"
    jr_dev = expand_search_terms("JR DEV")
    assert matches_expanded_terms(["Junior Java Developer"], jr_dev)
    assert matches_expanded_terms(["Jr Python Developer"], jr_dev)
    assert not matches_expanded_terms(["Junior Data Analyst"], jr_dev)


def test_role_search_api_expands_abbreviations_across_roles_and_skills(
    search_client: TestClient,
):
    # JR returns Junior Java Developer, Jr Python Developer, Junior Software Engineer, Junior Data Analyst
    jr = search_client.get("/api/v1/roles/search?q=JR").json()
    assert "junior" in jr["expanded_terms"]
    jr_names = {r["role_name"] for r in jr["results"]}
    assert {
        "Junior Java Developer",
        "Jr Python Developer",
        "Junior Software Engineer",
        "Junior Data Analyst",
    }.issubset(jr_names)

    # DEV matches Backend Developer, Frontend Developer, Full Stack Developer, Fresher Java Developer
    dev = search_client.get("/api/v1/roles/search?q=DEV").json()
    dev_names = {r["role_name"] for r in dev["results"]}
    assert "Backend Developer" in dev_names
    assert "Fresher Java Developer" in dev_names

    # QA matches QA Automation Engineer
    qa = search_client.get("/api/v1/roles/search?q=QA").json()
    assert any(r["role_name"] == "QA Automation Engineer" for r in qa["results"])

    # BA matches Business Analyst
    ba = search_client.get("/api/v1/roles/search?q=BA").json()
    assert any(r["role_name"] == "Business Analyst" for r in ba["results"])

    # PM matches Product Manager & Project Manager
    pm = search_client.get("/api/v1/roles/search?q=PM").json()
    pm_names = {r["role_name"] for r in pm["results"]}
    assert "Product Manager" in pm_names
    assert "Project Manager" in pm_names

    # FULL STACK matches Full Stack Developer
    fs = search_client.get("/api/v1/roles/search?q=FULL%20STACK").json()
    assert any(r["role_name"] == "Full Stack Developer" for r in fs["results"])

    # Skill synonym k8s matches Kubernetes roles in KB (Cloud Engineer / DevOps Engineer)
    token = search_client.post(
        "/api/v1/auth/login",
        json={"email": "platform@rsf.local", "password": DEMO_PASSWORD},
    ).json()["access_token"]
    k8s = search_client.get(
        "/api/v1/roles/search?q=k8s", headers={"Authorization": f"Bearer {token}"}
    ).json()
    assert any(r["role_name"] == "Cloud Engineer" for r in k8s["results"])


def test_org_portal_search_supports_abbreviations_and_skill_names(
    search_client: TestClient,
):
    token = search_client.post(
        "/api/v1/auth/login",
        json={"email": "platform@rsf.local", "password": DEMO_PASSWORD},
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    qa_roles = search_client.get("/api/v1/org/roles?q=QA", headers=headers).json()
    assert any(r["job_title"] == "QA Automation Engineer" for r in qa_roles)

    k8s_roles = search_client.get("/api/v1/org/roles?q=k8s", headers=headers).json()
    assert any(r["job_title"] == "Cloud Engineer" for r in k8s_roles)


def test_non_it_roles_search_suggestions_typos_and_generation(search_client: TestClient):
    # Suggests Video Editor, CNC Machine Operator, Wheel Alignment Technician (even with typo), Managing Director
    ve = search_client.get("/api/v1/roles/search?q=video%20editor").json()
    assert any(r["role_name"] == "Video Editor" for r in ve["results"])

    cnc = search_client.get("/api/v1/roles/search?q=cnc").json()
    assert any(r["role_name"] == "CNC Machine Operator" for r in cnc["results"])

    wheel = search_client.get("/api/v1/roles/search?q=wheel%20alaignment").json()
    assert any(r["role_name"] == "Wheel Alignment Technician" for r in wheel["results"])

    md = search_client.get("/api/v1/roles/search?q=managing%20dir").json()
    assert any(r["role_name"] == "Managing Director" for r in md["results"])

    # Generating frameworks for all 4 non-IT roles produces domain-authentic skills (never IT fallback)
    checks = [
        ("Video Editor", "Adobe Premiere Pro", "On-Page SEO"),
        ("CNC Machine Operator", "G-Code & M-Code Interpretation", "Spring Boot"),
        ("wheel alaignment", "Camber, Caster & Toe Calibration", "Active Directory"),
        ("managing dir", "P&L Ownership & Capital Allocation", "DHCP"),
    ]
    for query_role, expected_skill, forbidden_skill in checks:
        gen = search_client.post(
            "/api/v1/frameworks/generate",
            json={"job_role": query_role, "geography": "Global"},
        )
        assert gen.status_code == 200, gen.text
        data = gen.json()
        assert data["status"] == "ok"
        skill_names = {row["skill_name"] for row in data["framework"]}
        assert expected_skill in skill_names, f"{expected_skill} missing for {query_role}: {skill_names}"
        assert forbidden_skill not in skill_names


def test_clean_and_correct_role_title_and_typo_resolution(search_client: TestClient):
    from app.services.search_synonyms import clean_and_correct_role_title

    res1 = clean_and_correct_role_title("Sr Python Develper")
    assert res1["corrected_title"] == "Senior Python Developer"
    assert res1["canonical_role"] == "Python Developer"
    assert res1["seniority"] == "Senior"
    assert res1["was_corrected"] is True

    res2 = clean_and_correct_role_title("jr java enginer")
    assert res2["corrected_title"] == "Junior Java Engineer"
    assert res2["canonical_role"] == "Java Engineer"
    assert res2["seniority"] == "Junior"

    res3 = clean_and_correct_role_title("py dev")
    assert res3["corrected_title"] == "Python Developer"

    # API test: Generating for "Sr Python Develper" must fix mistake and display "Senior Python Developer"
    resp = search_client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Sr Python Develper"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["role_summary"]["role_name"] == "Senior Python Developer"
    assert body["role_summary"]["seniority"] == "Senior"
    assert any("Normalized role title from 'Sr Python Develper' to 'Senior Python Developer'" in a for a in body["validation"]["assumptions"])



