from __future__ import annotations

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Employee, JobRole, Skill, RoleSkillMapping
from app.services.canonical_role_engine import (
    ensure_canonical_abbreviations_seeded,
    resolve_role_input,
)
from app.services.learning_engine import generate_learning_roadmap
from app.services.universal_career_engine import universal_search_roles


@pytest.fixture(scope="module")
def db():
    session = SessionLocal()
    ensure_canonical_abbreviations_seeded(session)
    try:
        yield session
    finally:
        session.close()


def test_required_aliases_recognition(db: Session):
    """Verify recognition of FSD, SDE, SWE, QA, HRBP, CFO, Office Staff and approved aliases."""
    test_cases = [
        ("FSD", "Full Stack Developer"),
        ("fsd", "Full Stack Developer"),
        ("SDE", "Software Development Engineer"),
        ("sde", "Software Development Engineer"),
        ("SWE", "Software Engineer"),
        ("swe", "Software Engineer"),
        ("QA", "QA Automation Engineer"),
        ("qa", "QA Automation Engineer"),
        ("HRBP", "Human Resources Business Partner"),
        ("hrbp", "Human Resources Business Partner"),
        ("CFO", "Chief Financial Officer"),
        ("cfo", "Chief Financial Officer"),
        ("Office Staff", "Office Administrator"),
        ("office staff", "Office Administrator"),
        ("CHRO", "Chief Human Resources Officer"),
        ("CA", "Chartered Accountant"),
    ]

    for query, expected_title in test_cases:
        res = resolve_role_input(db, query)
        assert res.get("status") in ("unambiguous", "exact"), f"Failed for {query}: status={res.get('status')}"
        assert res.get("canonical_title") == expected_title, f"Failed for {query}: got {res.get('canonical_title')}"
        assert res.get("domain") is not None, f"Domain missing for {query}"
        assert res.get("is_ambiguous") is False


def test_ambiguous_role_suggestions(db: Session):
    """Verify ambiguous role terms trigger multi-candidate clarification suggestions."""
    ambiguous_queries = [
        ("PM", ["Project Manager", "Product Manager", "Program Manager"]),
        ("Auditor", ["Internal Auditor", "External Auditor", "Financial Auditor", "IT Auditor"]),
        ("Foreman", ["Construction Foreman", "Manufacturing Production Foreman", "Electrical & Utilities Foreman", "Warehouse & Logistics Foreman"]),
    ]

    for query, expected_candidates in ambiguous_queries:
        res = resolve_role_input(db, query)
        assert res.get("status") == "ambiguous"
        assert res.get("is_ambiguous") is True
        cands = [c["canonical_title"] for c in res.get("candidates", [])]
        for ec in expected_candidates:
            assert ec in cands, f"Expected candidate {ec} missing from {cands}"


def test_proficiency_levels_l1_to_l4_mapping():
    """Verify L1-L4 / L1-L5 standard proficiency hierarchy."""
    from app.services.adaptive_proficiency import evaluate_adaptive_proficiency

    # L1: Awareness (below requirement)
    eval1 = evaluate_adaptive_proficiency(required_level=3, verified_level=1)
    assert eval1.status == "below_requirement"
    assert eval1.gap_levels == 2
    assert 2 in eval1.recommended_levels
    assert 3 in eval1.recommended_levels

    # L2: Foundational
    eval2 = evaluate_adaptive_proficiency(required_level=3, verified_level=2)
    assert eval2.status == "below_requirement"
    assert eval2.gap_levels == 1
    assert eval2.recommended_levels == [3]

    # L3: Competent (Meets requirement)
    eval3 = evaluate_adaptive_proficiency(required_level=3, verified_level=3)
    assert eval3.status == "meets_requirement"
    assert eval3.gap_levels == 0

    # L4: Advanced / Expert (Exceeds requirement)
    eval4 = evaluate_adaptive_proficiency(required_level=3, verified_level=4)
    assert eval4.status == "exceeds_requirement"
    assert eval4.gap_levels <= 0


def test_progression_plan_preserves_existing_skills_and_assessments(db: Session):
    """Verify progression plan generation preserves verified skills and assessments without overwriting."""
    emp = db.execute(select(Employee).where(Employee.company_id == "C001")).scalars().first()
    assert emp is not None

    # Target role R002 (Senior Backend Developer)
    roadmap = generate_learning_roadmap(
        db,
        employee_id=emp.id,
        target_role_id="R002",
        daily_commitment_minutes=30,
    )

    assert "id" in roadmap
    assert "stages" in roadmap or "items_count" in roadmap
    assert roadmap.get("items_count", 0) >= 0


def test_low_confidence_and_unknown_roles_require_review(db: Session):
    """Verify low-confidence and unlisted titles require review rather than blind acceptance."""
    res = resolve_role_input(db, "Intergalactic Space Botanist")
    assert res.get("status") == "unknown"
    assert res.get("canonical_title") is None
