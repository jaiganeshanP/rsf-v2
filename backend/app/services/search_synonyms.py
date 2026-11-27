from __future__ import annotations

import re
from typing import Any

# Reusable keyword/abbreviation synonym dictionary.
# Adding a new abbreviation or synonym requires only adding an entry here.
KEYWORD_SYNONYMS: dict[str, tuple[str, ...]] = {
    "jr": ("jr", "jr.", "junior", "associate"),
    "jr.": ("jr", "jr.", "junior", "associate"),
    "junior": ("junior", "jr", "jr.", "associate"),
    "associate": ("associate", "junior", "jr"),
    "sr": ("sr", "sr.", "senior"),
    "sr.": ("sr", "sr.", "senior"),
    "senior": ("senior", "sr", "sr."),
    "lead": ("lead", "team lead", "technical lead", "tech lead", "tl"),
    "tl": ("tl", "team lead", "tech lead", "technical lead"),
    "team lead": ("team lead", "tech lead", "technical lead", "tl", "lead"),
    "tech lead": ("tech lead", "team lead", "technical lead", "tl", "lead"),
    "technical lead": ("technical lead", "tech lead", "team lead", "tl", "lead"),
    "mgr": ("mgr", "manager", "management"),
    "manager": ("manager", "mgr", "management"),
    "management": ("management", "manager", "mgr"),
    "dev": ("dev", "developer", "development"),
    "developer": ("developer", "dev", "development"),
    "development": ("development", "developer", "dev"),
    "eng": ("eng", "engineer", "engineering"),
    "engineer": ("engineer", "eng", "engineering"),
    "engineering": ("engineering", "engineer", "eng"),
    "qa": ("qa", "quality assurance", "tester", "testing", "quality"),
    "quality assurance": ("quality assurance", "qa", "tester", "testing"),
    "tester": ("tester", "qa", "quality assurance", "testing"),
    "ba": ("ba", "business analyst"),
    "business analyst": ("business analyst", "ba"),
    "pm": ("pm", "project manager", "product manager"),
    "project manager": ("project manager", "pm"),
    "product manager": ("product manager", "pm"),
    "intern": ("intern", "internship", "trainee"),
    "internship": ("internship", "intern", "trainee"),
    "trainee": ("trainee", "intern", "internship"),
    "fresher": ("fresher", "entry level", "entry-level", "graduate", "junior"),
    "entry level": ("entry level", "entry-level", "fresher", "graduate", "junior"),
    "graduate": ("graduate", "fresher", "entry level", "junior"),
    "front-end developer": ("front-end developer", "frontend developer", "frontend dev", "front-end dev", "ui developer", "frontend"),
    "frontend developer": ("frontend developer", "front-end developer", "frontend dev", "front-end dev", "ui developer", "frontend"),
    "front-end": ("front-end", "frontend"),
    "frontend": ("frontend", "front-end"),
    "full stack": ("full stack", "full stack developer", "fullstack", "full-stack", "fsd"),
    "fullstack": ("fullstack", "full stack", "full stack developer", "full-stack", "fsd"),
    "full-stack": ("full-stack", "full stack", "full stack developer", "fullstack", "fsd"),
    "fsd": ("fsd", "full stack developer", "fullstack developer", "full stack", "full-stack"),
    "office staff": ("office staff", "office administrator", "administrative staff", "office assistant", "office clerk", "admin staff"),
    "c#": ("c#", "c-sharp", "csharp", ".net", "dotnet", ".net developer"),
    "csharp": ("csharp", "c#", "c-sharp", ".net", "dotnet", ".net developer"),
    "c-sharp": ("c-sharp", "c#", "csharp", ".net", "dotnet", ".net developer"),
    ".net": (".net", "dotnet", "dot net", "dot-net", "c#", ".net developer"),
    "dotnet": ("dotnet", ".net", "dot net", "dot-net", "c#", "dotnet developer", ".net developer"),
    "dot net": ("dot net", ".net", "dotnet", "dot-net", "c#", ".net developer"),
    "dot-net": ("dot-net", ".net", "dotnet", "dot net", "c#", ".net developer"),
    ".net developer": (".net developer", "dotnet developer", "dot net developer", "c# developer", ".net engineer"),
    "dotnet developer": ("dotnet developer", ".net developer", "dot net developer", "c# developer"),
    "sdet": ("sdet", "software development engineer in test", "qa automation engineer", "test automation engineer", "qa engineer", "qa"),
    "aml": ("aml", "anti-money laundering", "aml analyst", "compliance analyst", "kyc"),
    "anti-money laundering": ("anti-money laundering", "aml", "aml analyst", "kyc", "compliance"),
    "kyc": ("kyc", "know your customer", "aml", "compliance"),
    "be": ("be", "b.e.", "bachelor of engineering"),
    "bachelor of engineering": ("bachelor of engineering", "be", "b.e."),
    "mca": ("mca", "master of computer applications"),
    "master of computer applications": ("master of computer applications", "mca"),
    "k8s": ("k8s", "kubernetes"),
    "kubernetes": ("kubernetes", "k8s"),
    "js": ("js", "javascript"),
    "javascript": ("javascript", "js"),
    "ts": ("ts", "typescript"),
    "typescript": ("typescript", "ts"),
    "ml": ("ml", "machine learning"),
    "machine learning": ("machine learning", "ml"),
    "bi": ("bi", "business intelligence"),
    "business intelligence": ("business intelligence", "bi"),
    "sre": ("sre", "site reliability engineer", "site reliability"),
    "managing dir": ("managing dir", "managing director", "md", "executive director"),
    "managing dir.": ("managing dir.", "managing dir", "managing director", "md"),
    "managing director": ("managing director", "managing dir", "md"),
    "md": ("md", "managing director", "managing dir"),
    "cnc": ("cnc", "cnc machine operator", "cnc machinist", "g-code"),
    "alaignment": ("alaignment", "alignment", "wheel alignment", "wheel alignment technician"),
    "wheel alaignment": ("wheel alaignment", "wheel alignment", "wheel alignment technician"),
    "alignment": ("alignment", "wheel alignment technician", "wheel alignment", "camber"),
    "video": ("video", "video editor", "premiere pro", "davinci resolve"),
    "editor": ("editor", "video editor"),
    "hvac": ("hvac", "hvac technician", "refrigeration"),
    "hr": ("hr", "human resources", "hr recruiter", "talent acquisition", "hr executive", "hr generalist"),
    "hr executive": ("hr executive", "hr generalist", "talent acquisition", "hr recruiter"),
    "hr generalist": ("hr generalist", "hr executive", "talent acquisition", "people operations"),
    "sde": ("sde", "software development engineer", "software developer", "software engineer", "swe"),
    "software developer": ("software developer", "software development engineer", "sde", "software engineer", "developer"),
    "software development engineer": ("software development engineer", "software developer", "sde", "software engineer"),
    "software engineer": ("software engineer", "software development engineer", "software developer", "sde"),
    "swe": ("swe", "software development engineer", "software developer", "sde"),
    "py": ("py", "python", "python developer"),
    "py developer": ("py developer", "python developer", "python software engineer"),
    "python developer": ("python developer", "py developer", "python software engineer"),
    "java developer": ("java developer", "java engineer", "java software engineer"),
    "java engineer": ("java engineer", "java developer", "java software engineer"),
    "data analyst": ("data analyst", "business data analyst", "bi analyst"),
    "business data analyst": ("business data analyst", "data analyst", "bi analyst"),
    "ui/ux": ("ui/ux", "ui/ux designer", "product designer", "ux designer", "ui designer"),
    "ui/ux designer": ("ui/ux designer", "product designer", "ui/ux", "ux designer"),
    "product designer": ("product designer", "ui/ux designer", "ux designer"),
    "seo": ("seo", "seo analyst", "seo executive", "seo specialist"),
    "seo analyst": ("seo analyst", "seo specialist", "seo executive"),
    "seo executive": ("seo executive", "seo specialist", "seo analyst"),
    "seo specialist": ("seo specialist", "seo analyst", "seo executive"),
    "accountant": ("accountant", "financial accountant", "staff accountant", "cpa", "bookkeeper"),
    "financial accountant": ("financial accountant", "accountant", "staff accountant", "cpa"),
    "cpa": ("cpa", "certified public accountant", "accountant", "financial accountant"),
    "mechanical engineer": ("mechanical engineer", "design engineer", "cad engineer", "mechanical design engineer"),
    "design engineer": ("design engineer", "mechanical engineer", "mechanical design engineer"),
    "cad engineer": ("cad engineer", "mechanical engineer", "mechanical design engineer"),
    "civil engineer": ("civil engineer", "structural engineer", "site civil engineer"),
    "structural engineer": ("structural engineer", "civil engineer", "staad.pro", "etabs"),
    "rn": ("rn", "registered nurse", "staff nurse"),
    "registered nurse": ("registered nurse", "staff nurse", "rn", "clinical nurse"),
    "cpc": ("cpc", "certified professional coder", "medical coder"),
    "medical coder": ("medical coder", "cpc", "clinical coder"),
    "digital marketing": ("digital marketing", "digital marketing executive", "growth marketer"),
    "digital marketing executive": ("digital marketing executive", "digital marketing", "growth marketer"),
}


def normalize_query(query: str) -> str:
    return re.sub(r"\s+", " ", query.strip().lower())


def _tokenize_with_phrases(norm: str) -> list[str]:
    """Split normalized text into tokens while keeping known multi-word synonym phrases intact."""
    multi_word_keys = sorted(
        (k for k in KEYWORD_SYNONYMS if " " in k),
        key=len,
        reverse=True,
    )
    tokens: list[str] = []
    remaining = norm
    while remaining:
        matched_phrase: str | None = None
        for phrase in multi_word_keys:
            if remaining == phrase or remaining.startswith(f"{phrase} "):
                matched_phrase = phrase
                break
        if matched_phrase is not None:
            tokens.append(matched_phrase)
            remaining = remaining[len(matched_phrase) :].lstrip()
        else:
            word, _, rest = remaining.partition(" ")
            if word:
                tokens.append(word)
            remaining = rest.lstrip()
    return tokens


def expand_search_terms(query: str) -> list[list[str]]:
    """Expand a query into token/phrase synonym groups (AND across groups, OR within group)."""
    norm = normalize_query(query)
    if not norm:
        return []

    if norm in KEYWORD_SYNONYMS:
        terms = list(dict.fromkeys([norm, *KEYWORD_SYNONYMS[norm]]))
        return [terms]

    groups: list[list[str]] = []
    for token in _tokenize_with_phrases(norm):
        expanded = KEYWORD_SYNONYMS.get(token, (token,))
        terms = list(dict.fromkeys([token, *expanded]))
        groups.append(terms)
    return groups


def get_flat_expanded_terms(query: str) -> list[str]:
    seen: list[str] = []
    for group in expand_search_terms(query):
        for term in group:
            if term not in seen:
                seen.append(term)
    return seen


def matches_expanded_terms(searchable_texts: list[str], term_groups: list[list[str]]) -> bool:
    """Return True if every token group matches at least one text in searchable_texts."""
    if not term_groups:
        return True
    combined = " ".join(t.lower() for t in searchable_texts if t)
    for group in term_groups:
        if not any(_term_in_text(term, combined) for term in group):
            return False
    return True


def _term_in_text(term: str, haystack: str) -> bool:
    # For short 2-3 char abbreviations like "be", "ba", "pm", "qa", "jr", "sr", "tl", "ml", "bi", "js", "ts",
    # require word boundaries so "be" doesn't match "developer", while longer phrases match substring.
    if len(term) <= 3 and term.isalpha():
        return bool(re.search(rf"\b{re.escape(term)}\b", haystack))
    return term in haystack


SENIORITY_PREFIX_MAP: dict[str, str] = {
    "sr": "Senior",
    "sr.": "Senior",
    "snr": "Senior",
    "senior": "Senior",
    "jr": "Junior",
    "jr.": "Junior",
    "jnr": "Junior",
    "junior": "Junior",
    "assoc": "Associate",
    "assoc.": "Associate",
    "associate": "Associate",
    "lead": "Lead",
    "principal": "Principal",
    "staff": "Staff",
    "chief": "Chief",
    "intern": "Intern",
    "trainee": "Trainee",
}

COMMON_ROLE_TYPOS: dict[str, str] = {
    # Developer typos
    "develper": "developer",
    "develope": "developer",
    "devloper": "developer",
    "develoepr": "developer",
    "dveloper": "developer",
    "developr": "developer",
    "dev": "developer",
    # Engineer typos
    "enginer": "engineer",
    "engineeer": "engineer",
    "engneer": "engineer",
    "engg": "engineer",
    "eng": "engineer",
    "enginerr": "engineer",
    # Analyst typos
    "analist": "analyst",
    "anlyst": "analyst",
    "analyist": "analyst",
    "analsyt": "analyst",
    # Software typos
    "softwear": "software",
    "softwre": "software",
    "sftware": "software",
    # Manager typos
    "manger": "manager",
    "mngr": "manager",
    "managr": "manager",
    "mgr": "manager",
    # Executive typos
    "executiv": "executive",
    "exceutive": "executive",
    "executve": "executive",
    "exec": "executive",
    # Specialist typos
    "specilaist": "specialist",
    "specialst": "specialist",
    "specalist": "specialist",
    # Architect typos
    "artchitect": "architect",
    "archtect": "architect",
    # Administrator typos
    "administator": "administrator",
    "adminstrator": "administrator",
    # Designer typos
    "desginer": "designer",
    "desinger": "designer",
    "dsigner": "designer",
    # Consultant typos
    "consultent": "consultant",
    "consutant": "consultant",
    # Technician typos
    "technicain": "technician",
    "techician": "technician",
    # Technology names typos & short forms
    "py": "python",
    "pythn": "python",
    "pyton": "python",
    "js": "javascript",
    "javscript": "javascript",
    "ts": "typescript",
    "k8s": "kubernetes",
    "ml": "machine learning",
    "dl": "deep learning",
    "ai": "ai",
    "ui/ux": "ui/ux",
    "ui ux": "ui/ux",
    "ui-ux": "ui/ux",
    "qa": "qa",
    "qc": "qc",
    "seo": "seo",
    "sem": "sem",
    "hr": "hr",
    "cpa": "cpa",
    "cpc": "cpc",
    "rn": "rn",
    "ba": "business analyst",
    "bi": "business intelligence",
}

ACRONYM_CASINGS: tuple[str, ...] = (
    "UI/UX", "QA", "QC", "SEO", "SEM", "HR", "AI", "ML", "DL", "BI", "BA",
    "CPA", "CPC", "RN", "CAD", "FEA", "ERP", "CRM", "SRE", "DevOps", "CI/CD",
)


def clean_and_correct_role_title(raw_role: str) -> dict[str, Any]:
    """Clean typos, normalize abbreviations, extract seniority, and return canonical role details."""
    raw = raw_role.strip()
    if not raw:
        return {
            "original_input": raw,
            "corrected_title": raw,
            "canonical_role": raw,
            "seniority": None,
            "was_corrected": False,
            "corrections": [],
        }

    words = raw.split()
    seniority: str | None = None
    first_clean = words[0].lower().rstrip(".")
    if first_clean in SENIORITY_PREFIX_MAP:
        seniority = SENIORITY_PREFIX_MAP[first_clean]
        core_words = words[1:]
    elif words[0].lower() in SENIORITY_PREFIX_MAP:
        seniority = SENIORITY_PREFIX_MAP[words[0].lower()]
        core_words = words[1:]
    else:
        core_words = words

    corrected_words: list[str] = []
    corrections: list[str] = []
    for w in core_words:
        w_lower = w.lower()
        if w_lower in COMMON_ROLE_TYPOS:
            corrected = COMMON_ROLE_TYPOS[w_lower]
            if corrected.lower() != w_lower:
                corrections.append(f"'{w}' -> '{corrected}'")
            corrected_words.append(corrected)
        else:
            corrected_words.append(w)

    core_title = " ".join(corrected_words).title()
    for acr in ACRONYM_CASINGS:
        core_title = re.sub(rf"\b{re.escape(acr)}\b", acr, core_title, flags=re.IGNORECASE)

    if seniority:
        corrected_title = f"{seniority} {core_title}"
    else:
        corrected_title = core_title

    was_corrected = (corrected_title.lower() != raw.lower()) or bool(corrections)
    return {
        "original_input": raw,
        "corrected_title": corrected_title,
        "canonical_role": core_title,
        "seniority": seniority,
        "was_corrected": was_corrected,
        "corrections": corrections,
    }


def lemmatize_role_term(term: str) -> str:
    """Deterministic normalized and lemmatized fallback for occupational role matching."""
    norm = normalize_query(term)
    words = norm.split()
    lemmatized = []
    for w in words:
        if w.endswith("ies") and len(w) > 4:
            lemmatized.append(w[:-3] + "y")
        elif w.endswith("s") and not w.endswith("ss") and len(w) > 3:
            lemmatized.append(w[:-1])
        else:
            lemmatized.append(w)
    return " ".join(lemmatized)



