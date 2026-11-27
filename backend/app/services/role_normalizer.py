"""Role title, variant spelling, abbreviation, and seniority normalizer.

Ported from the Skillprint reference implementation (`src/server/terms.ts` and
`src/server/modules/roleFallback.ts`) so equivalent surface forms (.NET / dotnet,
C# / csharp, front-end / frontend, ML / Machine Learning, BI / Business Intelligence,
US/UK spellings) resolve deterministically while guarding seniority boundaries.
"""
from __future__ import annotations

import re
from functools import lru_cache

# 59 variant spelling / notation groups ported from Skillprint terms.ts
VARIANTS: tuple[tuple[str, ...], ...] = (
    # Programming / notation
    ("c#", "csharp", "c sharp"),
    ("c++", "cpp", "c plus plus"),
    (".net", "dotnet", "dot net"),
    ("f#", "fsharp"),
    ("node.js", "nodejs", "node js"),
    ("next.js", "nextjs", "next js"),
    ("vue.js", "vuejs", "vue js"),
    ("react.js", "reactjs", "react js", "react"),
    ("angular.js", "angularjs"),
    ("ci/cd", "cicd", "ci cd"),
    ("ui/ux", "ui ux", "ui-ux"),
    ("r&d", "r and d"),
    ("b2b", "b to b"),
    ("b2c", "b to c"),
    # Compound words often hyphenated, spaced, or joined
    ("full-stack", "fullstack", "full stack"),
    ("front-end", "frontend", "front end"),
    ("back-end", "backend", "back end"),
    ("e-commerce", "ecommerce", "e commerce"),
    ("e-learning", "elearning"),
    ("devsecops", "dev sec ops", "dev-sec-ops"),
    ("finops", "fin ops", "fin-ops"),
    ("mlops", "ml ops", "ml-ops"),
    ("dataops", "data ops", "data-ops"),
    ("cyber-security", "cybersecurity", "cyber security"),
    ("micro-services", "microservices", "micro services"),
    ("real-time", "realtime", "real time"),
    ("cross-functional", "crossfunctional", "cross functional"),
    ("decision-making", "decisionmaking", "decision making"),
    ("problem-solving", "problemsolving", "problem solving"),
    ("on-boarding", "onboarding"),
    ("multi-cloud", "multicloud", "multi cloud"),
    ("co-pilot", "copilot"),
    # US / UK spelling variants
    ("modelling", "modeling"),
    ("visualisation", "visualization"),
    ("visualisations", "visualizations"),
    ("optimisation", "optimization"),
    ("optimising", "optimizing"),
    ("analyse", "analyze"),
    ("analysing", "analyzing"),
    ("analytics", "analysis"),
    ("standardisation", "standardization"),
    ("standardising", "standardizing"),
    ("prioritisation", "prioritization"),
    ("prioritising", "prioritizing"),
    ("organisation", "organization"),
    ("organisational", "organizational"),
    ("authorisation", "authorization"),
    ("virtualisation", "virtualization"),
    ("containerisation", "containerization"),
    ("anonymisation", "anonymization"),
    ("tokenisation", "tokenization"),
    ("initialisation", "initialization"),
    ("synchronisation", "synchronization"),
    ("behaviour", "behavior"),
    ("behavioural", "behavioral"),
    ("defence", "defense"),
    ("catalogue", "catalog"),
    ("programme", "program"),
    ("centre", "center"),
    ("labour", "labor"),
    ("colour", "color"),
    # Plurals / inflections that differ meaningfully in matching
    ("kubernetes", "k8s"),
    ("postgresql", "postgres"),
    ("javascript", "js"),
    ("typescript", "ts"),
)

_VARIANT_GROUPS_LIST: list[list[str]] = [
    [re.sub(r"\s+", " ", s.strip().lower()) for s in group]
    for group in VARIANTS
]

_CANONICAL_VARIANT_MAP: dict[str, str] = {}
_TERM_TO_SYNONYMS: dict[str, list[str]] = {}
for _group in _VARIANT_GROUPS_LIST:
    _canon = _group[0]
    for _term in _group:
        _CANONICAL_VARIANT_MAP.setdefault(_term, _canon)
        _TERM_TO_SYNONYMS[_term] = _group

# Safe role word/abbreviation expansions ported from Skillprint ABBREV + domain terms
ROLE_WORD_ABBREV: dict[str, str] = {
    "sr": "senior",
    "snr": "senior",
    "jr": "junior",
    "jnr": "junior",
    "eng": "engineer",
    "engg": "engineer",
    "dev": "developer",
    "mgr": "manager",
    "mngr": "manager",
    "assoc": "associate",
    "asst": "assistant",
    "dir": "director",
    "vp": "vice president",
    "svp": "senior vice president",
    "evp": "executive vice president",
    "avp": "assistant vice president",
    "exec": "executive",
    "ops": "operations",
    "admin": "administrator",
    "arch": "architect",
    "tech": "technical",
    "bi": "business intelligence",
    "ml": "machine learning",
    "dl": "deep learning",
    "ai": "artificial intelligence",
    "swe": "software engineer",
    "sde": "software development engineer",
    "qa": "quality assurance",
    "qe": "quality engineer",
    "pm": "project manager",
    "ba": "business analyst",
    "hr": "human resources",
    "hrbp": "human resources business partner",
    "ux": "user experience",
    "ui": "user interface",
    "db": "database",
    "dba": "database administrator",
    "infra": "infrastructure",
    "sec": "security",
    "infosec": "information security",
    "appsec": "application security",
    "sysadmin": "systems administrator",
    "sysops": "systems operations",
    "netops": "network operations",
    "dotnet": ".net",
    "csharp": "c#",
}

# Ranked seniority prefixes for level-bounded matching (ported from Skillprint roleFallback.ts)
SENIORITY_RANK: dict[str, int] = {
    "intern": 1,
    "trainee": 1,
    "apprentice": 1,
    "graduate": 1,
    "fresher": 1,
    "entry level": 1,
    "junior": 2,
    "jr": 2,
    "associate": 2,
    "assistant": 2,
    "i": 2,
    "mid-level": 3,
    "mid": 3,
    "ii": 3,
    "senior": 4,
    "sr": 4,
    "iii": 4,
    "lead": 5,
    "team lead": 5,
    "staff": 6,
    "iv": 6,
    "principal": 7,
    "distinguished": 8,
    "fellow": 8,
    "manager": 5,
    "director": 6,
    "vice president": 7,
    "vp": 7,
    "chief": 8,
    "head": 7,
}

_PROTECTED_MULTI_TOKEN_PHRASES: tuple[tuple[str, str], ...] = (
    ("c#", "csharp_tok"),
    ("c++", "cpp_tok"),
    (".net", "dotnet_tok"),
    ("f#", "fsharp_tok"),
    ("ui/ux", "uiux_tok"),
    ("ci/cd", "cicd_tok"),
    ("r&d", "rnd_tok"),
    ("dot net", "dotnet_tok"),
    ("c sharp", "csharp_tok"),
    ("c plus plus", "cpp_tok"),
)

_RESTORE_PROTECTED_TOKENS: dict[str, str] = {
    "csharp_tok": "c#",
    "cpp_tok": "c++",
    "dotnet_tok": ".net",
    "fsharp_tok": "f#",
    "uiux_tok": "ui/ux",
    "cicd_tok": "ci/cd",
    "rnd_tok": "r&d",
}


def canonical_spelling(phrase: str) -> str:
    """Return canonical Skillprint spelling for a phrase if present in VARIANTS."""
    norm = re.sub(r"\s+", " ", (phrase or "").strip().lower())
    return _CANONICAL_VARIANT_MAP.get(norm, norm)


def spellings_of(phrase: str) -> list[str]:
    """Return all equivalent spelling forms for a phrase."""
    norm = re.sub(r"\s+", " ", (phrase or "").strip().lower())
    return list(_TERM_TO_SYNONYMS.get(norm, [norm]))


def _clean_special_tokens(text: str) -> str:
    s = (text or "").strip().lower()
    # Strip trailing/parenthetical abbreviations or location clutter when normalizing keys only
    for src, marker in _PROTECTED_MULTI_TOKEN_PHRASES:
        s = re.sub(rf"(?<![a-z0-9]){re.escape(src)}(?![a-z0-9])", f" {marker} ", s)
    s = re.sub(r"[^a-z0-9_]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    for marker, restored in _RESTORE_PROTECTED_TOKENS.items():
        s = s.replace(marker, restored)
    return s


@lru_cache(maxsize=8192)
def title_key(title: str) -> str:
    """Deterministic key preserving token meaning and special symbols (.net, c#, c++)."""
    cleaned = _clean_special_tokens(title)
    if not cleaned:
        return ""
    # Replace compound variant phrases greedily (longest first)
    for group in _VARIANT_GROUPS_LIST:
        canon = group[0]
        for alt in group[1:]:
            if " " in alt or "-" in alt or "." in alt or "/" in alt:
                cleaned = re.sub(rf"(?<![a-z0-9]){re.escape(alt)}(?![a-z0-9])", canon, cleaned)
    tokens = cleaned.split()
    out: list[str] = []
    for tok in tokens:
        t = _CANONICAL_VARIANT_MAP.get(tok, tok)
        out.append(t)
    return " ".join(out)


@lru_cache(maxsize=8192)
def variant_key(title: str) -> str:
    """Expanded variant key normalizing safe abbreviations + multi-word variants (Skillprint variantKey)."""
    tk = title_key(title)
    if not tk:
        return ""
    tokens = tk.split()
    expanded: list[str] = []
    for tok in tokens:
        rep = ROLE_WORD_ABBREV.get(tok, tok)
        rep = _CANONICAL_VARIANT_MAP.get(rep, rep)
        expanded.extend(rep.split())
    # Second pass compound collapse
    joined = " ".join(expanded)
    for group in _VARIANT_GROUPS_LIST:
        canon = group[0]
        for alt in group[1:]:
            joined = re.sub(rf"(?<![a-z0-9]){re.escape(alt)}(?![a-z0-9])", canon, joined)
    return re.sub(r"\s+", " ", joined).strip()


def tokenize_variants(text: str) -> set[str]:
    """Return normalized variant tokens for a text string."""
    tk = title_key(text)
    vk = variant_key(text)
    tokens = set(tk.split()) | set(vk.split())
    return {t for t in tokens if t}


def title_rank(title: str) -> int:
    """Infer seniority rank (0=unspecified/standard, 1=intern..8=executive)."""
    tk = title_key(title)
    vk = variant_key(title)
    rank = 0
    for phrase, r in SENIORITY_RANK.items():
        if re.search(rf"(?<![a-z0-9]){re.escape(phrase)}(?![a-z0-9])", vk) or re.search(
            rf"(?<![a-z0-9]){re.escape(phrase)}(?![a-z0-9])", tk
        ):
            rank = max(rank, r)
    return rank


def strip_seniority_tokens(title: str) -> str:
    """Return variant_key without leading/trailing seniority markers."""
    vk = variant_key(title)
    tokens = [t for t in vk.split() if t not in SENIORITY_RANK]
    return " ".join(tokens).strip()


def same_role(query: str, candidate: str) -> bool:
    """True when query and candidate refer to the same role at a compatible seniority level."""
    q_tk = title_key(query)
    c_tk = title_key(candidate)
    if not q_tk or not c_tk:
        return False
    if q_tk == c_tk:
        return True
    q_vk = variant_key(query)
    c_vk = variant_key(candidate)
    q_rank = title_rank(query)
    c_rank = title_rank(candidate)
    if q_vk == c_vk:
        return abs(q_rank - c_rank) <= 0
    # Allow explicit abbreviation match ONLY when ranks are identical (e.g. neither has extra Senior/Staff prefix)
    if strip_seniority_tokens(query) == strip_seniority_tokens(candidate) and q_rank == c_rank:
        return True
    return False

