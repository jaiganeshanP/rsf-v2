"""Vertical Proficiency Mapping Engine.

Maps skill proficiency levels vertically from L1 (Junior / Awareness) to Senior / Executive levels:
- L1 (Awareness / Entry - Junior baseline): Guided execution under close supervision.
- L2 (Foundational / Junior to Associate): Routine task execution with standard operating procedures (SOPs).
- L3 (Competent / Mid-Level): Full independent and autonomous execution of day-to-day responsibilities.
- L4 (Advanced / Senior / Specialist): Complex edge cases, workflow optimization, mentoring junior staff.
- L5 (Expert / Principal / Strategic Authority): Defines organizational standards, enterprise architecture, and strategic vision.
"""

from __future__ import annotations

import re
from typing import Any
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.services.validator import PROFICIENCY_SCALE, resolve_proficiency

# ---------------------------------------------------------------------------
# 1. VERTICAL SENIORITY DEFINITION
# ---------------------------------------------------------------------------

SENIORITY_LADDER: list[dict[str, Any]] = [
    {
        "code": "FRESHER",
        "rank": 1,
        "name": "Fresher",
        "typical_experience_years": "0-1",
        "expected_proficiency": 1,
        "proficiency_range": (1, 2),
        "pathway": "entry",
        "description": "Entry-level professional or graduate learning baseline concepts and tools.",
    },
    {
        "code": "JUNIOR",
        "rank": 2,
        "name": "Junior",
        "typical_experience_years": "1-3",
        "expected_proficiency": 2,
        "proficiency_range": (1, 3),
        "pathway": "individual_contributor",
        "description": "Junior professional performing guided routine tasks under established SOPs.",
    },
    {
        "code": "MID",
        "rank": 3,
        "name": "Mid-level",
        "typical_experience_years": "3-6",
        "expected_proficiency": 3,
        "proficiency_range": (2, 4),
        "pathway": "individual_contributor",
        "description": "Autonomous professional delivering varied, non-routine tasks independently.",
    },
    {
        "code": "SENIOR",
        "rank": 4,
        "name": "Senior",
        "typical_experience_years": "6-10",
        "expected_proficiency": 4,
        "proficiency_range": (3, 5),
        "pathway": "individual_contributor",
        "description": "Senior specialist handling system complexity, optimizing pipelines, and mentoring junior peers.",
    },
    {
        "code": "LEAD",
        "rank": 5,
        "name": "Lead",
        "typical_experience_years": "8-12",
        "expected_proficiency": 4,
        "proficiency_range": (4, 5),
        "pathway": "leadership",
        "description": "Technical or team lead guiding architectural execution and team delivery.",
    },
    {
        "code": "STAFF",
        "rank": 6,
        "name": "Staff",
        "typical_experience_years": "10-14",
        "expected_proficiency": 5,
        "proficiency_range": (4, 5),
        "pathway": "leadership",
        "description": "Staff engineer or specialist driving multi-team technical strategy.",
    },
    {
        "code": "PRINCIPAL",
        "rank": 7,
        "name": "Principal",
        "typical_experience_years": "12-16+",
        "expected_proficiency": 5,
        "proficiency_range": (4, 5),
        "pathway": "leadership",
        "description": "Principal authority defining enterprise technical standards and innovation.",
    },
    {
        "code": "EXECUTIVE",
        "rank": 8,
        "name": "Executive",
        "typical_experience_years": "15+",
        "expected_proficiency": 5,
        "proficiency_range": (4, 5),
        "pathway": "executive",
        "description": "Executive authority setting corporate strategy, governance, and business alignment.",
    },
]

# ---------------------------------------------------------------------------
# 2. VERTICAL PROFICIENCY SPECIFICATION (L1 through L5)
# ---------------------------------------------------------------------------

VERTICAL_PROFICIENCY_MATRIX: dict[int, dict[str, Any]] = {
    1: {
        "level": 1,
        "name": "Awareness",
        "tagline": "Basic Conceptual Knowledge (Junior Entry)",
        "seniority_tier": "Junior / Entry / Fresher",
        "aligned_seniority_codes": ["FRESHER", "JUNIOR"],
        "autonomy_scope": "Guided / Supervised Execution",
        "description": (
            "Knows definitions, fundamental syntax, principles, and purpose. "
            "Executes routine, well-defined tasks under direct supervisor guidance and standard checklists."
        ),
        "behavioral_indicators": [
            "Understands basic domain terminology and technical vocabulary",
            "Follows step-by-step instructions and standard checklists reliably",
            "Identifies when tasks exceed scope and proactively asks for guidance",
            "Applies core tool features with supervisor oversight",
        ],
        "complexity_scope": "Well-defined, isolated single-component tasks with deterministic outcomes.",
        "mentorship_role": "Receives continuous direct guidance and feedback from seniors.",
        "verification_method": "Knowledge assessment, guided work sample, or peer observation.",
    },
    2: {
        "level": 2,
        "name": "Foundational",
        "tagline": "Working Operational Knowledge (Developing Junior)",
        "seniority_tier": "Junior / Associate",
        "aligned_seniority_codes": ["JUNIOR", "MID"],
        "autonomy_scope": "Routine Independence under Standard SOPs",
        "description": (
            "Performs standard operational tasks independently using standard operating procedures (SOPs). "
            "Conducts basic troubleshooting and recognizes non-routine exceptions requiring escalation."
        ),
        "behavioral_indicators": [
            "Executes standard operational workflows without constant step-by-step supervision",
            "Applies standard debugging or problem-solving routines for common issues",
            "Interprets technical documentation and specifications accurately",
            "Collaborates effectively within immediate project team",
        ],
        "complexity_scope": "Standard multi-step tasks within established patterns and existing architectures.",
        "mentorship_role": "Receives milestone reviews; participates in team knowledge sharing.",
        "verification_method": "Practical demonstration, code/deliverable review, or work sample.",
    },
    3: {
        "level": 3,
        "name": "Competent",
        "tagline": "Full Applied Mastery (Mid-Level Standard)",
        "seniority_tier": "Mid-Level Professional",
        "aligned_seniority_codes": ["MID", "SENIOR"],
        "autonomy_scope": "Fully Autonomous Day-to-Day Delivery",
        "description": (
            "Thorough end-to-end task execution. Adapts established methods to non-standard scenarios, "
            "conducts root cause diagnostics autonomously, and delivers reliable production-grade outcomes."
        ),
        "behavioral_indicators": [
            "Delivers complex features or functional deliverables independently from start to finish",
            "Diagnoses non-trivial issues and formulates robust corrective solutions",
            "Balances trade-offs between speed, quality, and maintainability",
            "Contributes to standard operating procedures and documentation updates",
        ],
        "complexity_scope": "Varied, non-routine challenges requiring adaptation of standard frameworks.",
        "mentorship_role": "Autonomous contributor; occasionally assists entry-level peers.",
        "verification_method": "End-to-end project review, production evidence, or formal technical assessment.",
    },
    4: {
        "level": 4,
        "name": "Advanced",
        "tagline": "Deep Technical & Design Mastery (Senior Specialist)",
        "seniority_tier": "Senior / Lead Specialist",
        "aligned_seniority_codes": ["SENIOR", "LEAD", "STAFF"],
        "autonomy_scope": "Technical Leadership & System Design",
        "description": (
            "Handles multi-system complexity, designs scalable architectures, optimizes performance pipelines, "
            "mentors junior colleagues (L1–L3), and resolves critical incidents autonomously."
        ),
        "behavioral_indicators": [
            "Architects modular, scalable, and resilient technical solutions",
            "Conducts rigorous design reviews and establishes engineering/domain best practices",
            "Guides and mentors junior engineers (L1/L2) through systematic skill development",
            "Anticipates edge cases, system bottlenecks, and security/compliance vulnerabilities",
        ],
        "complexity_scope": "High ambiguity, cross-functional dependencies, and mission-critical edge cases.",
        "mentorship_role": "Active mentor and technical reviewer for junior and mid-level colleagues.",
        "verification_method": "Architecture review, system optimization case study, or SME panel evaluation.",
    },
    5: {
        "level": 5,
        "name": "Expert",
        "tagline": "Authoritative Strategic Expert (Principal / Executive)",
        "seniority_tier": "Principal / Staff / Executive",
        "aligned_seniority_codes": ["STAFF", "PRINCIPAL", "EXECUTIVE"],
        "autonomy_scope": "Enterprise Strategy & Domain Authority",
        "description": (
            "Defines organizational standards, evaluates emerging paradigms, drives architectural vision, "
            "and provides ultimate technical authority across multiple business domains."
        ),
        "behavioral_indicators": [
            "Formulates multi-year organizational technology or capability roadmaps",
            "Authoritative voice in cross-enterprise governance, regulatory compliance, and architectural standards",
            "Pioneers adoption of next-generation tools, frameworks, and methodologies",
            "Solves unprecedented organizational or systemic crises with cross-cutting impact",
        ],
        "complexity_scope": "Enterprise-wide, cross-domain, industry-shaping, and novel paradigm development.",
        "mentorship_role": "Executive sponsor, principal advisor, and industry thought leader.",
        "verification_method": "Published enterprise standards, patent/whitepaper, or executive board review.",
    },
}


# ---------------------------------------------------------------------------
# 3. VERTICAL CALIBRATION LOGIC
# ---------------------------------------------------------------------------

def calibrate_vertical_proficiency(
    base_proficiency: int | str,
    *,
    seniority: str | None = None,
    experience_level: str | None = None,
    skill_category: str | None = None,
    is_tool: bool = False,
) -> tuple[str, int]:
    """Map proficiency vertically from Junior (L1/L2) to senior levels (L4/L5).
    
    Vertical Rules:
    - Fresher / Entry Level: Base proficiency is calibrated strictly within L1 (Awareness) to L2 (Foundational).
      Tool/supporting skills map to L1; core skills map to max L2.
    - Junior: Mapped to L1 (Awareness) or L2 (Foundational), up to L3 for primary core specialization.
    - Mid-Level: Mapped to L3 (Competent), with baseline starting at L2 for secondary skills and L3 for core.
    - Senior: Mapped to L4 (Advanced), with minimum floor of L3 and up to L4/L5 for primary strengths.
    - Lead / Staff / Principal / Executive: Mapped to L4 or L5 (Expert).
    """
    _, prof = resolve_proficiency(base_proficiency)
    cat_lower = (skill_category or "").lower()
    tool_check = is_tool or any(k in cat_lower for k in ("tool", "platform", "software", "utility", "system"))

    # Resolve experience level and seniority string
    exp_lower = (experience_level or "").strip().lower()
    sen_lower = (seniority or "").strip().lower()

    if exp_lower == "fresher" or any(k in sen_lower for k in ("fresher", "intern", "trainee", "entry")):
        if tool_check or prof <= 2:
            prof = 1
        elif prof >= 4:
            prof = 2
        else:
            prof = max(1, min(2, prof))
        return resolve_proficiency(prof)

    if any(k in sen_lower for k in ("junior", "jr")):
        # Junior level: L1 (Awareness) or L2 (Foundational)
        if tool_check or prof <= 2:
            prof = 1
        else:
            prof = 2
        return resolve_proficiency(prof)

    if any(k in sen_lower for k in ("mid", "intermediate", "professional")):
        # Mid-Level: L3 (Competent) standard
        if tool_check and prof <= 2:
            prof = 2
        else:
            prof = max(2, min(4, max(3, prof)))
        return resolve_proficiency(prof)

    if any(k in sen_lower for k in ("senior", "sr")):
        # Senior level: L4 (Advanced) standard
        prof = max(3, min(5, max(4, prof)))
        return resolve_proficiency(prof)

    if any(k in sen_lower for k in ("lead", "staff", "principal", "architect", "director", "executive", "head")):
        # Lead / Principal / Executive: L4 to L5 (Expert)
        prof = max(4, min(5, prof + 1 if prof >= 3 else 4))
        return resolve_proficiency(prof)

    # Default fallback: clamp between 2 and 5
    prof = max(2, min(5, prof))
    return resolve_proficiency(prof)


def get_vertical_proficiency_ladder() -> list[dict[str, Any]]:
    """Return the complete 5-level vertical proficiency progression matrix."""
    ladder = []
    for level_num in range(1, 6):
        info = VERTICAL_PROFICIENCY_MATRIX[level_num]
        ladder.append({
            "level": info["level"],
            "name": info["name"],
            "tagline": info["tagline"],
            "seniority_tier": info["seniority_tier"],
            "aligned_seniority_codes": info["aligned_seniority_codes"],
            "autonomy_scope": info["autonomy_scope"],
            "description": info["description"],
            "behavioral_indicators": info["behavioral_indicators"],
            "complexity_scope": info["complexity_scope"],
            "mentorship_role": info["mentorship_role"],
            "verification_method": info["verification_method"],
        })
    return ladder


def build_role_vertical_progression(
    role_name: str,
    skills: list[dict[str, Any]] | None = None,
    db: Session | None = None,
) -> dict[str, Any]:
    """Build the vertical progression ladder for a role across Junior, Mid, Senior, and Lead levels.
    
    Shows how each skill's expected proficiency scales vertically from L1 (Junior) up to Senior/Lead levels.
    """
    clean_role = role_name.strip()
    skill_list = list(skills or [])

    # If skills not supplied, look up canonical mappings or curated competencies
    if not skill_list and db:
        from app.models import JobRole, RoleSkillMapping, Skill
        job_role = db.execute(
            select(JobRole).where(func.lower(JobRole.job_title) == clean_role.lower())
        ).scalars().first()
        if job_role:
            mappings = db.execute(
                select(RoleSkillMapping, Skill)
                .join(Skill, Skill.id == RoleSkillMapping.skill_id)
                .where(RoleSkillMapping.role_id == job_role.id, RoleSkillMapping.lifecycle_status == "Active")
            ).all()
            for m, s in mappings:
                skill_list.append({
                    "skill_id": s.id,
                    "skill_name": s.name,
                    "skill_category": s.category,
                    "base_proficiency": m.required_level,
                })

    vertical_tiers = [
        {"seniority": "Junior", "level_code": "JUNIOR", "target_proficiency_floor": 1, "target_proficiency_ceiling": 2},
        {"seniority": "Mid-level", "level_code": "MID", "target_proficiency_floor": 3, "target_proficiency_ceiling": 3},
        {"seniority": "Senior", "level_code": "SENIOR", "target_proficiency_floor": 4, "target_proficiency_ceiling": 4},
        {"seniority": "Lead / Principal", "level_code": "LEAD", "target_proficiency_floor": 4, "target_proficiency_ceiling": 5},
    ]

    progression_by_tier = []
    for tier in vertical_tiers:
        tier_skills = []
        for s in skill_list:
            base_p = int(s.get("base_proficiency") or s.get("required_proficiency") or 3)
            s_cat = str(s.get("skill_category") or "")
            lvl_label, lvl_num = calibrate_vertical_proficiency(
                base_p,
                seniority=tier["seniority"],
                skill_category=s_cat,
            )
            spec_matrix = VERTICAL_PROFICIENCY_MATRIX.get(lvl_num, {})
            tier_skills.append({
                "skill_name": s.get("skill_name"),
                "skill_category": s_cat,
                "required_proficiency": lvl_num,
                "required_level": lvl_label,
                "autonomy_scope": spec_matrix.get("autonomy_scope", ""),
                "expected_capability": spec_matrix.get("description", ""),
            })
        progression_by_tier.append({
            "seniority": tier["seniority"],
            "level_code": tier["level_code"],
            "typical_proficiency_range": f"L{tier['target_proficiency_floor']}–L{tier['target_proficiency_ceiling']}",
            "skills": tier_skills,
        })

    return {
        "role_name": clean_role,
        "vertical_progression_ladder": progression_by_tier,
        "level_specifications": get_vertical_proficiency_ladder(),
    }


def build_skill_vertical_progression(
    skill_name_or_id: str,
    db: Session | None = None,
) -> dict[str, Any]:
    """Retrieve full vertical L1–L5 competency breakdown for a skill."""
    from app.services.curated_competencies import CURATED_SKILL_COMPETENCIES
    from app.services.validator import normalize_skill_name

    norm = normalize_skill_name(skill_name_or_id).lower()
    matched_data = None
    skill_id = None
    skill_name = skill_name_or_id

    # 1. Search curated competencies by ID or Name
    for sid, sdata in CURATED_SKILL_COMPETENCIES.items():
        if sid.lower() == norm or sdata.get("name", "").lower() == norm:
            matched_data = sdata
            skill_id = sid
            skill_name = sdata.get("name", skill_name_or_id)
            break

    # 2. Search database if available
    if not matched_data and db:
        from app.models import Skill, SkillLevelCompetency
        skill_rec = db.execute(
            select(Skill).where(
                or_(func.lower(Skill.id) == norm, func.lower(Skill.name) == norm)
            )
        ).scalar_one_or_none()
        if skill_rec:
            skill_id = skill_rec.id
            skill_name = skill_rec.name
            comps = db.execute(
                select(SkillLevelCompetency).where(SkillLevelCompetency.skill_id == skill_rec.id)
            ).scalars().all()
            if comps:
                matched_data = {
                    "id": skill_rec.id,
                    "name": skill_rec.name,
                    "category": skill_rec.category,
                    "definition": skill_rec.definition,
                    "levels": {
                        c.level: {
                            "learning_outcomes": c.learning_outcomes or [],
                            "concepts_and_subskills": c.concepts_and_subskills or [],
                            "practical_exercises": c.practical_exercises or [],
                            "assessment_criteria": c.assessment_criteria or [],
                            "evidence_of_proficiency": c.evidence_of_proficiency or "",
                        }
                        for c in comps
                    },
                }

    levels_output = []
    for lvl in range(1, 6):
        matrix_spec = VERTICAL_PROFICIENCY_MATRIX[lvl]
        lvl_data = (matched_data.get("levels", {}) if matched_data else {}).get(lvl, {})
        levels_output.append({
            "level": lvl,
            "level_name": matrix_spec["name"],
            "seniority_tier": matrix_spec["seniority_tier"],
            "autonomy_scope": matrix_spec["autonomy_scope"],
            "general_behavioral_descriptor": matrix_spec["description"],
            "skill_specific_outcomes": lvl_data.get("learning_outcomes", []),
            "concepts_and_subskills": lvl_data.get("concepts_and_subskills", []),
            "practical_exercises": lvl_data.get("practical_exercises", []),
            "assessment_criteria": lvl_data.get("assessment_criteria", []),
            "evidence_required": lvl_data.get("evidence_of_proficiency") or matrix_spec["verification_method"],
        })

    return {
        "skill_id": skill_id,
        "skill_name": skill_name,
        "category": matched_data.get("category") if matched_data else "Technical Methods",
        "definition": matched_data.get("definition") if matched_data else f"Competency in {skill_name}.",
        "vertical_levels": levels_output,
    }
