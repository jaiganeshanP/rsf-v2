from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Literal

from app.services.validator import resolve_proficiency

ExperienceLevel = Literal["Fresher", "Experienced"]
SkillType = Literal["Common Foundational", "Role-Specific"]

_FRESHER_TITLE_RE = re.compile(
    r"\b(fresher|freshers|intern|internship|trainee|entry[\s-]level|graduate|jr\.?|junior)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class CommonSkillSpec:
    skill_id: str
    category: str
    skill_name: str
    definition: str
    base_proficiency: int


# Central reusable Common Foundational Skill knowledge base.
# Maintained once centrally instead of regenerating LSRW & aptitude per role.
COMMON_FOUNDATIONAL_SKILLS: tuple[CommonSkillSpec, ...] = (
    CommonSkillSpec(
        skill_id="COM-001",
        category="Communication",
        skill_name="Listening",
        definition="Comprehend verbal instructions, requirements, and stakeholder feedback accurately.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="COM-002",
        category="Communication",
        skill_name="Speaking",
        definition="Articulate ideas, progress updates, and technical or business points clearly.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="COM-003",
        category="Communication",
        skill_name="Reading",
        definition="Interpret documentation, specifications, standard operating procedures, and emails.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="COM-004",
        category="Communication",
        skill_name="Writing",
        definition="Produce clear, structured written summaries, tickets, and professional correspondence.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="APT-001",
        category="Aptitude",
        skill_name="Quantitative Aptitude",
        definition="Apply numerical reasoning, ratios, percentages, and basic arithmetic accurately.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="APT-002",
        category="Aptitude",
        skill_name="Logical Reasoning",
        definition="Deduce valid conclusions from structured rules, sequences, and constraints.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="APT-003",
        category="Aptitude",
        skill_name="Analytical Reasoning",
        definition="Break down unfamiliar problems into component parts and evaluate options systematically.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="DIG-001",
        category="Digital Literacy",
        skill_name="Computer Fundamentals",
        definition="Navigate operating systems, file hierarchies, browsers, and everyday workplace hardware.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="DIG-002",
        category="Digital Literacy",
        skill_name="MS Office / Productivity Tools",
        definition="Create documents, spreadsheets, and presentations using standard office suites.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="WPS-001",
        category="Workplace Skills",
        skill_name="Teamwork",
        definition="Collaborate constructively with peers and cross-functional team members.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="WPS-002",
        category="Workplace Skills",
        skill_name="Time Management",
        definition="Prioritize assigned tasks, estimate effort realistically, and meet deadlines.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="WPS-003",
        category="Workplace Skills",
        skill_name="Adaptability",
        definition="Respond constructively to feedback, shifting priorities, and new workflows.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="LTS-001",
        category="Learning Skills",
        skill_name="Critical Thinking",
        definition="Question assumptions, verify facts before acting, and recognize gaps in logic.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="LTS-002",
        category="Learning Skills",
        skill_name="Learning Agility",
        definition="Quickly absorb new tools, domain concepts, and feedback in entry-level environments.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="DAT-001",
        category="Data Literacy",
        skill_name="Basic Data Interpretation",
        definition="Read tables, charts, and summary metrics accurately to spot patterns and anomalies.",
        base_proficiency=1,
    ),
    CommonSkillSpec(
        skill_id="CAR-001",
        category="Career Readiness",
        skill_name="Interview Skills",
        definition="Present skills, project work, and problem-solving approach clearly during assessments.",
        base_proficiency=1,
    ),
)


def infer_experience_level(
    job_role: str,
    explicit_experience_level: str | None = None,
) -> ExperienceLevel:
    """Resolve explicit experience level or infer Fresher from entry-level titles."""
    if explicit_experience_level:
        cleaned = explicit_experience_level.strip().lower()
        if cleaned == "fresher":
            return "Fresher"
        if cleaned == "experienced":
            return "Experienced"
    if _FRESHER_TITLE_RE.search(job_role):
        return "Fresher"
    return "Experienced"


def infer_seniority(
    job_role: str,
    experience_level: ExperienceLevel,
    explicit_seniority: str | None = None,
) -> str:
    if experience_level == "Fresher":
        return "Entry / Fresher"
    if explicit_seniority and explicit_seniority.strip():
        return explicit_seniority.strip()
    lowered = job_role.lower()
    if any(k in lowered for k in ("lead", "principal", "staff", "architect", "tl")):
        return "Lead"
    if any(k in lowered for k in ("senior", "sr.", "sr ", "manager", "mgr")):
        return "Senior"
    return "Mid-Level"


def calibrate_proficiency_for_role(
    base_proficiency: int,
    *,
    experience_level: ExperienceLevel,
    seniority: str,
    skill_type: SkillType,
    skill_category: str,
    domain: str,
    role_name: str,
) -> tuple[str, int]:
    """Determine required proficiency individually per role, experience level, and seniority."""
    prof = int(base_proficiency)
    dom = domain.lower()
    role = role_name.lower()
    cat = skill_category.lower()

    if experience_level == "Fresher":
        if skill_type == "Common Foundational":
            # For Freshers, all Common Foundational skills represent the entry-level baseline:
            # Strictly L1 Foundation (guided execution under supervision, 1 / 5).
            return resolve_proficiency(1)
        else:
            # Fresher role-specific skills stay within Foundation (1)..Proficiency (2)
            # Supporting/tool skills (base <= 2 or tools category) -> L1 Foundation (guided execution under supervision)
            # Core domain practices -> L2 Proficiency (routine independence)
            is_tool = any(k in cat for k in ("tool", "platform", "software", "utility", "system"))
            if is_tool or prof <= 2:
                prof = 1
            elif prof >= 4:
                prof = 2
            else:
                prof = max(1, min(2, prof))
        return resolve_proficiency(prof)

    # Experienced professional seniority scaling
    sen = seniority.lower()
    if any(k in sen for k in ("lead", "principal", "staff")):
        prof = min(5, max(3, prof + 1))
    elif any(k in sen for k in ("senior", "sr")):
        prof = min(5, max(3, prof + (1 if prof < 4 else 0)))
    elif any(k in sen for k in ("junior", "jr")):
        prof = max(2, min(3, prof))
    else:
        prof = max(2, min(5, prof))
    return resolve_proficiency(prof)


_EXPERIENCED_COMMON_IDS = frozenset({
    "COM-001", "COM-002", "COM-003", "COM-004",
    "APT-003", "WPS-001", "WPS-002", "LTS-001", "LTS-002", "DAT-001",
})

_PRIOR_EXPERIENCE_SKILL_RE = re.compile(
    r"\b(\d+\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:professional|work|industry)\s+experience|prior\s+(?:professional\s+|work\s+|industry\s+)experience)\b",
    re.IGNORECASE,
)


def is_mandatory_work_experience_skill(skill_name: str, definition: str = "") -> bool:
    """Return True if a candidate skill row represents mandatory prior work experience."""
    return bool(_PRIOR_EXPERIENCE_SKILL_RE.search(f"{skill_name} {definition}"))


def build_common_foundational_rows(
    *,
    role_pixel_prefix: str,
    role_name: str,
    domain: str,
    industry: str,
    experience_level: ExperienceLevel = "Fresher",
    seniority: str = "Entry / Fresher",
    origin: Literal["knowledge_base", "llm_suggested"] = "knowledge_base",
) -> list[dict[str, Any]]:
    """Build Common Foundational skill rows calibrated to role, domain, and experience level."""
    rows: list[dict[str, Any]] = []
    for spec in COMMON_FOUNDATIONAL_SKILLS:
        if experience_level == "Experienced" and spec.skill_id not in _EXPERIENCED_COMMON_IDS:
            continue
        base_prof = 3 if experience_level == "Experienced" else spec.base_proficiency
        req_level, req_prof = calibrate_proficiency_for_role(
            base_prof,
            experience_level=experience_level,
            seniority=seniority,
            skill_type="Common Foundational",
            skill_category=spec.category,
            domain=domain,
            role_name=role_name,
        )
        rows.append(
            {
                "pixel_id": f"{role_pixel_prefix}-{spec.skill_id}",
                "role_name": role_name,
                "domain": domain,
                "industry": industry,
                "approval_id": None,
                "skill_id": spec.skill_id,
                "skill_name": spec.skill_name,
                "skill_category": spec.category,
                "skill_type": "Common Foundational",
                "definition": spec.definition,
                "required_level": req_level,
                "required_proficiency": req_prof,
                "importance": "Supporting Foundational" if experience_level == "Experienced" else "Core Foundational",
                "skill_trend": "Insufficient data",
                "trend_ratio": None,
                "origin": origin,
            }
        )
    return rows

