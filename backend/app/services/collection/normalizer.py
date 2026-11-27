from __future__ import annotations

import hashlib
import re
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DataSource, ExtractedRecord, NormalizedData
from app.services.collection.classifier import classify_job_description
from app.services.collection.security import redact_pii
from app.services.validator import normalize_skill_name

_TRACKING_QUERY_PREFIXES = ("utm_", "fbclid", "gclid", "mc_cid", "mc_eid", "ref", "trk")
_COMPANY_SUFFIX_RE = re.compile(
    r",?\s*\b(?:inc\.?|incorporated|llc|ltd\.?|limited|pvt\.?\s*ltd\.?|corp\.?|corporation|gmbh|plc|s\.a\.?)\b\.?",
    re.IGNORECASE,
)

COUNTRY_ALIASES: dict[str, str] = {
    "us": "United States",
    "usa": "United States",
    "u.s.": "United States",
    "united states": "United States",
    "united states of america": "United States",
    "uk": "United Kingdom",
    "gb": "United Kingdom",
    "united kingdom": "United Kingdom",
    "england": "United Kingdom",
    "in": "India",
    "ind": "India",
    "india": "India",
    "de": "Germany",
    "germany": "Germany",
    "deutschland": "Germany",
    "fr": "France",
    "france": "France",
    "sg": "Singapore",
    "singapore": "Singapore",
    "au": "Australia",
    "australia": "Australia",
    "ca": "Canada",
    "canada": "Canada",
    "ae": "United Arab Emirates",
    "uae": "United Arab Emirates",
    "nl": "Netherlands",
    "netherlands": "Netherlands",
    "jp": "Japan",
    "japan": "Japan",
    "glb": "Global",
    "global": "Global",
    "remote": "Global",
}

ROLE_CANONICAL_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bseo\b|\bsearch engine opt", re.I), "SEO Analyst"),
    (re.compile(r"\bwindows\b.*\badmin|\bsystems?\s+admin.*windows", re.I), "Windows Administrator"),
    (re.compile(r"\blinux\b.*\badmin|\bsystems?\s+admin.*linux", re.I), "Linux Administrator"),
    (re.compile(r"\bjava\b.*\bdev|\bspring\s+boot\b", re.I), "Java Developer"),
    (re.compile(r"\bfinancial\s+data\s+analyst\b", re.I), "Financial Data Analyst"),
    (re.compile(r"\bdata\s+analyst\b", re.I), "Data Analyst"),
    (re.compile(r"\bbackend\s+(?:developer|engineer)\b", re.I), "Backend Developer"),
    (re.compile(r"\bpython\s+(?:developer|engineer)\b", re.I), "Python Developer"),
    (re.compile(r"\bdevops\s+engineer\b|\bsite\s+reliability\b", re.I), "DevOps Engineer"),
)


def canonicalize_url(raw_url: str) -> str:
    parsed = urlparse(raw_url.strip())
    scheme = (parsed.scheme or "https").lower()
    netloc = parsed.netloc.lower()
    if netloc.startswith("www."):
        netloc = netloc[4:]
    path = re.sub(r"/+", "/", parsed.path or "/").rstrip("/") or "/"
    filtered_q = [
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=False)
        if not any(k.lower().startswith(p) for p in _TRACKING_QUERY_PREFIXES)
    ]
    query = urlencode(sorted(filtered_q))
    return urlunparse((scheme, netloc, path, "", query, ""))


def clean_text(val: str | None) -> str | None:
    if not val:
        return None
    cleaned = re.sub(r"\s+", " ", val).strip()
    return cleaned or None


def normalize_company_name(raw_company: str | None) -> str | None:
    cleaned = clean_text(raw_company)
    if not cleaned:
        return None
    stripped = _COMPANY_SUFFIX_RE.sub("", cleaned).strip(" ,.-")
    return stripped or cleaned


def normalize_country_name(raw_country: str | None, raw_location: str | None = None) -> str:
    for candidate in (raw_country, raw_location):
        if not candidate:
            continue
        c = clean_text(candidate) or ""
        if c.lower() in COUNTRY_ALIASES:
            return COUNTRY_ALIASES[c.lower()]
        for token in reversed([p.strip() for p in re.split(r"[,/|()-]", c) if p.strip()]):
            if token.lower() in COUNTRY_ALIASES:
                return COUNTRY_ALIASES[token.lower()]
    return clean_text(raw_country) or "Global"


def canonicalize_role_title(raw_title: str | None) -> str | None:
    cleaned = clean_text(raw_title)
    if not cleaned:
        return None
    for pattern, canonical in ROLE_CANONICAL_PATTERNS:
        if pattern.search(cleaned):
            return canonical
    # Strip seniority prefixes cleanly while keeping original in raw_title
    base = re.sub(r"^(?:senior|sr\.?|junior|jr\.?|lead|principal|fresher)\s+", "", cleaned, flags=re.I)
    return base.strip() or cleaned


def compute_dedup_signature(
    *,
    canonical_role: str | None,
    normalized_company: str | None,
    normalized_country: str,
    posted_date_iso: str | None,
    canonical_url: str,
) -> str:
    if canonical_role and normalized_company:
        key = "|".join(
            [
                canonical_role.lower(),
                normalized_company.lower(),
                normalized_country.lower(),
                posted_date_iso or "undated",
            ]
        )
    else:
        key = canonical_url.lower()
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def normalize_and_deduplicate_record(
    db: Session,
    *,
    record: ExtractedRecord,
    extracted: dict[str, Any],
    source_country_code: str,
    source_name: str | None = None,
    pii_minimization: bool = True,
) -> NormalizedData:
    """Clean, standardize, PII-minimize, validate & detect duplicates preserving all 25 normalized fields."""
    raw_title = clean_text(extracted.get("title"))
    norm_title = re.sub(r"\s+", " ", raw_title).strip() if raw_title else None
    
    # Run classification against internal reference taxonomy
    raw_desc = extracted.get("description") or record.raw_text_excerpt or ""
    classified = classify_job_description(
        job_title=raw_title,
        job_description=raw_desc,
        company=extracted.get("company"),
        default_industry=extracted.get("industry"),
    )

    canonical_role = classified.canonical_role or canonicalize_role_title(raw_title)

    raw_company = clean_text(extracted.get("company"))
    norm_company = normalize_company_name(raw_company)

    raw_country = clean_text(extracted.get("country")) or source_country_code
    raw_location = clean_text(extracted.get("location"))
    norm_country = normalize_country_name(raw_country, raw_location)
    norm_location = raw_location or norm_country

    posted_date = extracted.get("posted_date_parsed")
    date_valid = bool(extracted.get("date_is_valid"))

    norm_skills: list[str] = []
    seen_sk: set[str] = set()
    for sk in (extracted.get("skills") or []) + classified.mandatory_skills + classified.preferred_skills + classified.frameworks_and_tools:
        canonical = normalize_skill_name(str(sk))
        if canonical and canonical.lower() not in seen_sk:
            seen_sk.add(canonical.lower())
            norm_skills.append(canonical)

    pii_redacted = False
    if pii_minimization:
        clean_excerpt, changed = redact_pii(record.raw_text_excerpt)
        if changed:
            record.raw_text_excerpt = clean_excerpt
            pii_redacted = True

    dedup_sig = compute_dedup_signature(
        canonical_role=canonical_role,
        normalized_company=norm_company,
        normalized_country=norm_country,
        posted_date_iso=posted_date.isoformat() if posted_date else None,
        canonical_url=record.canonical_url,
    )
    record.dedup_signature = dedup_sig

    # Duplicate check against earlier non-duplicate records
    prior = db.execute(
        select(ExtractedRecord)
        .where(
            ExtractedRecord.id != record.id,
            ExtractedRecord.is_duplicate.is_(False),
            (
                (ExtractedRecord.content_hash == record.content_hash)
                | (ExtractedRecord.canonical_url == record.canonical_url)
                | (ExtractedRecord.dedup_signature == dedup_sig)
            ),
        )
        .order_by(ExtractedRecord.id.asc())
        .limit(1)
    ).scalar_one_or_none()

    if prior is not None:
        record.is_duplicate = True
        record.duplicate_of_record_id = prior.id

    validation_errors: list[str] = []
    if not raw_title:
        validation_errors.append("Missing role/content title.")
    if not norm_skills:
        validation_errors.append("No verifiable skills or domain keywords extracted.")
    if posted_date is not None and not date_valid:
        validation_errors.append("Extracted date failed validation range check.")

    validation_status = "Validated" if not validation_errors else "Needs Review"

    # Parse salary numbers
    salary_raw = extracted.get("salary")
    sal_min = None
    sal_max = None
    currency = None
    if isinstance(salary_raw, dict):
        sal_min = salary_raw.get("min") or salary_raw.get("salary_min")
        sal_max = salary_raw.get("max") or salary_raw.get("salary_max")
        currency = salary_raw.get("currency")
    elif isinstance(salary_raw, str):
        cur_match = re.search(r"(\$|€|£|₹|[A-Z]{3})", salary_raw)
        if cur_match:
            currency = cur_match.group(1)
        num_matches = [float(n.replace(",", "")) for n in re.findall(r"\b\d{1,3}(?:,\d{3})*(?:\.\d+)?\b", salary_raw)]
        if len(num_matches) >= 2:
            sal_min = min(num_matches[0], num_matches[1])
            sal_max = max(num_matches[0], num_matches[1])
        elif len(num_matches) == 1:
            sal_min = num_matches[0]

    norm_row = NormalizedData(
        record_id=record.id,
        source_id=record.source_id,
        canonical_role=canonical_role,
        role_family=classified.role_family,
        domain=classified.domain,
        specialization=classified.specialization,
        industry=classified.industry or extracted.get("industry"),
        job_description=clean_text(raw_desc)[:4000] if raw_desc else None,
        raw_title=raw_title,
        normalized_title=norm_title,
        raw_company=raw_company,
        normalized_company=norm_company,
        raw_country=raw_country,
        normalized_country=norm_country,
        raw_location=raw_location,
        normalized_location=norm_location,
        posted_date=posted_date if date_valid else None,
        date_is_valid=date_valid,
        normalized_skills_json=norm_skills,
        required_skills_json=classified.mandatory_skills,
        preferred_skills_json=classified.preferred_skills,
        technologies_json=classified.frameworks_and_tools,
        keywords_json=list(extracted.get("keywords") or []),
        categories_json=["job_posting"] if canonical_role else ["general_web"],
        remote_status=extracted.get("remote_status"),
        employment_type=extracted.get("employment_type"),
        experience_min=classified.experience_min,
        experience_max=classified.experience_max,
        education=extracted.get("education"),
        salary_min=sal_min,
        salary_max=sal_max,
        currency=currency,
        salary_json=salary_raw if isinstance(salary_raw, dict) else ({"raw": salary_raw} if salary_raw else {}),
        external_posting_id=extracted.get("external_posting_id"),
        application_url=extracted.get("application_url") or record.source_url,
        source_name=source_name,
        source_url=record.source_url,
        extraction_method=record.extraction_method,
        responsibilities_json=classified.responsibilities,
        pii_redacted=pii_redacted,
        validation_status=validation_status,
        validation_errors_json=validation_errors,
    )
    db.add(norm_row)
    db.flush()
    return norm_row

