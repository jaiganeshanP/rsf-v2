"""Universal Title Disentangler and Designation Recognition Service.

Disentangles job titles into independent, non-overlapping classification dimensions:
- Original Title
- Normalized Title
- Canonical Occupation ID
- Recognized Designation
- Seniority Level (Entry, Junior, Mid-level, Senior, Lead, Executive)
- Organizational Grade (Level I/II/III, Grade A/B/C, Band 1/2/3)
- Management Level (None / IC, Supervisor, Manager, Executive)
- Required Experience Years Band
- Confidence Score & Provenance

Strict Governance Rules:
- Words like 'Associate', 'Officer', 'Consultant', or 'Manager' MUST NEVER solely dictate seniority.
  E.g. Medical Officer is a licensed physician (Mid/Senior Professional), not an entry clerk.
  Associate Director is Executive/Senior Management, while Retail Associate is Entry level.
- Multi-word phrases and grade bands are recognized deterministically.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import select, or_, func
from sqlalchemy.orm import Session

from app.services.role_taxonomy_store import load_role_taxonomy

from app.models import (
    CanonicalOccupation,
    OccupationIndustryCrosswalk,
    OccupationalIndustry,
    OccupationalSector,
    UniversalTitlePattern,
    ContextualAbbreviationMatrix,
)


@dataclass
class DisentangledTitle:
    original_title: str
    clean_role_title: str
    canonical_occupation_id: str | None
    canonical_title: str | None
    designation: str | None
    seniority: str
    organizational_grade: str | None
    management_level: str
    experience_min_years: int
    experience_max_years: int
    confidence_score: float
    dimensions: dict[str, Any] = field(default_factory=dict)
    match_explanation: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "original_title": self.original_title,
            "clean_role_title": self.clean_role_title,
            "canonical_occupation_id": self.canonical_occupation_id,
            "canonical_title": self.canonical_title,
            "designation": self.designation,
            "seniority": self.seniority,
            "organizational_grade": self.organizational_grade,
            "management_level": self.management_level,
            "experience_range": {
                "min_years": self.experience_min_years,
                "max_years": self.experience_max_years,
            },
            "confidence_score": self.confidence_score,
            "dimensions": self.dimensions,
            "match_explanation": self.match_explanation,
        }


# ---------------------------------------------------------------------------
# DESIGNATION & GRADE EXTRACTION PATTERNS
# ---------------------------------------------------------------------------

GRADE_PATTERNS = [
    (r"\b(?:grade|grd)[\s.:-]*([a-zA-Z0-9]+)\b", "Grade {}"),
    (r"\b(?:band)[\s.:-]*([a-zA-Z0-9]+)\b", "Band {}"),
    (r"\b(?:level|lvl)[\s.:-]*([ivxIVX]+|[0-9]+)\b", "Level {}"),
    (r"\b(l[0-9]+)\b", "{}"),
    (r"\b(e[0-9]+)\b", "Executive Grade {}"),
]

# Standard Seniority Indicators that do NOT depend on occupational role
EXPLICIT_SENIORITY_PREFIXES = [
    (r"^(?:principal|staff|lead|chief)\b", "Lead", 8, 15),
    (r"^(?:sr\.?|snr\.?|senior)\b", "Senior", 5, 10),
    (r"^(?:jr\.?|jnr\.?|junior)\b", "Junior", 1, 3),
    (r"^(?:fresher|trainee|intern|graduate|entry[-\s]level)\b", "Entry", 0, 1),
    (r"^(?:associate|assistant|asst\.?)\s+(?:vice\s+president|vp|director|partner)\b", "Executive", 12, 20),
    (r"^(?:vice\s+president|vp|svp|evp|avp)\b", "Executive", 12, 22),
    (r"^(?:general\s+manager|gm|agm|dgm)\b", "Senior Management", 10, 18),
    (r"^(?:deputy\s+manager|dm)\b", "Middle Management", 5, 8),
    (r"^(?:assistant\s+manager|am)\b", "Middle Management", 3, 6),
]

def disentangle_job_title(
    title: str,
    *,
    context_industry: str | None = None,
    context_department: str | None = None,
    db: Session | None = None,
) -> DisentangledTitle:
    """Disentangle a raw job title into its independent classification dimensions."""
    raw = (title or "").strip()
    if not raw:
        return DisentangledTitle(
            original_title="",
            clean_role_title="",
            canonical_occupation_id=None,
            canonical_title=None,
            designation=None,
            seniority="Mid-level",
            organizational_grade=None,
            management_level="Individual Contributor",
            experience_min_years=2,
            experience_max_years=5,
            confidence_score=0.0,
            dimensions={},
            match_explanation={"error": "Empty title provided"},
        )

    # 1. Extract and separate Organizational Grade / Band
    working = raw
    found_grade = None
    for pattern, tmpl in GRADE_PATTERNS:
        m = re.search(pattern, working, re.IGNORECASE)
        if m:
            val = m.group(1).upper()
            found_grade = tmpl.format(val)
            working = re.sub(pattern, "", working, flags=re.IGNORECASE).strip()
            break

    # Strip bracket prefixes like [Bến Tre], [Remote], (Grade 8)
    working = re.sub(r"\[.*?\]|\(.*?\)", "", working).strip()
    working = re.sub(r"\s*[-–—/|:,]\s*$", "", working).strip()
    working = re.sub(r"\s+", " ", working)

    working_lower = working.lower()

    # 2. Check for Context-Specific Canonical Roles (e.g., Medical Officer, Bank Officer, Sales Associate)
    seniority = "Mid-level"
    management = "Individual Contributor"
    exp_min = 2
    exp_max = 5
    designation = None
    confidence = 0.85
    explanation = {"steps": ["Normalized raw string and stripped grade markers"]}

    matched_occ_specific = False
    taxonomy = load_role_taxonomy()
    profiles = taxonomy["contextual_title_profiles"]
    for occ_key in sorted(profiles, key=len, reverse=True):
        if re.search(rf"\b{re.escape(occ_key)}\b", working_lower):
            profile = profiles[occ_key]
            seniority = profile["seniority"]
            management = profile["management_level"]
            exp_min = profile["experience_min_years"]
            exp_max = profile["experience_max_years"]
            matched_occ_specific = True
            explanation["occupational_seniority_rule"] = (
                f"Assigned '{seniority}' based on occupation-specific rule for '{occ_key}' "
                f"rather than ambiguous keyword."
            )
            break

    # 3. If no specific occupational rule applied, check explicit designation / seniority prefixes
    if not matched_occ_specific:
        for pattern, s_level, e_min, e_max in EXPLICIT_SENIORITY_PREFIXES:
            m = re.search(pattern, working, re.IGNORECASE)
            if m:
                seniority = s_level
                exp_min = e_min
                exp_max = e_max
                matched_prefix = m.group(0).strip()
                designation = matched_prefix.title()
                # Remove seniority prefix from core occupation title
                working = re.sub(pattern, "", working, flags=re.IGNORECASE).strip()
                working = re.sub(r"^(?:of|for|in|at)\s+", "", working, flags=re.IGNORECASE).strip()
                working = re.sub(r"^[-–—/|:,]\s*", "", working).strip()
                explanation["seniority_prefix"] = f"Detected designation prefix '{matched_prefix}' -> {seniority}"
                break

    clean_role = working.strip()
    if not clean_role:
        clean_role = raw

    # 4. Infer Management Scope cleanly
    if not matched_occ_specific:
        if re.search(r"\b(?:vice\s+president|vp|director|chief|c[a-z]o|partner|head\s+of)\b", clean_role, re.I):
            management = "Executive Management"
            seniority = "Executive"
            exp_min = max(exp_min, 12)
            exp_max = max(exp_max, 25)
        elif re.search(r"\b(?:manager|general\s+manager|plant\s+head)\b", clean_role, re.I):
            # Check if specialist individual contributor manager (e.g. Product Manager, Account Manager)
            if any(re.search(rf"\b{re.escape(title)}\b", clean_role, re.I)
                   for title in taxonomy["individual_contributor_manager_titles"]):
                management = "Individual Contributor"
            else:
                management = "Management"
        elif any(re.search(rf"\b{re.escape(term)}\b", clean_role, re.I)
                 for term in taxonomy["supervisory_title_terms"]):
            management = "Supervisor"

    # 5. Database Cross-Referencing against CanonicalOccupations & Contextual Abbreviations
    canon_id = None
    canon_title = None

    if db is not None:
        # Check contextual abbreviation matrix
        abbr_match = db.execute(
            select(ContextualAbbreviationMatrix, CanonicalOccupation)
            .join(CanonicalOccupation, CanonicalOccupation.id == ContextualAbbreviationMatrix.canonical_occupation_id)
            .where(func.lower(ContextualAbbreviationMatrix.abbreviation) == clean_role.lower())
        ).first()

        if abbr_match:
            matrix_entry, occ = abbr_match
            canon_id = occ.id
            canon_title = occ.standard_title
            confidence = min(0.98, matrix_entry.confidence_weight)
            explanation["abbreviation_resolution"] = {
                "abbreviation": matrix_entry.abbreviation,
                "canonical_title": occ.standard_title,
                "disambiguation_hint": matrix_entry.disambiguation_hint,
            }
        else:
            # Check canonical occupation table for exact title match
            occ_exact = db.execute(
                select(CanonicalOccupation).where(
                    or_(
                        func.lower(CanonicalOccupation.standard_title) == clean_role.lower(),
                        func.lower(CanonicalOccupation.display_title) == clean_role.lower(),
                    )
                )
            ).scalars().first()

            if occ_exact:
                canon_id = occ_exact.id
                canon_title = occ_exact.standard_title
                confidence = 0.99
                explanation["canonical_lookup"] = f"Exact match with canonical occupation '{occ_exact.standard_title}'"

    dimensions = {
        "raw_title": raw,
        "clean_title": clean_role,
        "designation": designation,
        "seniority": seniority,
        "organizational_grade": found_grade,
        "management_level": management,
        "context_industry": context_industry,
        "context_department": context_department,
    }

    return DisentangledTitle(
        original_title=raw,
        clean_role_title=clean_role,
        canonical_occupation_id=canon_id,
        canonical_title=canon_title,
        designation=designation,
        seniority=seniority,
        organizational_grade=found_grade,
        management_level=management,
        experience_min_years=exp_min,
        experience_max_years=exp_max,
        confidence_score=confidence,
        dimensions=dimensions,
        match_explanation=explanation,
    )
