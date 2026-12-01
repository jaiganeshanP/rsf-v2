"""Intelligent, deterministic CV extraction with canonical skill normalization and evidence."""

from __future__ import annotations

import hashlib
import re
from typing import Any
from sqlalchemy.orm import Session

from app.services.skill_normalizer import resolve_canonical_skill as normalize_skill_name

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)?\d{3}[\s.-]?\d{4}")
_URL_RE = re.compile(r"https?://[^\s,;)>]+", re.IGNORECASE)
_YEARS_RE = re.compile(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)?", re.IGNORECASE)

_SECTION_HEADERS = {
    "education": re.compile(r"^\s*(education|academic\s+background|qualifications)\s*:?\s*$", re.IGNORECASE),
    "experience": re.compile(r"^\s*(experience|work\s+experience|employment\s+history|professional\s+experience)\s*:?\s*$", re.IGNORECASE),
    "skills": re.compile(r"^\s*(skills|technical\s+skills|core\s+competencies|technologies)\s*:?\s*$", re.IGNORECASE),
    "projects": re.compile(r"^\s*(projects|academic\s+projects|key\s+projects)\s*:?\s*$", re.IGNORECASE),
    "internships": re.compile(r"^\s*(internships|internship\s+experience)\s*:?\s*$", re.IGNORECASE),
    "certifications": re.compile(r"^\s*(certifications|certificates|licenses)\s*:?\s*$", re.IGNORECASE),
    "achievements": re.compile(r"^\s*(achievements|awards|honors|accomplishments)\s*:?\s*$", re.IGNORECASE),
    "summary": re.compile(r"^\s*(summary|professional\s+summary|career\s+objective|objective|profile)\s*:?\s*$", re.IGNORECASE),
}

_COMMON_SKILLS = [
    "Python", "JavaScript", "TypeScript", "React", "Next.js", "Node.js", "FastAPI", "Django",
    "PostgreSQL", "SQL", "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Git", "CI/CD",
    "Java", "Spring Boot", "C++", "Go", "Rust", "HTML", "CSS", "Tailwind CSS",
    "Machine Learning", "Deep Learning", "Data Analysis", "Pandas", "NumPy", "PyTorch",
    "TensorFlow", "Power BI", "Tableau", "Excel", "Agile", "Scrum", "REST API", "GraphQL",
    "Redis", "Kafka", "Linux", "Terraform", "Playwright", "Pytest",
]


def compute_file_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _split_sections(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {"header": []}
    current = "header"
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        matched_section = None
        for sec_name, pattern in _SECTION_HEADERS.items():
            if pattern.match(line):
                matched_section = sec_name
                break
        if matched_section:
            current = matched_section
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)
    return sections


def _extract_skills_with_evidence(text: str, sections: dict[str, list[str]]) -> list[dict[str, Any]]:
    candidates: list[str] = []
    for line in sections.get("skills", []):
        parts = re.split(r"[,|•·;/]+", line)
        for p in parts:
            cleaned = p.strip(" -:\t")
            if 1 < len(cleaned) <= 45:
                candidates.append(cleaned)

    text_lower = text.lower()
    for skill in _COMMON_SKILLS:
        if re.search(rf"\b{re.escape(skill.lower())}\b", text_lower):
            candidates.append(skill)

    seen_canonical: dict[str, dict[str, Any]] = {}
    for raw_skill in candidates:
        norm = normalize_skill_name(raw_skill)
        canonical_name = norm.canonical_name if hasattr(norm, "canonical_name") else str(norm)
        canonical_id = canonical_name.lower().replace(" ", "_").replace(".", "_")
        if canonical_id not in seen_canonical:
            seen_canonical[canonical_id] = {
                "canonical_id": canonical_id,
                "name": canonical_name,
                "raw_mentions": [raw_skill],
                "evidence": f"Mentioned in CV: '{raw_skill}'",
                "verified": False,
                "review_required": True,
            }
        else:
            if raw_skill not in seen_canonical[canonical_id]["raw_mentions"]:
                seen_canonical[canonical_id]["raw_mentions"].append(raw_skill)

    return list(seen_canonical.values())


def extract_structured_cv(text: str, db: Session | None = None) -> dict[str, Any]:
    """Deterministically extract structured CV fields with evidence and canonical skill IDs."""
    sections = _split_sections(text)
    header_lines = sections.get("header", [])

    email_match = _EMAIL_RE.search(text)
    phone_match = _PHONE_RE.search(text)
    urls = list(dict.fromkeys(_URL_RE.findall(text)))

    full_name = ""
    for line in header_lines[:4]:
        if "@" not in line and "http" not in line.lower() and not _PHONE_RE.search(line):
            if 2 <= len(line.split()) <= 5:
                full_name = line
                break

    years_matches = [float(m.group(1)) for m in _YEARS_RE.finditer(text)]
    years_of_experience = max(years_matches) if years_matches else (
        float(len(sections.get("experience", []))) * 0.5 if sections.get("experience") else 0.0
    )

    exp_lines = sections.get("experience", [])
    job_titles: list[str] = []
    responsibilities: list[str] = []
    employment_history: list[dict[str, Any]] = []
    for line in exp_lines:
        if line.startswith(("-", "•", "*")):
            responsibilities.append(line.lstrip("-•* ").strip())
        elif len(line) < 90:
            job_titles.append(line)
            employment_history.append({
                "title": line,
                "company": "",
                "duration": "",
                "responsibilities": [],
                "evidence": line,
            })

    skills = _extract_skills_with_evidence(text, sections)

    return {
        "personal_info": {
            "full_name": full_name,
            "email": email_match.group(0) if email_match else "",
            "phone": phone_match.group(0) if phone_match else "",
            "location": "",
        },
        "summary": " ".join(sections.get("summary", [])),
        "education": [{"entry": line, "evidence": line} for line in sections.get("education", [])],
        "skills": skills,
        "previous_job_titles": list(dict.fromkeys(job_titles)),
        "employment_history": employment_history,
        "years_of_experience": round(years_of_experience, 1),
        "responsibilities": responsibilities,
        "projects": [{"entry": line, "evidence": line} for line in sections.get("projects", [])],
        "internships": [{"entry": line, "evidence": line} for line in sections.get("internships", [])],
        "certifications": [{"entry": line, "evidence": line} for line in sections.get("certifications", [])],
        "achievements": [{"entry": line, "evidence": line} for line in sections.get("achievements", [])],
        "portfolio_links": urls,
        "verified": False,
        "review_required": True,
    }
