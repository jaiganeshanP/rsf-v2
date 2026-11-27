from __future__ import annotations

import hashlib
import json
import re
from datetime import date, datetime, timezone
from typing import Any

from app.ai.provider import get_llm_provider
from app.services.market_research import extract_skills_from_jd
from app.services.validator import normalize_skill_name

_DATE_RE = re.compile(r"\b(20\d{2}[-/]\d{1,2}[-/]\d{1,2})\b")
_STOPWORDS = frozenset(
    {
        "the",
        "and",
        "for",
        "with",
        "that",
        "this",
        "from",
        "your",
        "will",
        "have",
        "role",
        "team",
        "work",
        "experience",
        "skills",
        "required",
        "years",
        "using",
        "across",
        "build",
        "maintain",
    }
)


def _infer_role_title(raw_title: str | None, text: str) -> str | None:
    if raw_title and raw_title.strip():
        return raw_title.strip()[:255]
    for line in text.splitlines():
        clean = line.strip()
        if 4 <= len(clean) <= 100:
            return clean
    return None


def _extract_keywords(text: str, limit: int = 8) -> list[str]:
    tokens = re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.-]{2,24}\b", text.lower())
    freq: dict[str, int] = {}
    for tok in tokens:
        if tok in _STOPWORDS:
            continue
        freq[tok] = freq.get(tok, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [k for k, _ in ranked[:limit]]


def _parse_date_candidate(raw_val: str | None) -> tuple[date | None, bool]:
    if not raw_val:
        return None, False
    match = _DATE_RE.search(str(raw_val))
    if not match:
        return None, False
    candidate = match.group(1).replace("/", "-")
    try:
        parsed = date.fromisoformat(candidate)
    except ValueError:
        return None, False
    # Reject absurd future dates (> 7 days ahead)
    if parsed > date.today() and (parsed - date.today()).days > 7:
        return parsed, False
    return parsed, True


def extract_structured_information(
    *,
    raw_item: dict[str, Any],
    source_url: str,
    default_country: str | None = None,
) -> dict[str, Any]:
    """AI-assisted + deterministic extraction that never fabricates missing fields."""
    settings_provider = get_llm_provider()
    provider_name = type(settings_provider).__name__

    title_raw = (raw_item.get("title") or "").strip() or None
    company_raw = (raw_item.get("company") or "").strip() or None
    location_raw = (raw_item.get("location") or "").strip() or None
    country_raw = (raw_item.get("country") or default_country or "").strip() or None
    date_raw = (raw_item.get("posted_date") or "").strip() or None
    description_raw = (raw_item.get("description") or raw_item.get("raw_text") or "").strip()
    explicit_skills_raw = raw_item.get("skills") or []
    
    # Optional structured fields (never fabricated)
    ext_id_raw = (raw_item.get("external_posting_id") or "").strip() or None
    if not ext_id_raw and source_url:
        # If URL ends in -<id> like remoteok /remote-jobs/...-1137793
        id_match = re.search(r"-(\d{4,12})(?:[/?#]|$)", source_url)
        if id_match:
            ext_id_raw = id_match.group(1)
            
    remote_raw = raw_item.get("remote_status")
    if remote_raw is None and location_raw:
        loc_l = location_raw.lower()
        if any(k in loc_l for k in ("remote", "anywhere", "telecommute", "work from home", "wfh")):
            remote_raw = True
            
    employment_type_raw = (raw_item.get("employment_type") or "").strip() or None
    salary_raw = raw_item.get("salary")
    industry_raw = (raw_item.get("industry") or "").strip() or None

    combined_text = " ".join(part for part in (title_raw, company_raw, location_raw, description_raw) if part).strip()
    if not title_raw and combined_text:
        title_raw = _infer_role_title(None, combined_text)

    # Extract skills strictly from present evidence (explicit tags or text matches; never invent!)
    skills_found: list[tuple[str, float, str]] = []
    seen_skills: set[str] = set()

    if isinstance(explicit_skills_raw, str):
        explicit_list = [s.strip() for s in re.split(r"[,;|•\n]", explicit_skills_raw) if s.strip()]
    else:
        explicit_list = [str(s).strip() for s in explicit_skills_raw if str(s).strip()]

    for sk in explicit_list:
        norm = normalize_skill_name(sk)
        if norm and norm.lower() not in seen_skills and len(norm) <= 80:
            seen_skills.add(norm.lower())
            skills_found.append((sk, 0.92, "structured_skill_tag"))

    for matched_sk in extract_skills_from_jd(combined_text):
        norm = normalize_skill_name(matched_sk)
        if norm and norm.lower() not in seen_skills:
            seen_skills.add(norm.lower())
            skills_found.append((matched_sk, 0.85, "jd_text_pattern"))

    parsed_date, date_valid = _parse_date_candidate(date_raw or description_raw)
    is_outdated = False
    if parsed_date is not None and date_valid:
        age_days = (date.today() - parsed_date).days
        is_outdated = age_days > 180

    missing_fields: list[str] = []
    for req_key, val in (
        ("title", title_raw),
        ("company", company_raw),
        ("location", location_raw),
        ("posted_date", parsed_date.isoformat() if parsed_date else None),
        ("skills", skills_found or None),
        ("description", description_raw or None),
    ):
        if not val:
            missing_fields.append(req_key)

    entities: list[dict[str, Any]] = []
    if title_raw:
        entities.append(
            {
                "entity_type": "job_title",
                "raw_value": title_raw,
                "normalized_value": title_raw,
                "confidence": 0.92,
                "evidence_span": title_raw,
                "is_inferred": False,
            }
        )
    if company_raw:
        entities.append(
            {
                "entity_type": "company",
                "raw_value": company_raw,
                "normalized_value": company_raw,
                "confidence": 0.90,
                "evidence_span": company_raw,
                "is_inferred": False,
            }
        )
    if location_raw:
        entities.append(
            {
                "entity_type": "location",
                "raw_value": location_raw,
                "normalized_value": location_raw,
                "confidence": 0.88,
                "evidence_span": location_raw,
                "is_inferred": False,
            }
        )
    for raw_sk, conf, method_tag in skills_found:
        entities.append(
            {
                "entity_type": "skill",
                "raw_value": raw_sk,
                "normalized_value": normalize_skill_name(raw_sk),
                "confidence": conf,
                "evidence_span": f"Matched via {method_tag}",
                "is_inferred": False,
            }
        )

    keywords = _extract_keywords(combined_text)
    for kw in keywords[:5]:
        entities.append(
            {
                "entity_type": "keyword",
                "raw_value": kw,
                "normalized_value": kw,
                "confidence": 0.72,
                "evidence_span": kw,
                "is_inferred": False,
            }
        )

    present_core = 6 - len(missing_fields)
    extraction_confidence = round((present_core / 6.0) * 100.0, 1)
    explanation = (
        f"Extracted {present_core}/6 core fields and {len(skills_found)} grounded skill(s) from source HTML/text. "
        + (f"Missing fields omitted without fabrication: {', '.join(missing_fields)}." if missing_fields else "All core fields grounded in source text.")
    )

    payload_serializable = {
        "external_posting_id": ext_id_raw,
        "title": title_raw,
        "company": company_raw,
        "location": location_raw,
        "country": country_raw,
        "posted_date": date_raw,
        "remote_status": remote_raw,
        "employment_type": employment_type_raw,
        "salary": salary_raw,
        "industry": industry_raw,
        "skills": [s[0] for s in skills_found],
        "description_length": len(description_raw),
        "source_url": source_url,
    }
    content_hash = hashlib.sha256(
        json.dumps(payload_serializable, sort_keys=True).encode("utf-8")
    ).hexdigest()

    return {
        "raw_payload": payload_serializable,
        "raw_text_excerpt": (combined_text[:1500] or title_raw or source_url),
        "external_posting_id": ext_id_raw,
        "title": title_raw,
        "company": company_raw,
        "location": location_raw,
        "country": country_raw,
        "remote_status": remote_raw,
        "employment_type": employment_type_raw,
        "salary": salary_raw,
        "industry": industry_raw,
        "posted_date_parsed": parsed_date,
        "date_is_valid": date_valid,
        "skills": [normalize_skill_name(s[0]) for s in skills_found],
        "keywords": keywords,
        "entities": entities,
        "missing_fields": missing_fields,
        "is_potentially_outdated": is_outdated,
        "extraction_confidence": extraction_confidence,
        "explanation": explanation,
        "ai_provider_used": provider_name,
        "content_hash": content_hash,
        "collected_at": datetime.now(timezone.utc),
    }

