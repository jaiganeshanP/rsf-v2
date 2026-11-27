"""Tests for Smart Role Abbreviation & Canonical Title Resolution.

Scenarios verified:
1. CFO canonical expansion (Chief Financial Officer, CAN-FIN-CFO, Finance & Accounting, Executive).
2. PM multiple-choice clarification (Project Manager, Product Manager, Program Manager).
3. Auditor specialization selection (Internal, External, Financial, IT Auditor).
4. Case-insensitive matching (cfo, CFO, c.f.o., pm, PM, auditor).
5. Typographical variations (cf0, chief finacial officer, proj manager, it audtor).
6. Correct domain and seniority (never defaulting CFO to Mid-level or Enterprise Operations).
7. Canonical title consistency in UI data and CSV/JSON exports.
8. Prevention of generic temporary framework generation before resolution of ambiguous abbreviations.
"""
from __future__ import annotations

import csv
import io
import pytest
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.canonical_role_engine import (
    ensure_canonical_abbreviations_seeded,
    resolve_role_input,
)
from app.services.framework_generator import (
    export_framework_csv,
    generate_role_framework,
)
from app.services.kb_retrieval import search_roles_expanded


@pytest.fixture(scope="module")
def db_session():
    db = SessionLocal()
    ensure_canonical_abbreviations_seeded(db)
    try:
        yield db
    finally:
        db.close()


def test_cfo_canonical_expansion(db_session: Session):
    """Scenario 1: CFO expands to Chief Financial Officer, CAN-FIN-CFO, Finance & Accounting, Executive."""
    result = resolve_role_input(db_session, "CFO")
    assert result["status"] in ("unambiguous", "exact")
    assert result["is_ambiguous"] is False
    assert result["canonical_title"] == "Chief Financial Officer"
    assert result["canonical_role_id"] == "CAN-FIN-CFO"
    assert result["domain"] == "Finance & Accounting"
    assert result["industry"] == "Banking & Financial Services"
    assert result["seniority"] == "Executive"
    assert result["pathway_type"] == "executive"
    assert "CFO" in result["display_title"]


def test_pm_multiple_choice_clarification(db_session: Session):
    """Scenario 2: PM triggers multiple-choice clarification with 3 distinct candidates."""
    result = resolve_role_input(db_session, "PM")
    assert result["status"] == "ambiguous"
    assert result["is_ambiguous"] is True
    assert result["question"] == "Which role did you mean?"
    candidates = result["candidates"]
    assert len(candidates) == 3

    titles = {c["canonical_title"] for c in candidates}
    ids = {c["canonical_role_id"] for c in candidates}

    assert "Project Manager" in titles
    assert "Product Manager" in titles
    assert "Program Manager" in titles

    assert "CAN-PM-PROJ" in ids
    assert "CAN-PM-PROD" in ids
    assert "CAN-PM-PROG" in ids


def test_auditor_specialization_selection(db_session: Session):
    """Scenario 3: Auditor triggers specialization selection across 4 candidate roles."""
    result = resolve_role_input(db_session, "Auditor")
    assert result["status"] == "ambiguous"
    assert result["is_ambiguous"] is True
    assert result["question"] == "Which role did you mean?"
    candidates = result["candidates"]
    assert len(candidates) == 4

    titles = {c["canonical_title"] for c in candidates}
    assert "Internal Auditor" in titles
    assert "External Auditor" in titles
    assert "Financial Auditor" in titles
    assert "IT Auditor" in titles

    # Specifying IT Auditor directly resolves unambiguously
    it_aud = resolve_role_input(db_session, "IT Auditor")
    assert it_aud["status"] in ("unambiguous", "exact")
    assert it_aud["is_ambiguous"] is False
    assert it_aud["canonical_title"] == "IT Auditor"
    assert it_aud["canonical_role_id"] == "CAN-AUD-IT"


def test_case_insensitive_matching(db_session: Session):
    """Scenario 4: Case-insensitive matching across dot-separated, lower, and upper variants."""
    for variant in ["cfo", "CFO", "c.f.o.", "C.F.O.", "  cfo  "]:
        res = resolve_role_input(db_session, variant)
        assert res["canonical_role_id"] == "CAN-FIN-CFO", f"Failed for {variant}"
        assert res["canonical_title"] == "Chief Financial Officer"

    for variant in ["pm", "PM", "Pm", "p.m.", "  pm  "]:
        res = resolve_role_input(db_session, variant)
        assert res["is_ambiguous"] is True, f"Failed for {variant}"
        assert len(res["candidates"]) == 3

    for variant in ["auditor", "AUDITOR", "Auditor"]:
        res = resolve_role_input(db_session, variant)
        assert res["is_ambiguous"] is True, f"Failed for {variant}"
        assert len(res["candidates"]) == 4


def test_typographical_variations(db_session: Session):
    """Scenario 5: Common typographical mistakes resolve to the intended canonical roles."""
    # cf0 -> CFO
    res_cf0 = resolve_role_input(db_session, "cf0")
    assert res_cf0["canonical_role_id"] == "CAN-FIN-CFO"
    assert res_cf0["canonical_title"] == "Chief Financial Officer"

    # chief finacial officer -> CFO
    res_typo = resolve_role_input(db_session, "chief finacial officer")
    assert res_typo["canonical_role_id"] == "CAN-FIN-CFO"
    assert res_typo["canonical_title"] == "Chief Financial Officer"

    # proj manager -> Project Manager
    res_pm = resolve_role_input(db_session, "proj manager")
    assert res_pm["canonical_role_id"] == resolve_role_input(db_session,"Project Manager")["canonical_role_id"]
    assert res_pm["canonical_title"] == "Project Manager"

    # it audtor -> IT Auditor
    res_aud = resolve_role_input(db_session, "it audtor")
    assert res_aud["canonical_role_id"] == "CAN-AUD-IT"
    assert res_aud["canonical_title"] == "IT Auditor"


def test_correct_domain_and_seniority(db_session: Session):
    """Scenario 6: Enforce correct domain and executive seniority without defaulting to Mid-level or generic Ops."""
    fw = generate_role_framework(db_session, job_role="CFO")
    assert fw["status"] == "ok"
    summary = fw["role_summary"]
    assert summary is not None

    # Must be Finance & Accounting, not generic Enterprise Operations
    assert summary["domain"] == "Finance & Accounting"
    assert summary["industry"] == "Banking & Financial Services"

    # Must be Executive seniority, NOT Mid-Level
    assert summary["seniority"] == "Executive"
    assert summary["canonical_role_id"] == "CAN-FIN-CFO"
    assert summary["role_name"] == "Chief Financial Officer"
    assert summary["original_query"] == "CFO"


def test_canonical_title_consistency_in_ui_and_exports(db_session: Session):
    """Scenario 7: Ensure canonical title is consistent across UI payload and CSV export."""
    fw = generate_role_framework(db_session, job_role="CFO")
    assert fw["status"] == "ok"
    assert fw["role_summary"]["role_name"] == "Chief Financial Officer"
    assert fw["role_summary"]["display_title"] == "Chief Financial Officer (CFO)"

    # Check rows in framework
    for row in fw["framework"]:
        assert row["role_name"] == "Chief Financial Officer"
        assert row["canonical_role_id"] == "CAN-FIN-CFO"

    # Check CSV export
    csv_content = export_framework_csv(fw)
    reader = csv.reader(io.StringIO(csv_content))
    rows = list(reader)
    header = rows[0]
    role_name_col_idx = header.index("Role Name")

    data_rows = rows[1:]
    assert len(data_rows) > 0
    for r in data_rows:
        # Every CSV data row must have canonical full role name
        assert r[role_name_col_idx] == "Chief Financial Officer"


def test_no_generic_temporary_framework_before_resolution(db_session: Session):
    """Scenario 8: Prevent generating temporary framework from unresolved ambiguous abbreviations."""
    # 1. Unresolved PM search -> must return clarification_needed, NEVER ok
    fw_pm = generate_role_framework(db_session, job_role="PM")
    assert fw_pm["status"] == "clarification_needed"
    assert fw_pm["framework_pixel_id"] is None
    assert len(fw_pm["framework"]) == 0
    assert fw_pm["clarification"] is not None
    assert fw_pm["clarification"]["type"] == "ambiguous_role"
    assert len(fw_pm["clarification"]["candidates"]) == 3

    # 2. Unresolved Auditor search -> must return clarification_needed
    fw_aud = generate_role_framework(db_session, job_role="Auditor")
    assert fw_aud["status"] == "clarification_needed"
    assert fw_aud["framework_pixel_id"] is None
    assert len(fw_aud["framework"]) == 0
    assert fw_aud["clarification"] is not None
    assert len(fw_aud["clarification"]["candidates"]) == 4

    # 3. Explicit canonical_role_id bypasses ambiguity and generates cleanly
    fw_resolved_proj = generate_role_framework(
        db_session,
        job_role="PM",
        canonical_role_id="CAN-PM-PROJ",
    )
    assert fw_resolved_proj["status"] == "ok"
    assert fw_resolved_proj["framework_pixel_id"] is not None
    assert fw_resolved_proj["role_summary"]["role_name"] == "Project Manager"
    assert fw_resolved_proj["role_summary"]["canonical_role_id"] == "CAN-PM-PROJ"


def test_expanded_search_returns_clarification_and_resolution(db_session: Session):
    """Test search_roles_expanded endpoint integration."""
    # 1. Ambiguous search for 'PM'
    res_pm = search_roles_expanded(db_session, "PM")
    assert res_pm["clarification"] is not None
    assert res_pm["clarification"]["type"] == "ambiguous_role"
    assert len(res_pm["clarification"]["candidates"]) == 3
    # Top results should include the ambiguity candidates
    top_titles = [r["role_name"] for r in res_pm["results"][:3]]
    assert "Project Manager" in top_titles or "Product Manager" in top_titles

    # 2. Unambiguous search for 'CFO'
    res_cfo = search_roles_expanded(db_session, "CFO")
    assert res_cfo["resolution"] is not None
    assert res_cfo["resolution"]["canonical_title"] == "Chief Financial Officer"
    assert res_cfo["results"][0]["role_name"] == "Chief Financial Officer"
    assert res_cfo["results"][0]["canonical_role_id"] == "CAN-FIN-CFO"
    assert res_cfo["results"][0]["source"] == "canonical_taxonomy"


def test_p0_1_software_developer_resolves_to_can_eng_sde(db_session: Session):
    """P0.1 verification: 'Software Developer' query resolves unambiguously to CAN-ENG-SDE."""
    # 1. Direct role resolution
    resolved = resolve_role_input(db_session, "Software Developer")
    assert resolved["status"] in ("unambiguous", "exact")
    assert resolved["is_ambiguous"] is False
    assert resolved["canonical_role_id"] == "CAN-ENG-SDE"
    assert resolved["canonical_title"] == "Software Development Engineer"

    # 2. Expanded search integration
    search_res = search_roles_expanded(db_session, "Software Developer")
    assert search_res["resolution"] is not None
    assert search_res["resolution"]["canonical_role_id"] == "CAN-ENG-SDE"
    assert search_res["results"][0]["canonical_role_id"] == "CAN-ENG-SDE"
    assert search_res["results"][0]["role_name"] == "Software Development Engineer"

