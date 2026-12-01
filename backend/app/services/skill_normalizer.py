"""Skill normalization, alias resolution, and deduplication for CV extraction."""

from __future__ import annotations

import hashlib
import re
from typing import Iterable

# Canonical alias map (lowercase normalized key -> canonical display name)
# Distinct skills such as Java vs JavaScript, SQL vs PostgreSQL, React vs React Native
# are intentionally kept separate.
SKILL_ALIASES: dict[str, str] = {
    "js": "JavaScript",
    "javascript": "JavaScript",
    "ecmascript": "JavaScript",
    "java": "Java",
    "ts": "TypeScript",
    "typescript": "TypeScript",
    "py": "Python",
    "python": "Python",
    "python3": "Python",
    "react": "React",
    "reactjs": "React",
    "react.js": "React",
    "react native": "React Native",
    "react-native": "React Native",
    "sql": "SQL",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "psql": "PostgreSQL",
    "k8s": "Kubernetes",
    "kubernetes": "Kubernetes",
    "fastapi": "FastAPI",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "html": "HTML",
    "html5": "HTML",
    "css": "CSS",
    "css3": "CSS",
    "docker": "Docker",
    "aws": "AWS",
}

_SPLIT_RE = re.compile(r"\s*(?:/|,|&|\band\b|\|)\s*", re.IGNORECASE)
_WHITESPACE_RE = re.compile(r"\s+")


def compute_resume_hash(content: bytes) -> str:
    """Return deterministic SHA-256 hash for idempotent resume processing."""
    return hashlib.sha256(content).hexdigest()


def normalize_skill_token(raw: str) -> str:
    """Normalize whitespace and punctuation while preserving meaningful dots/pluses."""
    cleaned = _WHITESPACE_RE.sub(" ", raw.strip())
    cleaned = cleaned.strip(".;:-_()[]{}")
    return cleaned


def decompose_compound_skill(raw: str) -> list[str]:
    """Split compound skill strings like 'Python / FastAPI' or 'HTML, CSS & JS'."""
    parts = [normalize_skill_token(p) for p in _SPLIT_RE.split(raw)]
    return [p for p in parts if p]


def resolve_canonical_skill(token: str) -> str:
    """Resolve a single normalized token to its canonical skill name."""
    key = normalize_skill_token(token).lower()
    if key in SKILL_ALIASES:
        return SKILL_ALIASES[key]
    return normalize_skill_token(token)


def deduplicate_skills(raw_skills: Iterable[str]) -> list[str]:
    """Decompose, normalize, map aliases, and deduplicate skills preserving order."""
    seen: set[str] = set()
    result: list[str] = []
    for item in raw_skills:
        if not item or not item.strip():
            continue
        for part in decompose_compound_skill(item):
            canonical = resolve_canonical_skill(part)
            key = canonical.lower()
            if key and key not in seen:
                seen.add(key)
                result.append(canonical)
    return result
