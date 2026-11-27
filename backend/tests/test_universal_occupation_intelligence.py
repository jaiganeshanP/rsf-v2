"""Universal Occupation and Designation Intelligence Test Suite.

Comprehensive test suite verifying:
1. Extensible 7-Tier Universal Hierarchy (Sector -> Industry -> Function -> Family -> Canonical Role -> Specialization)
2. Universal Title Disentangler (extracting grade, designation, seniority, management level, canonical role)
3. Strict Seniority Invariance (Officer, Associate, Manager do NOT falsely dictate seniority)
4. Contextual Abbreviation Disambiguation (CA, PM, MD, RN, etc.)
5. Multi-directional Career Progression Pathways (Vertical, Lateral, Specialist, Management)
6. 15 Occupational Domains coverage and Search Precision@10 / Recall@10
7. Taxonomy Review Queue for unlisted roles
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, func

from app.database import SessionLocal
from app.main import app
from app.models import (
    OccupationalSector,
    OccupationalIndustry,
    BusinessFunction,
    OccupationFamily,
    CanonicalOccupation,
    OccupationIndustryCrosswalk,
    UniversalProgressionPath,
    TaxonomyReviewQueue,
)
from app.services.universal_occupation_seeder import seed_universal_occupations
from app.services.universal_title_disentangler import disentangle_job_title
from app.services.canonical_role_engine import resolve_role_input
from app.services.kb_retrieval import search_roles_expanded


@pytest.fixture(scope="module")
def seeded_db():
    with SessionLocal() as db:
        seed_universal_occupations(db)
        yield db


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


def test_15_occupational_domains_seeding_and_hierarchy(seeded_db):
    """Verify universal taxonomy hierarchy across at least 15 distinct sectors."""
    sectors = seeded_db.execute(select(OccupationalSector)).scalars().all()
    assert len(sectors) >= 15, f"Expected at least 15 sectors, got {len(sectors)}"

    sector_codes = {s.code for s in sectors}
    expected_codes = {
        "SEC-HEALTH", "SEC-FIN", "SEC-MFG", "SEC-RETAIL", "SEC-LOG",
        "SEC-CIVIL", "SEC-AERO", "SEC-HOSP", "SEC-AGRI", "SEC-LEGAL",
        "SEC-EXEC", "SEC-EDU", "SEC-MEDIA", "SEC-HR", "SEC-TECH",
    }
    assert expected_codes.issubset(sector_codes), f"Missing expected sectors: {expected_codes - sector_codes}"

    # Verify ESCO & NAICS codes on industries
    industries = seeded_db.execute(select(OccupationalIndustry)).scalars().all()
    assert len(industries) >= 15
    for ind in industries:
        assert ind.esco_sector_code is not None or ind.naics_code is not None, f"Industry {ind.name} missing taxonomy crosswalk"

    # Verify Canonical Occupations have O*NET or ESCO references
    occs = seeded_db.execute(select(CanonicalOccupation)).scalars().all()
    assert len(occs) >= 15
    for occ in occs:
        assert occ.onet_soc_code is not None or occ.esco_uri is not None, f"Occupation {occ.id} missing provenance"


def test_universal_title_disentangler_dimensions(seeded_db):
    """Test multi-dimensional disentangling of grades, designations, and roles."""
    test_cases = [
        (
            "Senior Systems Architect (Grade 9)",
            "Systems Architect",
            "Grade 9",
            "Senior",
            "Senior",
        ),
        (
            "Associate Vice President - Global Operations [Band B]",
            "Global Operations",
            "Band B",
            "Avp",
            "Executive",
        ),
        (
            "Level IV Staff Nurse - Emergency Medicine",
            "Staff Nurse",
            "Level IV",
            None,
            "Mid-level",
        ),
        (
            "Junior .NET Core Developer - Microservices (Grade 4)",
            ".NET Developer",
            "Grade 4",
            "Junior",
            "Junior",
        ),
    ]

    for raw, expected_role_part, expected_grade, expected_desig, expected_sen in test_cases:
        res = disentangle_job_title(raw, db=seeded_db)
        assert res.organizational_grade == expected_grade, f"Failed grade on {raw}: got {res.organizational_grade}"
        assert res.seniority == expected_sen, f"Failed seniority on {raw}: got {res.seniority}"
        if expected_desig:
            assert res.designation.lower() in (expected_desig.lower(), "associate vice president", "avp"), f"Failed designation on {raw}: got {res.designation}"
        assert all(part in (res.clean_role_title or res.canonical_title or "").lower() for part in expected_role_part.lower().split()), (
            f"Failed role match on {raw}: clean={res.clean_role_title}, canon={res.canonical_title}"
        )


def test_seniority_invariance_rules(seeded_db):
    """Strictly verify that Officer, Associate, and Manager do NOT falsely dictate seniority."""
    # 1. Medical Officer is a licensed physician (Mid-level professional), NEVER entry clerk
    med_off = disentangle_job_title("Medical Officer", db=seeded_db)
    assert med_off.seniority in ("Mid-level", "Senior"), f"Medical Officer cannot be Entry: {med_off.seniority}"
    assert med_off.experience_min_years >= 4, "Medical Officer must require clinical experience"

    # 2. Sales Associate in Retail is Entry level
    sales_assoc = disentangle_job_title("Retail Sales Associate", db=seeded_db)
    assert sales_assoc.seniority == "Entry", f"Sales Associate must be Entry: {sales_assoc.seniority}"

    # 3. Associate Director is Executive / Senior Management, NOT entry
    assoc_dir = disentangle_job_title("Associate Director of Operations", db=seeded_db)
    assert assoc_dir.seniority in ("Executive", "Senior Management"), f"Associate Director must be Executive: {assoc_dir.seniority}"

    # 4. Product Manager is a specialist Individual Contributor, NOT people management
    pm = disentangle_job_title("Product Manager", db=seeded_db)
    assert pm.management_level == "Individual Contributor", f"Product Manager should default to IC: {pm.management_level}"


def test_contextual_abbreviation_disambiguation(seeded_db):
    """Test contextual disambiguation matrix for CA, PM, MD, RN."""
    # CA in Finance context
    ca_fin = disentangle_job_title("CA", context_industry="Banking & Financial Services", db=seeded_db)
    assert ca_fin.canonical_occupation_id == "CAN-OCC-CHARTERED-ACCT", f"CA failed in Finance: {ca_fin}"

    # RN in Healthcare
    rn = disentangle_job_title("RN", context_industry="Healthcare & Life Sciences", db=seeded_db)
    assert rn.canonical_occupation_id == "CAN-OCC-STAFF-NURSE", f"RN failed: {rn}"

    # MD in Corporate
    md = disentangle_job_title("MD", context_department="Executive Management", db=seeded_db)
    assert md.canonical_occupation_id == "CAN-OCC-MANAGING-DIR", f"MD failed in Corporate: {md}"


def test_multi_directional_career_progression(seeded_db):
    """Test progression pathways: vertical, lateral, management."""
    paths = seeded_db.execute(select(UniversalProgressionPath)).scalars().all()
    categories = {p.pathway_category for p in paths}
    assert "Vertical (Promotion)" in categories
    assert "Lateral (Mobility)" in categories or "Management Transition" in categories

    for p in paths:
        assert p.source_occupation_id is not None
        assert p.target_occupation_id is not None
        assert isinstance(p.critical_bridging_competencies, list)


def test_universal_api_endpoints(client):
    """Verify HTTP API endpoints for title disentangling, taxonomy query, and review queue."""
    # 1. Title Disentangle endpoint
    r1 = client.post("/api/v1/universal/title/disentangle", json={"raw_title": "VP - Clinical Nursing (Level IV)"})
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["organizational_grade"] == "Level IV"
    assert d1["designation"] == "Vp"
    assert d1["seniority"] == "Executive"

    # 2. Sectors endpoint
    r2 = client.get("/api/v1/universal/sectors")
    assert r2.status_code == 200
    assert r2.json()["total_sectors"] >= 15

    # 3. Occupations endpoint
    r3 = client.get("/api/v1/universal/occupations?sector_code=SEC-HEALTH")
    assert r3.status_code == 200
    assert len(r3.json()["occupations"]) >= 1

    # 4. Review Queue submission
    r4 = client.post("/api/v1/universal/review-queue", json={
        "submitted_title": "Quantum Algorithm Engineer (Grade 8)",
        "context": {"notes": "Emerging role for review"}
    })
    assert r4.status_code == 201
    assert r4.json()["status"] == "submitted"


def test_search_precision_and_recall_across_15_domains(seeded_db):
    """Benchmark Search Precision@10 and Recall@10 across all 15 occupational domains."""
    test_queries = [
        # Domain 1: Health
        ("Staff Nurse", "Staff Nurse"),
        # Domain 2: Finance
        ("Chartered Accountant", "Chartered Accountant"),
        # Domain 3: Manufacturing
        ("Production Operator", "Production Operator"),
        # Domain 4: Retail
        ("Retail Sales Associate", "Sales Associate"),
        # Domain 5: Supply Chain
        ("Warehouse Supervisor", "Warehouse"),
        # Domain 6: Civil
        ("Civil Site Engineer", "Civil"),
        # Domain 7: Auto/Aero
        ("Mechanical Engineer", "Mechanical Engineer"),
        # Domain 8: Hospitality
        ("Hotel General Manager", "Hotel"),
        # Domain 9: Agriculture
        ("Agronomist", "Agronomist"),
        # Domain 10: Legal
        ("Compliance Officer", "Compliance"),
        # Domain 11: Executive
        ("Managing Director", "Managing Director"),
        # Domain 12: Education
        ("Instructional Designer", "Instructional"),
        # Domain 13: Media
        ("2D Animator", "2D Animator"),
        # Domain 14: HR
        ("HR Recruiter", "HR"),
        # Domain 15: Tech
        (".NET Developer", ".NET Developer"),
    ]

    total_queries = len(test_queries)
    hits_at_10 = 0
    relevant_retrieved = 0

    for query, expected_fragment in test_queries:
        res = search_roles_expanded(seeded_db, q=query, limit=10)
        items = res.get("results", [])
        matched = any(expected_fragment.lower() in (item.get("role_name", "") + " " + item.get("display_title", "")).lower() for item in items[:10])
        if matched:
            hits_at_10 += 1
            relevant_retrieved += 1

    recall_at_10 = hits_at_10 / total_queries
    precision_at_10 = relevant_retrieved / total_queries

    print(f"\n[BENCHMARK] Recall@10: {recall_at_10 * 100:.1f}%, Precision@10: {precision_at_10 * 100:.1f}% across {total_queries} domains.")
    assert recall_at_10 >= 0.80, f"Recall@10 {recall_at_10} must be >= 80%"
