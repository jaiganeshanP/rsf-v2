from __future__ import annotations

import re
from typing import Any

PROFICIENCY_SCALE: dict[int, str] = {
    1: "Awareness",
    2: "Foundational",
    3: "Competent",
    4: "Advanced",
    5: "Expert",
}

SKILL_SYNONYMS: dict[str, str] = {
    "structured query language": "SQL",
    "sql querying": "SQL",
    "database querying": "SQL",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "python 3": "Python",
    "py": "Python",
    "js": "JavaScript",
    "javascript": "JavaScript",
    "ts": "TypeScript",
    "typescript": "TypeScript",
    "reactjs": "React",
    "react.js": "React",
    "k8s": "Kubernetes",
    "ms excel": "Microsoft Excel",
    "excel": "Microsoft Excel",
    "powerbi": "Power BI",
    "rest apis": "REST API Design",
    "rest api": "REST API Design",
    "restful api": "REST API Design",
    "linux": "Linux Administration",
    "linux admin": "Linux Administration",
    "shell scripting": "Bash Scripting",
    "bash": "Bash Scripting",
    "spring": "Spring Boot",
    "docker containers": "Docker",
    "unit testing": "Automated Testing",
    "ga4": "Google Analytics 4",
    "google analytics": "Google Analytics 4",
    "gsc": "Google Search Console",
    "search console": "Google Search Console",
    "active directory domain services": "Active Directory",
    "ad ds": "Active Directory",
    "gpo": "Group Policy",
    "group policy management": "Group Policy",
    "windows server administration": "Windows Server",
    "powershell scripting": "PowerShell",
    "on page seo": "On-Page SEO",
    "off page seo": "Off-Page SEO",
    "technical search engine optimization": "Technical SEO",
    "data visualization": "Data Visualisation",
}

SKILL_CATEGORY_OVERRIDES: dict[str, str] = {
    "on-page seo": "Industry Knowledge",
    "off-page seo": "Industry Knowledge",
    "keyword research": "Industry Knowledge",
    "backlink building": "Industry Knowledge",
    "technical seo": "Technical Methods",
    "domain analysis": "Technical Methods",
    "competitor analysis": "Industry Knowledge",
    "serp analysis": "Technical Methods",
    "seo content optimization": "Technical Methods",
    "website audit": "Technical Methods",
    "link building strategy": "Industry Knowledge",
    "google search console": "Tools & Applications",
    "google analytics 4": "Tools & Applications",
    "ahrefs": "Tools & Applications",
    "semrush": "Tools & Applications",
    "ubersuggest": "Tools & Applications",
    "wordpress": "Software & Platforms",
    "seo reporting": "Tools & Applications",
    "windows server": "Software & Platforms",
    "active directory": "Software & Platforms",
    "group policy": "Software & Platforms",
    "dns": "Software & Platforms",
    "dhcp": "Software & Platforms",
    "powershell": "Tools & Applications",
    "linux administration": "Software & Platforms",
    "bash scripting": "Programming & Query Languages",
    "java": "Programming & Query Languages",
    "spring boot": "Frameworks & Technologies",
    "sql": "Programming & Query Languages",
    "rest api design": "Technical Methods",
    "oop": "Programming & Query Languages",
    "data structures": "Programming & Query Languages",
    "data structures & algorithms": "Programming & Query Languages",
    "git": "Tools & Applications",
    "power bi": "Tools & Applications",
    "tableau": "Tools & Applications",
    "microsoft excel": "Tools & Applications",
}

STRUCTURED_TAXONOMY_CATEGORIES: tuple[str, ...] = (
    "Programming & Query Languages",
    "Frameworks & Technologies",
    "Software & Platforms",
    "Tools & Applications",
    "Technical Methods",
    "Industry Knowledge",
)

FOUNDATIONAL_TAXONOMY_CATEGORIES: tuple[str, ...] = (
    "Communication",
    "Aptitude",
    "Digital Literacy",
    "Workplace Skills",
    "Learning Skills",
    "Data Literacy",
    "Career Readiness",
)

CATEGORY_SYNONYM_MAP: dict[str, str] = {
    "programming": "Programming & Query Languages",
    "programming language": "Programming & Query Languages",
    "programming languages": "Programming & Query Languages",
    "query language": "Programming & Query Languages",
    "query languages": "Programming & Query Languages",
    "database": "Programming & Query Languages",
    "coding": "Programming & Query Languages",
    "computer science": "Programming & Query Languages",
    "framework": "Frameworks & Technologies",
    "frameworks": "Frameworks & Technologies",
    "technologies": "Frameworks & Technologies",
    "technology": "Frameworks & Technologies",
    "libraries": "Frameworks & Technologies",
    "platform": "Software & Platforms",
    "platforms": "Software & Platforms",
    "software": "Software & Platforms",
    "infrastructure": "Software & Platforms",
    "cloud": "Software & Platforms",
    "cloud & infrastructure": "Software & Platforms",
    "operating systems": "Software & Platforms",
    "networking": "Software & Platforms",
    "tools": "Tools & Applications",
    "tool": "Tools & Applications",
    "tooling": "Tools & Applications",
    "applications": "Tools & Applications",
    "analytics": "Tools & Applications",
    "data & analytics": "Tools & Applications",
    "observability": "Tools & Applications",
    "methods": "Technical Methods",
    "methodology": "Technical Methods",
    "quality & testing": "Technical Methods",
    "software & architecture": "Technical Methods",
    "ai & modelling": "Technical Methods",
    "technical": "Technical Methods",
    "industry": "Industry Knowledge",
    "domain": "Industry Knowledge",
    "core domain": "Industry Knowledge",
    "domain & functional": "Industry Knowledge",
    "business analysis": "Industry Knowledge",
    "product management": "Industry Knowledge",
    "security & compliance": "Industry Knowledge",
    "functional": "Industry Knowledge",
    "communication": "Communication",
    "aptitude": "Aptitude",
    "digital literacy": "Digital Literacy",
    "workplace skills": "Workplace Skills",
    "learning skills": "Learning Skills",
    "data literacy": "Data Literacy",
    "career readiness": "Career Readiness",
}

ALLOWED_CATEGORIES: frozenset[str] = frozenset(
    set(STRUCTURED_TAXONOMY_CATEGORIES)
    | set(FOUNDATIONAL_TAXONOMY_CATEGORIES)
    | {
        "Core Domain",
        "Tools",
        "Platform",
        "Analytics",
        "Data & Analytics",
        "Programming",
        "Database",
        "Computer Science",
        "Framework",
        "Infrastructure",
        "Cloud & Infrastructure",
        "Operating Systems",
        "Networking",
        "Security & Compliance",
        "Software & Architecture",
        "Quality & Testing",
        "Technical Methods",
        "Observability",
        "Product Management",
        "Business Analysis",
        "AI & Modelling",
        "Communication & Alignment",
        "Communication & Delivery",
        "Domain & Functional",
        "Technical",
        "Functional",
    }
)

ALLOWED_SOURCE_TYPES: frozenset[str] = frozenset(
    {"CSV", "Organization", "Market Research", "AI"}
)

_GENERIC_INVALID_PATTERNS = (
    "core domain execution",
    "problem solving & root-cause analysis",
    "data & metrics literacy",
    "documentation & stakeholder communication",
)

# Role-domain isolation rules to block cross-domain noise (e.g., Windows Admin or Java skills in SEO Analyst)
_DOMAIN_BLOCKLISTS: tuple[tuple[tuple[str, ...], frozenset[str]], ...] = (
    (
        ("seo", "search engine optimization"),
        frozenset(
            {
                "windows server",
                "active directory",
                "group policy",
                "dhcp",
                "powershell",
                "hyper-v",
                "spring boot",
                "java",
                "hibernate",
                "linux administration",
                "bash scripting",
                "kubernetes",
                "docker",
            }
        ),
    ),
    (
        ("windows administrator", "windows admin", "windows server"),
        frozenset(
            {
                "on-page seo",
                "off-page seo",
                "keyword research",
                "backlink building",
                "ahrefs",
                "semrush",
                "ubersuggest",
                "serp analysis",
                "link building strategy",
                "seo reporting",
                "spring boot",
                "hibernate",
            }
        ),
    ),
    (
        ("linux administrator", "linux admin"),
        frozenset(
            {
                "on-page seo",
                "off-page seo",
                "backlink building",
                "ahrefs",
                "semrush",
                "ubersuggest",
                "serp analysis",
                "active directory",
                "group policy",
                "windows server",
            }
        ),
    ),
    (
        ("java developer", "java engineer"),
        frozenset(
            {
                "on-page seo",
                "off-page seo",
                "backlink building",
                "ahrefs",
                "semrush",
                "ubersuggest",
                "active directory",
                "group policy",
                "windows server",
                "dhcp",
            }
        ),
    ),
    (
        ("data analyst", "financial data analyst"),
        frozenset(
            {
                "on-page seo",
                "off-page seo",
                "backlink building",
                "ahrefs",
                "semrush",
                "ubersuggest",
                "active directory",
                "group policy",
                "windows server",
                "dhcp",
            }
        ),
    ),
    (
        ("video editor", "cnc machine operator", "wheel alignment", "managing director", "electrician", "hvac", "pharmacist", "accountant", "civil site"),
        frozenset(
            {
                "on-page seo",
                "off-page seo",
                "backlink building",
                "ahrefs",
                "semrush",
                "ubersuggest",
                "active directory",
                "group policy",
                "windows server",
                "dhcp",
                "spring boot",
                "hibernate",
            }
        ),
    ),
)

REQUIRED_FRAMEWORK_COLUMNS = [
    "pixel_id",
    "role_name",
    "domain",
    "industry",
    "approval_id",
    "skill_id",
    "skill_name",
    "skill_category",
    "definition",
    "required_level",
    "required_proficiency",
    "importance",
    "skill_trend",
    "trend_ratio",
]


def normalize_skill_name(name: str) -> str:
    cleaned = re.sub(r"\s+", " ", name.strip())
    if not cleaned:
        return ""
    return SKILL_SYNONYMS.get(cleaned.lower(), cleaned)


def resolve_proficiency(level_num: int | str) -> tuple[str, int]:
    if isinstance(level_num, str):
        level_str = level_num.strip().lower()
        if level_str.isdigit():
            clamped = max(1, min(5, int(level_str)))
        elif level_str in ("awareness", "basic"):
            clamped = 1
        elif level_str in ("foundation", "foundational", "proficiency", "proficient", "working", "operational"):
            clamped = 2
        elif level_str in ("competent", "competence", "applied"):
            clamped = 3
        elif level_str in ("advance", "advanced", "specialist"):
            clamped = 4
        elif level_str in ("expert", "mastery", "authority"):
            clamped = 5
        else:
            clamped = 2
    else:
        clamped = max(1, min(5, int(level_num)))
    return PROFICIENCY_SCALE[clamped], clamped


def validate_skill_name(skill_name: str, role_name: str) -> tuple[bool, str | None]:
    """Validate that a skill name represents a real skill and does not repeat the role name."""
    norm = normalize_skill_name(skill_name)
    if len(norm) < 2:
        return False, "Skill name is empty or too short."
    lowered = norm.lower()
    role_lower = re.sub(r"\s+", " ", role_name.strip().lower())
    if lowered == role_lower:
        return False, f"Skill '{norm}' repeats the searched job title."
    if any(pat in lowered for pat in _GENERIC_INVALID_PATTERNS):
        return False, f"Rejected generic placeholder skill '{norm}'."
    return True, None


def validate_role_relevance(
    *,
    skill_name: str,
    role_name: str,
    skill_type: str,
    has_market_evidence: bool = False,
) -> tuple[bool, str | None]:
    """Ensure Role-Specific skills genuinely belong to the searched job role domain."""
    if skill_type == "Common Foundational":
        return True, None
    ok, reason = validate_skill_name(skill_name, role_name)
    if not ok:
        return False, reason

    role_lower = role_name.strip().lower()
    skill_lower = normalize_skill_name(skill_name).lower()
    for role_markers, blocked_skills in _DOMAIN_BLOCKLISTS:
        if any(m in role_lower for m in role_markers) and skill_lower in blocked_skills:
            return (
                False,
                f"Skill '{skill_name}' does not match searched role '{role_name}'.",
            )
    return True, None


def normalize_category_to_taxonomy(raw_category: str | None) -> str:
    """Normalize arbitrary raw category names to canonical structured taxonomy categories."""
    if not raw_category or not str(raw_category).strip():
        return "Technical Methods"
    cleaned = str(raw_category).strip()
    lowered = cleaned.lower()
    if lowered in CATEGORY_SYNONYM_MAP:
        return CATEGORY_SYNONYM_MAP[lowered]
    # Check if directly in structured or foundational taxonomy
    for cat in STRUCTURED_TAXONOMY_CATEGORIES:
        if cat.lower() == lowered:
            return cat
    for cat in FOUNDATIONAL_TAXONOMY_CATEGORIES:
        if cat.lower() == lowered:
            return cat
    # Partial matching
    if any(k in lowered for k in ("program", "code", "coding", "query", "sql")):
        return "Programming & Query Languages"
    if any(k in lowered for k in ("framework", "tech", "librar")):
        return "Frameworks & Technologies"
    if any(k in lowered for k in ("tool", "app", "util", "analytic")):
        return "Tools & Applications"
    if any(k in lowered for k in ("software", "platform", "cloud", "infra", "os", "linux", "windows", "network")):
        return "Software & Platforms"
    if any(k in lowered for k in ("method", "practice", "arch", "quality", "test", "process")):
        return "Technical Methods"
    if any(k in lowered for k in ("industry", "domain", "business", "regulat", "compliance", "market")):
        return "Industry Knowledge"
    return "Technical Methods"


def validate_skill_category(skill_name: str, raw_category: str | None) -> str:
    """Validate and normalize skill category against canonical domain categories."""
    override = SKILL_CATEGORY_OVERRIDES.get(normalize_skill_name(skill_name).lower())
    cleaned = (raw_category or "").strip()
    if override and (not cleaned or cleaned not in STRUCTURED_TAXONOMY_CATEGORIES or cleaned in {"Domain & Functional", "Technical Methods", "Core Domain"}):
        return override
    if cleaned in STRUCTURED_TAXONOMY_CATEGORIES or cleaned in FOUNDATIONAL_TAXONOMY_CATEGORIES:
        return cleaned
    if cleaned.lower() in CATEGORY_SYNONYM_MAP:
        return CATEGORY_SYNONYM_MAP[cleaned.lower()]
    normalized = normalize_category_to_taxonomy(cleaned)
    if normalized in STRUCTURED_TAXONOMY_CATEGORIES or normalized in FOUNDATIONAL_TAXONOMY_CATEGORIES:
        return normalized
    if cleaned in ALLOWED_CATEGORIES:
        return cleaned
    return override or "Technical Methods"


def validate_skill_definition(definition: str, skill_name: str) -> tuple[bool, str | None]:
    """Validate that definition describes an observable capability without fake metrics, links, or approvals."""
    cleaned = (definition or "").strip()
    if len(cleaned) < 10:
        return False, "Skill definition is too short (minimum 10 characters)."
    if len(cleaned.split()) < 3:
        return False, "Skill definition must contain at least 3 words."
    if cleaned.lower() == skill_name.strip().lower():
        return False, "Skill definition merely repeats the skill name."
    # Prevent hallucinated approvals, external links, and fake percentage citations
    if re.search(r"https?://|www\.|\bAPR-\w+|\b\d+(?:\.\d+)?\s*%|\b\d+\s+(?:job postings?|companies|sources)", cleaned, re.I):
        return False, "Skill definition contains unsupported external citations or fabricated approval codes."
    return True, None


def validate_seniority_proficiency_alignment(
    required_proficiency: int,
    seniority: str | None = None,
    experience_level: str | None = None,
) -> tuple[bool, str | None]:
    """Validate that required proficiency (1..5) aligns with vertical seniority expectations."""
    prof = int(required_proficiency)
    sen = (seniority or "").strip().lower()
    exp = (experience_level or "").strip().lower()

    if exp == "fresher" or any(k in sen for k in ("fresher", "intern", "entry")):
        if prof > 3:
            return False, f"Proficiency Level {prof} exceeds expected range for Entry/Fresher role (max L2-L3)."
    elif any(k in sen for k in ("junior", "jr")):
        if prof > 3:
            return False, f"Proficiency Level {prof} exceeds expected range for Junior role (typically L1-L2, max L3)."
    elif any(k in sen for k in ("senior", "sr", "lead", "principal", "staff")):
        if prof < 2:
            return False, f"Proficiency Level {prof} is too low for Senior/Lead role (expected L3-L5)."
    return True, None


def validate_generated_skill_item(
    item: dict[str, Any],
    role_name: str,
    seniority: str | None = None,
    experience_level: str | None = None,
) -> tuple[bool, list[str]]:
    """Comprehensive validation of an individual AI-generated or imported skill proposal."""
    errors: list[str] = []
    skill_name = str(item.get("skill_name") or "")
    definition = str(item.get("definition") or "")
    prof = item.get("required_proficiency")
    cat = item.get("skill_category")

    # 1. Skill Name
    ok_name, reason_name = validate_skill_name(skill_name, role_name)
    if not ok_name:
        errors.append(reason_name or "Invalid skill name.")

    # 2. Non-skill / job qualification check
    if re.search(r"\b(?:\d+\+?\s*(?:years?|yrs?).*?\bexperience|bachelor|master|degree|relocation|salary|work ethic)\b", skill_name, re.I):
        errors.append(f"'{skill_name}' represents a hiring requirement or qualification, not a technical/functional skill.")

    # 3. Definition
    ok_def, reason_def = validate_skill_definition(definition, skill_name)
    if not ok_def:
        errors.append(reason_def or "Invalid definition.")

    # 4. Category
    if not cat or str(cat).strip() not in ALLOWED_CATEGORIES:
        # Check if normalizable
        norm_cat = normalize_category_to_taxonomy(str(cat))
        if not norm_cat:
            errors.append(f"Invalid category '{cat}'; must belong to the structured taxonomy.")

    # 5. Proficiency
    try:
        prof_int = int(prof)
        if prof_int < 1 or prof_int > 5:
            errors.append("required_proficiency must be an integer between 1 and 5.")
        else:
            ok_sen, reason_sen = validate_seniority_proficiency_alignment(prof_int, seniority, experience_level)
            if not ok_sen and reason_sen:
                errors.append(reason_sen)
    except (ValueError, TypeError):
        errors.append("required_proficiency must be a valid integer.")

    return len(errors) == 0, errors


def validate_generated_framework_output(framework_dict: dict[str, Any]) -> dict[str, Any]:
    """Validate a complete AI-generated framework against taxonomy, validation, and vertical standards."""
    role_summary = framework_dict.get("role_summary") or {}
    role_name = str(role_summary.get("role_name") or framework_dict.get("canonical_role") or "")
    seniority = role_summary.get("seniority")
    exp_level = role_summary.get("experience_level")
    skills = framework_dict.get("framework") or framework_dict.get("skills") or []

    errors: list[str] = []
    warnings: list[str] = []
    valid_skills = []

    if not role_name:
        errors.append("Framework is missing canonical role name.")

    if len(skills) < 4:
        warnings.append(f"Framework contains only {len(skills)} skills (minimum recommended: 4-6).")

    seen_names = set()
    for idx, s in enumerate(skills):
        s_dict = s if isinstance(s, dict) else s.__dict__ if hasattr(s, "__dict__") else {}
        s_name = str(s_dict.get("skill_name") or "")
        norm_name = normalize_skill_name(s_name).lower()

        if norm_name in seen_names:
            warnings.append(f"Duplicate skill '{s_name}' detected at index {idx}.")
            continue
        seen_names.add(norm_name)

        is_valid, skill_errors = validate_generated_skill_item(
            s_dict, role_name=role_name, seniority=seniority, experience_level=exp_level
        )
        if not is_valid:
            errors.extend([f"Skill '{s_name}': {e}" for e in skill_errors])
        else:
            valid_skills.append(s_dict)

    # Check taxonomy distribution
    categories_represented = {str(s.get("skill_category")) for s in valid_skills}
    taxonomy_conformance = all(
        c in STRUCTURED_TAXONOMY_CATEGORIES or c in FOUNDATIONAL_TAXONOMY_CATEGORIES
        for c in categories_represented
    )

    return {
        "is_valid": len(errors) == 0,
        "role_name": role_name,
        "seniority": seniority,
        "total_skills": len(skills),
        "valid_skills_count": len(valid_skills),
        "taxonomy_conformance": taxonomy_conformance,
        "categories_represented": sorted(categories_represented),
        "errors": errors,
        "warnings": warnings,
    }


def validate_source_type(source_type: str | None, *, origin: str | None = None, has_evidence: bool = False) -> str:
    """Validate source classification strictly as CSV, Organization, Market Research, or AI."""
    if source_type and source_type.strip() in ALLOWED_SOURCE_TYPES:
        return source_type.strip()
    if has_evidence:
        return "Market Research"
    if origin == "knowledge_base":
        return "Organization"
    return "AI"


def calculate_confidence_score(
    *,
    mentions: int,
    total_postings: int,
    unique_source_count: int,
    origin: str | None,
    data_quality_score: float | None = None,
) -> float | None:
    """Compute evidence reliability (0..100) from real job descriptions and 5-factor DataQuality; never fabricate."""
    if total_postings <= 0 or mentions <= 0:
        return None
    freq_ratio = min(1.0, mentions / max(1, total_postings))
    sample_factor = min(1.0, total_postings / 30.0)
    source_factor = min(1.0, unique_source_count / 3.0)
    kb_bonus = 8.0 if origin == "knowledge_base" else 0.0
    score = 45.0 * sample_factor + 32.0 * freq_ratio + 15.0 * source_factor + kb_bonus
    if data_quality_score is not None:
        score = 0.65 * score + 0.35 * max(0.0, min(100.0, float(data_quality_score)))
    return round(max(10.0, min(99.0, score)), 1)


def derive_importance_from_evidence(
    *,
    market_frequency: float | None,
    existing_importance: str | None,
    skill_type: str,
) -> str | None:
    """Derive importance supported by empirical market frequency or curated KB."""
    if market_frequency is not None:
        if market_frequency >= 70.0:
            return "Critical"
        if market_frequency >= 45.0:
            return "High"
        if market_frequency >= 20.0:
            return "Medium"
        return "Supportive"
    if existing_importance:
        return existing_importance
    if skill_type == "Common Foundational":
        return "Core Foundational"
    return None


def deduplicate_and_validate_rows(
    rows: list[dict[str, Any]],
    *,
    role_name: str | None = None,
) -> tuple[list[dict[str, Any]], list[str], list[str]]:
    """Run role relevance, skill name, category, proficiency, source, and duplicate validations."""
    seen: dict[str, dict[str, Any]] = {}
    requires_review: list[str] = []
    warnings: list[str] = []
    duplicate_count = 0
    rejected_count = 0

    for row in rows:
        target_role = role_name or str(row.get("role_name") or "")
        skill_type = str(row.get("skill_type") or "Role-Specific")
        canonical_name = normalize_skill_name(str(row["skill_name"]))
        if not canonical_name:
            rejected_count += 1
            continue

        evidence_list = row.get("market_evidence") or []
        is_relevant, reject_reason = validate_role_relevance(
            skill_name=canonical_name,
            role_name=target_role,
            skill_type=skill_type,
            has_market_evidence=bool(evidence_list),
        )
        if not is_relevant:
            rejected_count += 1
            if reject_reason:
                warnings.append(f"Excluded invalid/off-role skill: {reject_reason}")
            continue

        key = canonical_name.lower()
        level_label, level_num = resolve_proficiency(int(row["required_proficiency"]))
        row["skill_name"] = canonical_name
        row["skill_category"] = validate_skill_category(canonical_name, row.get("skill_category"))
        row["skill_type"] = skill_type
        row["required_level"] = level_label
        row["skill_level"] = level_label
        row["required_proficiency"] = level_num
        row["source_type"] = validate_source_type(
            row.get("source_type"),
            origin=row.get("origin"),
            has_evidence=bool(evidence_list),
        )
        row.setdefault("market_frequency", row.get("trend_ratio"))
        row.setdefault("confidence_score", None)
        row.setdefault("market_evidence", evidence_list)

        if not row.get("validation_status"):
            if row.get("origin") == "knowledge_base":
                row["validation_status"] = "Validated"
            else:
                row["validation_status"] = "Needs Review"

        if row.get("origin") == "llm_suggested":
            row["validation_status"] = "Needs Review"

        if row.get("trend_ratio") is not None:
            ratio = float(row["trend_ratio"])
            if ratio < 0.0 or ratio > 100.0:
                raise ValueError(f"Invalid trend_ratio {ratio} for {canonical_name}")

        if key in seen:
            duplicate_count += 1
            existing = seen[key]
            if row.get("source_mapping_pixel_id") and not existing.get("source_mapping_pixel_id"):
                seen[key] = row
            elif existing.get("source_mapping_pixel_id"):
                pass
            elif existing.get("origin") != "knowledge_base" and row.get("origin") == "knowledge_base":
                seen[key] = row
            elif existing.get("skill_type") == "Common Foundational" and row.get("skill_type") == "Role-Specific":
                seen[key] = row
            elif existing.get("origin") != "knowledge_base" and int(row["required_proficiency"]) > int(existing["required_proficiency"]):
                existing["required_proficiency"] = row["required_proficiency"]
                existing["required_level"] = row["required_level"]
                existing["skill_level"] = row["skill_level"]
            continue

        seen[key] = row

    deduped = list(seen.values())
    if duplicate_count > 0:
        warnings.append(
            f"Deduplicated {duplicate_count} synonym or duplicate skill entry(ies) during normalization."
        )
    if rejected_count > 0:
        warnings.append(
            f"Filtered {rejected_count} generic or off-domain skill candidate(s) during role validation."
        )

    for item in deduped:
        for col in REQUIRED_FRAMEWORK_COLUMNS:
            if col not in item:
                raise ValueError(f"Missing required schema column: {col}")
        if item.get("validation_status") != "Validated":
            requires_review.append(
                f"{item['skill_name']} ({item['skill_id']}): Requirement requires SME/HR review; supporting evidence does not constitute approval."
            )

    if any(r.get("skill_trend") == "Insufficient data" for r in deduped):
        warnings.append(
            "One or more skills have 'Insufficient data' for Skill Trend / Market Frequency because verified job-posting volume is below threshold."
        )

    return deduped, requires_review, warnings
