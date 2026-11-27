"""
Smart Import Classifier for RoleSkillMap.

Provides column mapping detection, role canonicalization, and industry
classification for bulk job-posting imports.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Optional

def parse_inline_skills(raw: str) -> list[dict]:
    """Parse inline skills string format: 'SkillName:Level:RequirementType:Importance; NextSkill:Level'.

    Example:
        'SQL:4:Mandatory:High; Python:3; React:2:Optional:Medium'
    """
    if not raw or not isinstance(raw, str):
        return []

    results = []
    entries = re.split(r"[;\n]+", raw.strip())
    for entry in entries:
        token = entry.strip()
        if not token:
            continue
        parts = [p.strip() for p in token.split(":")]
        if not parts:
            continue

        skill_name = parts[0]
        if not skill_name:
            continue

        level = 3
        if len(parts) > 1 and parts[1]:
            try:
                parsed_lvl = int(parts[1])
                if 1 <= parsed_lvl <= 5:
                    level = parsed_lvl
            except ValueError:
                pass

        req_type = "Mandatory"
        if len(parts) > 2 and parts[2]:
            candidate = parts[2].strip().capitalize()
            if candidate in ("Mandatory", "Optional", "Legacy only"):
                req_type = candidate

        importance = "Medium"
        if len(parts) > 3 and parts[3]:
            candidate = parts[3].strip().capitalize()
            if candidate in ("High", "Medium", "Low"):
                importance = candidate

        results.append({
            "skill_name": skill_name,
            "required_level": level,
            "requirement_type": req_type,
            "importance": importance,
        })

    return results


# ---------------------------------------------------------------------------
# 1. COLUMN ALIAS MAP
# ---------------------------------------------------------------------------

COLUMN_ALIASES: dict[str, list[str]] = {
    "external_posting_id": [
        "external_posting_id", "job_id", "posting_id", "external_id", "requisition_id", "req_id",
        "jd_id", "id", "job_ref", "reference_id", "ref_id", "post_id",
    ],
    "canonical_role": [
        "canonical_role", "standard_role", "standardized_role", "role_taxonomy",
    ],
    "raw_title": [
        "raw_title", "job_title", "designation", "position", "role", "title", "role_name",
        "job_role", "position_title", "post_title", "job_name", "vacancy", "original_title",
        "posting_title", "original_job_title", "job_heading",
    ],
    "industry": [
        "industry", "sector", "industry_type", "domain_industry", "vertical",
        "company_industry", "company_sector", "business_unit",
    ],
    "jd_text": [
        "jd_text", "description", "job_description", "jd", "job_desc", "responsibilities",
        "job_details", "duties", "about_role", "job_summary", "overview",
    ],
    "source_name": [
        "source_name", "company", "employer", "hiring_company", "organization", "company_name",
        "org_name", "employer_name", "firm",
    ],
    "source_url": [
        "source_url", "url", "job_url", "link", "posting_url", "apply_url", "job_link",
    ],
    "geography": [
        "geography", "location", "city", "state", "country", "region", "work_location",
        "job_location", "place",
    ],
    "posted_date": [
        "posted_date", "date", "date_posted", "posting_date", "published_date",
        "created_date", "job_date",
    ],
    "skills": [
        "skills", "required_skills", "skill_set", "tech_stack", "technologies", "tools",
        "competencies", "key_skills",
    ],
    "domain": [
        "domain", "sub_domain", "subdomain", "functional_area", "function",
        "specialization",
    ],
}

# ---------------------------------------------------------------------------
# 2. INDUSTRY TAXONOMY
# ---------------------------------------------------------------------------

INDUSTRY_TAXONOMY: dict[str, dict[str, list[str]]] = {
    "Information Technology": {
        "keywords": [
            "software", "developer", "engineer", "tech", "cloud", "saas",
            "platform", "it services", "digital", "startup", "product", "api",
            "devops", "data", "ai", "ml", "machine learning", "cybersecurity",
            "fintech", "edtech", "healthtech", "agritech", "proptech",
            "computer", "programming", "coding", "web", "mobile", "app",
        ],
        "company_signals": [
            "technologies", "tech", "software", "solutions", "systems",
            "digital", "labs", "innovation", "io", "analytics", "data",
        ],
    },
    "Banking & Financial Services": {
        "keywords": [
            "bank", "finance", "fintech", "insurance", "lending", "forex",
            "trading", "investment", "wealth", "asset management", "credit",
            "loan", "mortgage", "equity", "hedge fund", "brokerage", "payment",
            "financial", "treasury", "accounting", "audit", "tax", "nbfc",
            "mutual fund",
        ],
        "company_signals": [
            "bank", "financial", "finance", "capital", "invest", "insurance",
            "credit", "fund", "securities", "lending",
        ],
    },
    "Healthcare & Pharmaceuticals": {
        "keywords": [
            "hospital", "pharma", "clinical", "medical", "health", "patient",
            "doctor", "nurse", "diagnostic", "biotech", "life sciences", "drug",
            "medicine", "healthcare", "wellness", "therapy", "surgical",
            "laboratory", "radiology", "pathology",
        ],
        "company_signals": [
            "health", "pharma", "medical", "clinic", "hospital", "bio",
            "life sciences", "therapeutics", "diagnostics", "abbott", "pfizer",
            "novartis", "roche", "astrazeneca", "sanofi", "gsk", "bayer",
            "merck", "lilly", "medtronic", "stryker", "chenmed", "nemours", "tenet",
        ],
    },
    "Education & EdTech": {
        "keywords": [
            "education", "school", "university", "college", "teaching",
            "learning", "curriculum", "academic", "edtech", "e-learning",
            "online learning", "tutoring", "training", "coaching", "upskilling",
            "lms", "mooc", "student", "faculty", "teacher",
        ],
        "company_signals": [
            "education", "learning", "school", "academy", "institute",
            "university", "college", "tutoring", "skills",
        ],
    },
    "Manufacturing & Industrial": {
        "keywords": [
            "manufacturing", "factory", "production", "plant", "industrial",
            "assembly", "machinery", "equipment", "engineering", "quality control",
            "supply chain", "procurement", "operations", "lean", "six sigma",
            "automation", "mechanical", "electrical", "chemical", "process",
        ],
        "company_signals": [
            "manufacturing", "industries", "industrial", "factory",
            "production", "engineering", "systems",
        ],
    },
    "Retail & E-commerce": {
        "keywords": [
            "retail", "ecommerce", "e-commerce", "shopping", "store",
            "merchandise", "inventory", "supply chain", "consumer goods",
            "fashion", "apparel", "grocery", "fmcg", "d2c",
            "direct to consumer", "marketplace", "online store",
            "quick commerce",
        ],
        "company_signals": [
            "retail", "commerce", "shop", "store", "mart", "bazaar",
            "fashion", "wear",
        ],
    },
    "Telecommunications": {
        "keywords": [
            "telecom", "telecommunications", "network", "5g", "broadband",
            "internet service", "isp", "mobile network", "fiber", "satellite",
            "wireless", "spectrum", "operator", "carrier", "voip",
            "unified communications",
        ],
        "company_signals": [
            "telecom", "communications", "network", "mobile", "wireless",
            "broadband", "fiber",
        ],
    },
    "Media & Entertainment": {
        "keywords": [
            "media", "entertainment", "content", "publishing", "journalism",
            "broadcast", "streaming", "gaming", "animation", "film",
            "television", "music", "social media", "advertising", "pr",
            "public relations", "news", "ott", "podcast",
        ],
        "company_signals": [
            "media", "entertainment", "films", "studios", "broadcast",
            "publishing", "content", "news",
        ],
    },
    "Hospitality & Travel": {
        "keywords": [
            "hotel", "hospitality", "travel", "tourism", "airline", "aviation",
            "restaurant", "food service", "catering", "resort", "cruise",
            "booking", "accommodation", "leisure", "spa", "events",
            "conference",
        ],
        "company_signals": [
            "hotel", "hospitality", "travel", "tours", "resort", "airlines",
            "aviation",
        ],
    },
    "Logistics & Transportation": {
        "keywords": [
            "logistics", "transportation", "shipping", "freight", "courier",
            "delivery", "warehouse", "fleet", "supply chain", "distribution",
            "cargo", "last mile", "fulfillment", "truck", "rail", "port",
            "customs",
        ],
        "company_signals": [
            "logistics", "transport", "shipping", "freight", "courier",
            "delivery", "express",
        ],
    },
    "Energy & Utilities": {
        "keywords": [
            "energy", "oil", "gas", "power", "electricity", "renewable",
            "solar", "wind", "utilities", "nuclear", "petroleum", "mining",
            "coal", "natural gas", "grid", "smart grid", "sustainability",
            "cleantech", "esg",
        ],
        "company_signals": [
            "energy", "power", "electric", "oil", "gas", "petroleum", "solar",
            "renewable",
        ],
    },
    "Automotive & Aerospace": {
        "keywords": [
            "automotive", "automobile", "vehicle", "car", "electric vehicle",
            "ev", "aerospace", "aviation", "defense", "aircraft", "drone",
            "spacecraft", "manufacturing", "oem", "components", "parts",
        ],
        "company_signals": [
            "automotive", "auto", "motors", "vehicles", "aerospace", "aviation",
            "aircraft", "defense",
        ],
    },
    "Construction & Real Estate": {
        "keywords": [
            "construction", "real estate", "property", "building",
            "architecture", "infrastructure", "civil", "structural", "interior",
            "land", "developer", "contractor", "hvac", "realty", "housing",
            "urban planning",
        ],
        "company_signals": [
            "construction", "builders", "realty", "properties", "real estate",
            "infra", "developers",
        ],
    },
    "Agriculture & Agritech": {
        "keywords": [
            "agriculture", "farming", "agritech", "crop", "soil", "irrigation",
            "food processing", "dairy", "poultry", "fisheries", "horticulture",
            "plantation", "fertilizer", "pesticide", "agronomy",
        ],
        "company_signals": [
            "agro", "farm", "agriculture", "agri", "seeds", "crop", "food",
        ],
    },
    "Government & Public Sector": {
        "keywords": [
            "government", "public sector", "ministry", "municipal", "federal",
            "state government", "psu", "defense", "military", "police",
            "judiciary", "legislature", "public administration", "ngo",
            "nonprofit", "un", "world bank",
        ],
        "company_signals": [
            "government", "ministry", "municipal", "public", "department",
            "authority", "board", "corporation",
        ],
    },
    "Professional Services & Consulting": {
        "keywords": [
            "consulting", "advisory", "management consulting", "strategy",
            "research", "analytics", "audit", "legal", "law", "accounting",
            "hr consulting", "outsourcing", "bpo", "kpo", "staffing",
            "recruitment",
        ],
        "company_signals": [
            "consulting", "advisors", "advisory", "partners", "associates",
            "services", "solutions",
        ],
    },
    "Digital Marketing & Advertising": {
        "keywords": [
            "marketing", "digital marketing", "seo", "sem",
            "social media marketing", "content marketing", "advertising", "ppc",
            "performance marketing", "brand", "growth hacking",
            "email marketing", "affiliate", "influencer", "ad agency",
            "creative",
        ],
        "company_signals": [
            "marketing", "advertising", "media", "digital", "creative",
            "agency", "brand",
        ],
    },
    "Other / Unclassified": {
        "keywords": [],
        "company_signals": [],
    },
}

# ---------------------------------------------------------------------------
# 3. ROLE CANONICALIZATION PATTERNS
# Each entry: (compiled_regex, canonical_role)
# Patterns are tried in order; first match wins.
# ---------------------------------------------------------------------------

_RAW_PATTERNS: list[tuple[str, str]] = [
    # --- Specific languages / frameworks first ---
    (r"\bpython\b.*\b(developer|programmer|engineer|dev)\b", "Python Developer"),
    (r"\b(developer|programmer|engineer|dev)\b.*\bpython\b", "Python Developer"),

    (r"\bjava\b.*\bfull\s*stack\b", "Java Full Stack Developer"),
    (r"\bfull\s*stack\b.*\bjava\b", "Java Full Stack Developer"),
    (r"\bjava\b.*\b(developer|programmer|engineer|dev)\b", "Java Developer"),
    (r"\b(developer|programmer|engineer|dev)\b.*\bjava\b", "Java Developer"),

    (r"\breact\s*(js|\.js)?\b.*\b(developer|engineer|dev)\b", "React Developer"),
    (r"\b(developer|engineer|dev)\b.*\breact\s*(js|\.js)?\b", "React Developer"),

    (r"\bangular\b.*\b(developer|engineer|dev)\b", "Angular Developer"),
    (r"\b(developer|engineer|dev)\b.*\bangular\b", "Angular Developer"),

    (r"\bnode\s*(js|\.js)?\b.*\b(developer|engineer|dev)\b", "Node.js Developer"),
    (r"\b(developer|engineer|dev)\b.*\bnode\s*(js|\.js)?\b", "Node.js Developer"),

    (r"\b(\.net|dotnet|dot\s*net)\b.*\b(developer|engineer|dev)\b", ".NET Developer"),
    (r"\b(developer|engineer|dev)\b.*\b(\.net|dotnet|dot\s*net)\b", ".NET Developer"),

    (r"\bflutter\b.*\b(developer|engineer|dev)\b", "Flutter Developer"),
    (r"\b(developer|engineer|dev)\b.*\bflutter\b", "Flutter Developer"),

    (r"\bios\b.*\b(developer|engineer|dev)\b", "iOS Developer"),
    (r"\b(developer|engineer|dev)\b.*\bios\b", "iOS Developer"),

    (r"\bandroid\b.*\b(developer|engineer|dev)\b", "Android Developer"),
    (r"\b(developer|engineer|dev)\b.*\bandroid\b", "Android Developer"),

    (r"\bblockchain\b.*\b(developer|engineer|dev)\b", "Blockchain Developer"),
    (r"\b(developer|engineer|dev)\b.*\bblockchain\b", "Blockchain Developer"),

    (r"\brust\b.*\b(developer|programmer|engineer|dev)\b", "Rust Developer"),
    (r"\b(developer|programmer|engineer|dev)\b.*\brust\b", "Rust Developer"),

    (r"\b(golang|go\s+lang)\b.*\b(developer|programmer|engineer|dev)\b", "Go Developer"),
    (r"\b(developer|programmer|engineer|dev)\b.*\b(golang|go\s+lang)\b", "Go Developer"),

    (r"\bembedded\s*(systems?)?\b.*\b(engineer|developer|dev)\b", "Embedded Systems Engineer"),
    (r"\b(engineer|developer|dev)\b.*\bembedded\s*(systems?)?\b", "Embedded Systems Engineer"),

    # --- Cloud / Infrastructure ---
    (r"\b(aws|azure|gcp|google\s+cloud)\b.*\b(engineer|architect|developer|dev)\b", "Cloud Engineer"),
    (r"\b(engineer|architect|developer|dev)\b.*\b(aws|azure|gcp|google\s+cloud)\b", "Cloud Engineer"),
    (r"\bcloud\b.*\b(engineer|architect)\b", "Cloud Engineer"),
    (r"\b(engineer|architect)\b.*\bcloud\b", "Cloud Engineer"),

    (r"\bdevops\b.*\b(engineer|developer|dev|specialist)?\b", "DevOps Engineer"),
    (r"\bsite\s+reliability\b|\bsre\b", "Site Reliability Engineer"),

    # --- Data / AI / ML ---
    (r"\bdata\s+scientist\b", "Data Scientist"),
    (r"\b(data\s+analyst|reporting\s+analyst)\b", "Data Analyst"),
    (r"\bdata\s+engineer\b", "Data Engineer"),
    (r"\bmachine\s+learning\b.*\b(engineer|scientist|developer|dev)\b", "Machine Learning Engineer"),
    (r"\b(engineer|scientist|developer|dev)\b.*\bmachine\s+learning\b", "Machine Learning Engineer"),
    (r"\b(ai|artificial\s+intelligence)\b.*\b(engineer|scientist|developer|dev)\b", "AI Engineer"),
    (r"\b(engineer|scientist|developer|dev)\b.*\b(ai|artificial\s+intelligence)\b", "AI Engineer"),

    # --- Web / Mobile ---
    (r"\bfrontend\b|\bfront[-\s]end\b", "Frontend Developer"),
    (r"\bbackend\b|\bback[-\s]end\b", "Backend Developer"),
    (r"\bfull[-\s]stack\b", "Full Stack Developer"),
    (r"\bmobile\b.*\b(developer|engineer|dev)\b", "Mobile Developer"),

    # --- QA / Testing ---
    (r"\b(qa|quality\s+assurance|quality\s+engineer|test\s+engineer|tester|testing)\b", "QA Engineer"),

    # --- Security / Network / Systems ---
    (r"\b(cybersecurity|cyber\s+security|security\s+engineer|security\s+analyst)\b", "Cybersecurity Engineer"),
    (r"\bnetwork\b.*\b(engineer|administrator|admin)\b", "Network Engineer"),
    (r"\b(engineer|administrator|admin)\b.*\bnetwork\b", "Network Engineer"),
    (r"\b(system\s+admin|sysadmin|systems?\s+administrator)\b", "System Administrator"),
    (r"\b(database\s+admin|dba|database\s+administrator)\b", "Database Administrator"),
    (r"\b(technical\s+support|it\s+support|helpdesk|help\s+desk)\b", "Technical Support Engineer"),

    # --- Agile / Product ---
    (r"\bscrum\s+master\b", "Scrum Master"),
    (r"\bproduct\s+manager\b|\bproduct\s+management\b", "Product Manager"),
    (r"\bproduct\s+owner\b", "Product Owner"),
    (r"\bbusiness\s+analyst\b", "Business Analyst"),
    (r"\bproject\s+manager\b|\bproject\s+management\b", "Project Manager"),

    # --- Design ---
    (r"\b(ui[/\s]ux|ux[/\s]ui|user\s+experience|user\s+interface)\b.*\b(designer|design)\b", "UI/UX Designer"),
    (r"\b(designer|design)\b.*\b(ui[/\s]ux|ux[/\s]ui|user\s+experience|user\s+interface)\b", "UI/UX Designer"),
    (r"\bgraphic\s*(designer|design)\b", "Graphic Designer"),

    # --- Marketing / SEO ---
    (r"\bseo\b.*\b(specialist|executive|analyst|expert|manager|lead)?\b", "SEO Specialist"),
    (r"\bdigital\s+marketing\b", "Digital Marketing Specialist"),

    # --- Sales / HR / Content ---
    (r"\bsales\b.*\b(executive|manager|rep|representative|lead|associate)\b", "Sales Executive"),
    (r"\b(executive|manager|rep|representative|lead|associate)\b.*\bsales\b", "Sales Executive"),
    (r"\b(hr|human\s+resources)\b.*\b(executive|recruiter|manager|generalist|specialist)\b", "HR Executive"),
    (r"\b(recruiter|talent\s+acquisition)\b", "HR Executive"),
    (r"\bcontent\s*(writer|creator|strategist|specialist)\b", "Content Writer"),
]

# Compile patterns once at module load
ROLE_PATTERNS: list[tuple[re.Pattern, str]] = [
    (re.compile(pat, re.IGNORECASE), canonical)
    for pat, canonical in _RAW_PATTERNS
]

# Regex for "clean title" check: must have letters and must not be an underscored machine identifier
_HAS_LETTER_RE = re.compile(r"[a-zA-Z\u0080-\uFFFF]")

def is_valid_title(title: str) -> bool:
    if not title:
        return False
    t = title.strip()
    if len(t) < 2 or not _HAS_LETTER_RE.search(t):
        return False
    # Reject machine slugs / gibberish without whitespace e.g. 'xqzv739_unknown'
    if " " not in t and "_" in t and re.match(r"^[a-z0-9_]+$", t):
        return False
    return True

_ROLE_RESOLVE_CACHE: dict[str, dict[str, Any]] = {}

def clear_role_input_cache() -> None:
    _ROLE_RESOLVE_CACHE.clear()

# ---------------------------------------------------------------------------
# 4. UTILITY FUNCTIONS
# ---------------------------------------------------------------------------


def normalize_header(h: str) -> str:
    """Lowercase, strip, replace spaces/hyphens with underscores."""
    return re.sub(r"[\s\-]+", "_", h.strip().lower())


def detect_column_mapping(headers: list[str]) -> dict[str, str]:
    """
    Map canonical column names to actual header names found in *headers*.

    Strategy:
    1. Exact normalized match against canonical name or explicit alias (first priority).
    2. Substring match (alias in header, len >= 4).
    Each header is claimed by at most one canonical key.
    """
    normalized_headers={normalize_header(h):h for h in headers if h}
    col_map={}
    used=set()
    for canonical,aliases in COLUMN_ALIASES.items():
        if canonical in normalized_headers:
            col_map[canonical]=normalized_headers[canonical];used.add(canonical);continue
        found=[h for h in normalized_headers if h in aliases and h not in used]
        if len(found)>1:raise ValueError(f"Ambiguous column aliases for {canonical}: {', '.join(found)}")
        if found:col_map[canonical]=normalized_headers[found[0]];used.add(found[0])
    return col_map


# ---------------------------------------------------------------------------
# 5. ROLE CLASSIFICATION
# ---------------------------------------------------------------------------


def classify_role(
    raw_title: str,
    jd_text: str = "",
) -> tuple[str, float, str]:
    """
    Return (canonical_role, confidence, method).

    Priority:
    1. Regex match on raw_title  → confidence 0.92
    2. Regex match on jd_text[:500] → confidence 0.78
    3. Clean title passthrough (title-cased) → confidence 0.65
    4. Fallback "General Professional" → confidence 0.30
    """
    # 1. Try regex against raw title
    for pattern, canonical in ROLE_PATTERNS:
        if pattern.search(raw_title):
            return canonical, 0.92, "regex_title"

    clean_candidate = re.sub(r"\[.*?\]|\(.*?\)", "", raw_title).strip() or raw_title.strip()
    clean_candidate = re.sub(r"^xmlname[-_]*", "", clean_candidate, flags=re.I).strip()

    # 2. Clean title passthrough (checked before JD search to avoid millions of regex evaluations)
    if is_valid_title(clean_candidate):
        return clean_candidate.title(), 0.65, "title_passthrough"
    if is_valid_title(raw_title):
        return raw_title.strip().title(), 0.65, "title_passthrough"
    cleaned = re.split(r"[\s]*[|/\\–—]+[\s]*", clean_candidate)[0].strip() if clean_candidate else ""
    if is_valid_title(cleaned):
        return cleaned.title(), 0.65, "title_passthrough"

    # 3. Only if title not clean, try first 500 chars of JD
    jd_snippet = jd_text[:500] if jd_text else ""
    if jd_snippet:
        for pattern, canonical in ROLE_PATTERNS:
            if pattern.search(jd_snippet):
                return canonical, 0.78, "regex_jd"

    # 4. Fallback
    return "General Professional", 0.30, "fallback"


# ---------------------------------------------------------------------------
# 6. INDUSTRY CLASSIFICATION
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Pre-computed token sets for ultra-fast industry classification (100k+ rows)
# ---------------------------------------------------------------------------
_INDUSTRY_TOKEN_SETS: dict[str, dict[str, Any]] = {}
for _ind, _data in INDUSTRY_TAXONOMY.items():
    if _ind == "Other / Unclassified":
        continue
    _INDUSTRY_TOKEN_SETS[_ind] = {
        "single_kws": {kw.lower() for kw in _data["keywords"] if " " not in kw},
        "multi_kws": [kw.lower() for kw in _data["keywords"] if " " in kw],
        "company_signals": [sig.lower() for sig in _data["company_signals"]],
    }


def classify_industry(
    raw_title: str = "",
    jd_text: str = "",
    company_name: str = "",
) -> tuple[str, float, str]:
    """
    Return (industry, confidence, method).

    Scoring:
    - Count keyword hits in combined text (title + sample jd + company).
    - Boost by 2 for each company_signal found in company_name.
    - Best-scoring industry wins.
    """
    search_text = f"{raw_title} {company_name} {jd_text[:1200]}".lower()
    words = set(re.findall(r"[a-z0-9]+", search_text))
    company_lower = company_name.lower()

    best_industry = "Information Technology"
    best_score = 0

    for industry, data in _INDUSTRY_TOKEN_SETS.items():
        score = len(words.intersection(data["single_kws"]))
        if data["multi_kws"]:
            score += sum(1 for kw in data["multi_kws"] if kw in search_text)
        score += sum(2 for sig in data["company_signals"] if sig in company_lower)

        if score > best_score:
            best_score = score
            best_industry = industry

    if best_score >= 3:
        return best_industry, 0.88, "keyword_match"
    if best_score >= 1:
        return best_industry, 0.72, "weak_keyword_match"
    return "Information Technology", 0.45, "it_default"


# ---------------------------------------------------------------------------
# 7. SYNTHETIC ID GENERATOR & TAXONOMY PRELOADER
# ---------------------------------------------------------------------------


def generate_synthetic_id(batch_uid: str, row_idx: int) -> str:
    """Return a deterministic synthetic posting ID."""
    return f"SYNTH-{batch_uid}-{row_idx:05d}"


def build_taxonomy_lookup(db) -> dict[str, dict[str, Any]]:
    """Preload entire canonical taxonomy once to eliminate 100k+ DB queries during batch classification."""
    if db is None:
        return {}
    from app.models import RoleAlias, RoleAbbreviationMapping, JobRole
    from app.services.canonical_role_engine import _normalize_token
    from sqlalchemy import select

    lookup: dict[str, dict[str, Any]] = {}
    try:
        aliases = list(db.scalars(select(RoleAlias).where(RoleAlias.is_active.is_(True))))
        abbrs = list(db.scalars(select(RoleAbbreviationMapping).where(RoleAbbreviationMapping.is_active.is_(True))))
        roles = list(db.scalars(select(JobRole)))

        abbr_map = {ab.canonical_role_id: ab.canonical_title for ab in abbrs}
        for ab in abbrs:
            key = _normalize_token(ab.canonical_title)
            lookup[key] = {
                "canonical_role_id": ab.canonical_role_id,
                "canonical_title": ab.canonical_title,
                "evidence": {"source": "role_abbreviation_mappings", "record_id": ab.canonical_role_id},
            }

        for a in aliases:
            key = _normalize_token(a.normalized_alias)
            title = abbr_map.get(a.canonical_role_id, a.canonical_role_id)
            lookup[key] = {
                "canonical_role_id": a.canonical_role_id,
                "canonical_title": title,
                "evidence": {"source": "role_aliases", "record_id": str(a.id)},
            }

        for r in roles:
            key = _normalize_token(r.job_title)
            lookup.setdefault(key, {
                "canonical_role_id": f"ROLE-{r.id}",
                "canonical_title": r.job_title,
                "evidence": {"source": "job_roles", "record_id": str(r.id)},
            })
    except Exception:
        pass
    return lookup


# ---------------------------------------------------------------------------
# 8. ROW CLASSIFIER (main entry point)
# ---------------------------------------------------------------------------


def _extract_id_from_url(url: str) -> str:
    """Intelligently extract unique job/requisition identifier from URL."""
    if not url:
        return ""
    clean_url = url.split("?")[0].split("#")[0].rstrip("/")
    last_seg = clean_url.split("/")[-1]

    # 1. Workday / Taleo pattern: _R00361412 or _31163313
    if "_" in last_seg:
        cand = last_seg.split("_")[-1]
        if len(cand) >= 3 and any(c.isdigit() for c in cand):
            return cand

    # 2. SmartRecruiters: /BoschGroup/744000161141289-...
    m_sr = re.search(r'smartrecruiters\.com/[^/]+/(\d{10,25})', clean_url, re.I)
    if m_sr:
        return m_sr.group(1)

    # 3. Path pattern: /jobs/ind171122/... or /job/31163313 or /details/27694
    m = re.search(r'/(?:job|jobs|requisition|posting|postings|details|vaga|positions|career|careers)/([A-Za-z0-9_-]+)', clean_url, re.I)
    if m:
        c = m.group(1)
        if any(ch.isdigit() for ch in c) and c.lower() not in ("job", "jobs", "apply", "search", "results", "careers", "details"):
            return c

    # 4. Embedded ID in slug: e.g. -36403 or -171122 or /123456/
    m_slug = re.search(r'[-_/](\d{5,25})(?:[-_/]|$)', clean_url)
    if m_slug:
        return m_slug.group(1)

    # 5. Last segment with mixed digits and letters
    if any(c.isdigit() for c in last_seg) and len(last_seg) >= 4:
        if not any(last_seg.lower().startswith(x) for x in ("search", "results", "jobs", "careers")):
            return last_seg[:64]

    # 6. Query param id=...
    m_q = re.search(r'[?&](?:job_?id|req_?id|id|posting_?id)=([A-Za-z0-9_-]+)', url, re.I)
    if m_q:
        return m_q.group(1)

    return ""


def classify_row(row:dict,col_map:dict[str,str],batch_uid:str,row_idx:int,*,db=None,taxonomy_lookup:dict=None) -> dict:
    """Map headers and extract valid evidence so zero real job postings are dropped."""
    values={str(k).strip().casefold():v for k,v in row.items()}
    result={key:values.get(str(header).strip().casefold(),"") for key,header in col_map.items()}
    for key,value in values.items():result.setdefault(key,value)
    result["raw_title"]=str(result.get("raw_title") or result.get("canonical_role") or values.get("job_title") or "").strip()
    result["external_posting_id"]=str(result.get("external_posting_id") or values.get("job_id") or "").strip()
    result["industry"]=str(result.get("industry") or "").strip()
    supplied_role=str(result.get("canonical_role") or "").strip()
    result["_auto_generated"]=[]
    result["_unresolved"]=[]

    # 1. External Posting ID resolution
    if not result["external_posting_id"]:
        # A. Try extracting from additional_details JSON
        details_str = str(result.get("additional_details") or values.get("additional_details") or "")
        if details_str:
            try:
                d = json.loads(details_str)
                for k in ["job_seq_no", "job_id", "req_id", "requisition_id", "id", "apply_form"]:
                    val = str(d.get(k) or "").strip()
                    if val and val.lower() not in ("none", "null", "nan", ""):
                        if "http" in val:
                            cand = _extract_id_from_url(val)
                            if cand:
                                val = cand
                        result["external_posting_id"] = val[:255]
                        result["_auto_generated"].append("external_posting_id_from_details")
                        break
            except Exception:
                pass

        # B. Try extracting from URLs
        if not result["external_posting_id"]:
            for url_key in ["job_url", "source_url", "url", "apply_url", "job_link"]:
                url = str(result.get(url_key) or values.get(url_key) or "").strip()
                if url:
                    cand = _extract_id_from_url(url)
                    if cand:
                        result["external_posting_id"] = cand[:255]
                        result["_auto_generated"].append("external_posting_id_from_url")
                        break

        if not result["external_posting_id"]:
            result["_unresolved"].append("external_posting_id")
            result["_is_external_id_synthetic"] = False
        else:
            result["_is_external_id_synthetic"] = False
    else:
        result["_is_external_id_synthetic"] = False

    # 2. Industry resolution
    if not result["industry"]:
        inferred_ind, conf, meth = classify_industry(
            raw_title=result.get("raw_title", ""),
            jd_text=str(result.get("jd_text") or result.get("description") or ""),
            company_name=str(result.get("company", "") or result.get("source_name", "")),
        )
        if inferred_ind:
            result["industry"] = inferred_ind
            result["_auto_generated"].append(f"industry_from_{meth}")
        else:
            result["_unresolved"].append("industry")

    # 3. Canonical Role resolution
    from app.services.canonical_role_engine import _normalize_token
    lookup_title = (supplied_role or result["raw_title"]).strip()
    norm_title = _normalize_token(lookup_title) if lookup_title else ""

    matched_tax = None
    if norm_title:
        if taxonomy_lookup is not None:
            matched_tax = taxonomy_lookup.get(norm_title)
        elif db is not None:
            if lookup_title in _ROLE_RESOLVE_CACHE:
                matched_tax = _ROLE_RESOLVE_CACHE[lookup_title]
            else:
                from app.services.canonical_role_engine import resolve_role_input
                res = resolve_role_input(db, lookup_title)
                if res.get("status") in ("exact", "unambiguous"):
                    matched_tax = res
                _ROLE_RESOLVE_CACHE[lookup_title] = matched_tax

    if matched_tax:
        result["canonical_role"] = matched_tax["canonical_title"]
        result["_canonical_role_id"] = matched_tax.get("canonical_role_id")
        result["_role_evidence"] = matched_tax.get("evidence", {})
        if result["canonical_role"] != supplied_role:
            result["_auto_generated"].append("canonical_role_from_approved_alias")
    else:
        c_role, c_conf, c_meth = classify_role(result["raw_title"], str(result.get("jd_text") or result.get("description") or ""))
        if c_conf >= 0.5:
            result["canonical_role"] = c_role
            result["_auto_generated"].append(f"canonical_role_from_{c_meth}")
        elif is_valid_title(result["raw_title"]):
            result["canonical_role"] = result["raw_title"].strip()[:512]
            result["_auto_generated"].append("canonical_role_from_raw_title")
        else:
            result["canonical_role"] = ""
            result["_unresolved"].append("canonical_role")

    result["_classification_confidence"] = 0.0 if result["_unresolved"] else 1.0
    result["_classification_method"] = "approved_database_alias" if result.get("_canonical_role_id") else "supplied_fields"
    result["_needs_review"] = bool(result["_unresolved"] or result["_auto_generated"])
    return result
