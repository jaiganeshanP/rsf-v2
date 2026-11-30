from __future__ import annotations

from collections import defaultdict
from difflib import get_close_matches
from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.ai import list_template_roles
from app.models import Department, JobRole, MarketJobPosting, ProficiencyLevel, RoleSkillMapping, Skill
from app.services.role_taxonomy_store import load_role_taxonomy
from app.services.search_synonyms import (
    expand_search_terms,
    get_flat_expanded_terms,
    matches_expanded_terms,
)
from app.services.validator import normalize_skill_name

AMBIGUOUS_GENERIC_ROLES = frozenset(load_role_taxonomy()["generic_role_queries"])

_ROLE_CACHE: dict[str, Any] = {"timestamp": 0.0, "roles": {}, "skills": {}, "can_occs": []}


def _get_cached_kb_data(db: Session, company_id: str | None = None):
    import time
    now = time.time()
    bind_key = str(getattr(getattr(db, "bind", None), "url", ""))
    cid_key = f"{bind_key}:{company_id or '__all__'}"
    if now - _ROLE_CACHE.get("timestamp", 0.0) < 300.0 and cid_key in _ROLE_CACHE.get("roles", {}):
        return _ROLE_CACHE["roles"][cid_key], _ROLE_CACHE["skills"], _ROLE_CACHE.get("can_occs", [])

    role_rows = db.execute(
        select(JobRole, Department.name)
        .join(Department, Department.id == JobRole.department_id)
        .where(*([JobRole.company_id == company_id] if company_id else []))
        .order_by(JobRole.job_title, JobRole.industry)
    ).all()
    cached_roles = [
        (r.job_title, r.job_family, r.career_level, r.industry, r.id, domain)
        for r, domain in role_rows
    ]

    active_skill_rows = db.execute(
        select(RoleSkillMapping.role_id, Skill.name)
        .join(Skill, Skill.id == RoleSkillMapping.skill_id)
        .where(RoleSkillMapping.lifecycle_status == "Active")
    ).all()
    skills_by_role: dict[str, list[str]] = defaultdict(list)
    for rid, sname in active_skill_rows:
        skills_by_role[rid].append(sname)

    from app.models import CanonicalOccupation, OccupationIndustryCrosswalk, OccupationalIndustry, OccupationFamily
    try:
        can_rows = db.execute(
            select(
                CanonicalOccupation.standard_title,
                CanonicalOccupation.display_title,
                CanonicalOccupation.management_level,
                OccupationFamily.name,
                OccupationalIndustry.name,
            )
            .outerjoin(OccupationFamily, OccupationFamily.id == CanonicalOccupation.family_id)
            .outerjoin(OccupationIndustryCrosswalk, OccupationIndustryCrosswalk.occupation_id == CanonicalOccupation.id)
            .outerjoin(OccupationalIndustry, OccupationalIndustry.id == OccupationIndustryCrosswalk.industry_id)
        ).all()
        cached_can_occs = [
            (r[0], r[1], r[2], r[3] or "Universal", r[4] or "Cross-Industry")
            for r in can_rows
        ]
    except Exception:
        cached_can_occs = []

    if "roles" not in _ROLE_CACHE:
        _ROLE_CACHE["roles"] = {}
    _ROLE_CACHE["roles"][cid_key] = cached_roles
    _ROLE_CACHE["skills"] = skills_by_role
    _ROLE_CACHE["can_occs"] = cached_can_occs
    _ROLE_CACHE["timestamp"] = now
    return cached_roles, skills_by_role, cached_can_occs


def search_roles_expanded(
    db: Session, q: str | None = None, limit: int = 50, company_id: str | None = None
) -> dict[str, Any]:
    """Search KB roles and AI catalog roles across role name, skill name, domain, and industry."""
    from app.services.role_normalizer import title_key

    clean_query = (q or "").strip()
    q_low = clean_query.lower()
    resolved = {}
    if clean_query:
        from app.services.canonical_role_engine import resolve_role_input

        resolved = resolve_role_input(db, clean_query, company_id=company_id)
        if resolved.get("is_plausible") is False:
            return {
                "query": clean_query,
                "expanded_terms": [],
                "specializations": None,
                "clarification": None,
                "resolution": {**resolved, "can_generate": False},
                "results": [],
            }
        if resolved.get("status") in ("exact", "unambiguous"):
            title = resolved["canonical_title"]
            evidence = resolved.get("evidence", {})
            official = evidence.get("source") == "job_roles"
            matched_skills = []
            if official:
                matched_skills = list(db.scalars(
                    select(Skill.name)
                    .join(RoleSkillMapping, RoleSkillMapping.skill_id == Skill.id)
                    .where(RoleSkillMapping.role_id == evidence["record_id"])
                    .distinct().order_by(Skill.name).limit(6)
                ))
            return {
                "query": clean_query,
                "expanded_terms": [],
                # Search identity is governed by canonical records and aliases.
                # Specialization comparisons are a separate, explicitly selected
                # workflow; they must not add role-specific search candidates.
                "specializations": None,
                "clarification": None,
                "resolution": resolved,
                "results": [{
                    "role_name": title,
                    "display_title": resolved.get("display_title", title),
                    "canonical_role_id": resolved["canonical_role_id"],
                    "domain": resolved["domain"],
                    "industry": resolved["industry"],
                    "job_family": resolved.get("role_family") or resolved.get("pathway_type", ""),
                    "career_level": resolved["seniority"],
                    "source": "knowledge_base" if official else "canonical_taxonomy",
                    "matched_skills": matched_skills,
                    "is_draft": False,
                    "match_type": resolved["match_type"],
                    "evidence": evidence,
                }],
            }

        if resolved.get("is_ambiguous"):
            candidates = resolved["candidates"]
            return {
                "query": clean_query,
                "expanded_terms": [],
                "specializations": None,
                "clarification": {
                    "type": "ambiguous_role",
                    "query": clean_query,
                    "question": resolved["question"],
                    "candidates": candidates,
                },
                "resolution": None,
                "results": [{
                    "role_name": candidate["canonical_title"],
                    "display_title": candidate["display_title"],
                    "canonical_role_id": candidate["canonical_role_id"],
                    "domain": candidate["domain"],
                    "industry": candidate["industry"],
                    "job_family": candidate.get("role_family") or candidate["pathway_type"],
                    "career_level": candidate["seniority"],
                    "source": "canonical_taxonomy",
                    "matched_skills": [],
                    "is_draft": False,
                    "match_type": "ambiguous",
                    "badge": "Ambiguity Clarification",
                    "evidence": candidate["evidence"],
                } for candidate in candidates[:limit]],
            }

    term_groups = expand_search_terms(q or "")
    expanded_terms = get_flat_expanded_terms(q or "")

    cached_roles, skills_by_role, cached_can_occs = _get_cached_kb_data(db, company_id)

    seen: set[tuple[str, str, str]] = set()
    results: list[dict[str, Any]] = []

    for job_title, job_family, career_level, industry, role_id, domain in cached_roles:
        key = (job_title, domain, industry)
        if key in seen:
            continue
        role_skills = skills_by_role.get(role_id, [])
        searchable = [
            job_title,
            job_family,
            career_level,
            domain,
            industry,
            *role_skills,
        ]
        if matches_expanded_terms(searchable, term_groups):
            seen.add(key)
            results.append(
                {
                    "role_name": job_title,
                    "domain": domain,
                    "industry": industry,
                    "job_family": job_family,
                    "career_level": career_level,
                    "source": "knowledge_base",
                    "matched_skills": sorted(set(role_skills))[:6],
                }
            )

    for tmpl in list_template_roles():
        role_name = str(tmpl["role_name"])
        domain = str(tmpl["domain"])
        industry = str(tmpl["industry"])
        job_family = str(tmpl["job_family"])
        career_level = str(tmpl["career_level"])
        t_skills = [str(s) for s in tmpl["skills"]]  # type: ignore[attr-defined]
        key = (role_name, domain, industry)
        if key in seen:
            continue
        searchable = [role_name, job_family, career_level, domain, industry, *t_skills]
        if matches_expanded_terms(searchable, term_groups):
            seen.add(key)
            results.append(
                {
                    "role_name": role_name,
                    "domain": domain,
                    "industry": industry,
                    "job_family": job_family,
                    "career_level": career_level,
                    "source": "ai_catalog",
                    "is_draft": True,
                    "badge": "AI Catalog Draft",
                    "matched_skills": t_skills[:6],
                }
            )

    # 7-Tier Universal Canonical Occupations (from cached taxonomy data)
    for std_title, disp_title, mgmt_level, fam_name, ind_name in cached_can_occs:
        role_name = std_title
        domain = fam_name
        industry = ind_name
        job_family = fam_name
        career_level = mgmt_level or "Mid-level"
        key = (role_name, domain, industry)
        if key in seen:
            continue
        searchable = [role_name, disp_title, job_family, career_level, domain, industry]
        if matches_expanded_terms(searchable, term_groups):
            seen.add(key)
            results.append(
                {
                    "role_name": role_name,
                    "display_title": disp_title,
                    "domain": domain,
                    "industry": industry,
                    "job_family": job_family,
                    "career_level": career_level,
                    "source": "canonical_taxonomy",
                    "matched_skills": [],
                }
            )
            if len(results) >= limit:
                break

    # 8. Live Stored Market Records (from 176k+ MarketJobPosting rows)
    # Only search market postings as supplementary evidence when core catalog has room
    if q and q.strip() and len(results) < limit:
        from app.models import MarketJobPosting
        clean_q = q.strip()
        if len(clean_q) >= 3:
            try:
                post_roles = (
                    db.query(
                        MarketJobPosting.canonical_role,
                        MarketJobPosting.industry,
                        func.count(MarketJobPosting.id).label("cnt"),
                    )
                    .filter(MarketJobPosting.canonical_role.ilike(f"%{clean_q}%"))
                    .group_by(MarketJobPosting.canonical_role, MarketJobPosting.industry)
                    .order_by(func.count(MarketJobPosting.id).desc())
                    .limit(10)
                    .all()
                )
                for p_role, p_ind, p_cnt in post_roles:
                    if not p_role or len(p_role.strip()) < 2:
                        continue
                    clean_role = p_role.strip()
                    if any(r["role_name"].lower() == clean_role.lower() for r in results):
                        continue
                    p_industry = p_ind or "Information Technology"
                    key = (clean_role, "Information Technology", p_industry)
                    if key in seen:
                        continue
                    seen.add(key)
                    results.append(
                        {
                            "role_name": clean_role,
                            "display_title": f"{clean_role} ({p_cnt} live postings)",
                            "domain": "Information Technology",
                            "industry": p_industry,
                            "job_family": "Market Stored Role",
                            "career_level": "Mid-level",
                            "source": "market_records",
                            "matched_skills": [f"{p_cnt} live market postings"],
                            "badge": f"{p_cnt} live postings",
                        }
                    )
            except Exception:
                pass

    # 8b. Stored Generated Frameworks in DB
    if q and q.strip():
        from app.models import GeneratedFramework, User
        terms_to_match = [q.strip()] + [t for t in expanded_terms if len(t) >= 3][:3]
        gf_or_clauses = [GeneratedFramework.role_name.ilike(f"%{t}%") for t in terms_to_match]
        if company_id:
            visible_owners = select(User.id).where(User.company_id == company_id)
            scope_filter = or_(
                GeneratedFramework.created_by_user_id.is_(None),
                GeneratedFramework.created_by_user_id.in_(visible_owners),
            )
        else:
            scope_filter = True
        try:
            gf_matches = (
                db.query(GeneratedFramework)
                .filter(or_(*gf_or_clauses), scope_filter)
                .order_by(GeneratedFramework.created_at.desc())
                .limit(20)
                .all()
            )
            for gf in gf_matches:
                clean_role = gf.role_name.strip() if gf.role_name else ""
                if not clean_role or any(r["role_name"].lower() == clean_role.lower() for r in results):
                    continue
                gf_domain = gf.domain or "Universal"
                gf_industry = gf.industry or "Cross-Industry"
                fw_skills = [
                    s.get("skill_name", "")
                    for s in (gf.response_json or {}).get("framework", [])
                    if isinstance(s, dict) and s.get("skill_name")
                ][:6]
                if not matches_expanded_terms([clean_role, gf_domain, gf_industry, *fw_skills], term_groups):
                    continue
                key = (clean_role, gf_domain, gf_industry)
                if key in seen:
                    continue
                seen.add(key)
                results.append(
                    {
                        "role_name": clean_role,
                        "display_title": f"{clean_role} ({'Approved Framework' if gf.approval_id else 'AI Draft'})",
                        "domain": gf_domain,
                        "industry": gf_industry,
                        "job_family": gf_domain,
                        "career_level": "Mid-level",
                        "source": "knowledge_base" if gf.approval_id else "ai_draft",
                        "is_draft": gf.approval_id is None,
                        "matched_skills": fw_skills,
                        "badge": "Approved Framework" if gf.approval_id else "AI Draft (Unapproved)",
                    }
                )
        except Exception:
            pass

    # Similarity-only candidates are not occupational identities. Unknown short
    # forms (e.g. CHRO) must never fall through to unrelated fuzzy matches.
    # Score and rank results by role title relevance so skills don't displace job titles
    SOURCE_TIER_PRIORITY: dict[str, int] = {
        "knowledge_base": 4000,          # Verified database mappings take highest priority
        "canonical_taxonomy": 2000,      # Standard canonical taxonomy
        "specialization_engine": 2000,   # Specialization engine
        "market_records": 1000,          # Live market evidence
        "ai_catalog": 500,               # AI catalog templates (drafts)
        "ai_draft": 300,                 # Unapproved AI drafts
    }

    def _calc_score(item: dict[str, Any]) -> int:
        src = str(item.get("source", ""))
        src_priority = SOURCE_TIER_PRIORITY.get(src, 100)

        r_name = str(item.get("role_name", "")).lower()
        if not q_low:
            return src_priority

        text_score = 0
        if r_name == q_low:
            text_score = 1500
        elif r_name.startswith(q_low):
            text_score = 800
        elif q_low in r_name:
            text_score = 500
        else:
            q_words = [w for w in q_low.split() if len(w) >= 2]
            if q_words and all(w in r_name for w in q_words):
                text_score = 350
            elif any(w in r_name for w in q_words):
                text_score = 180

        # Skill overlap / matched skills bonus
        matched_skills = item.get("matched_skills", [])
        skill_score = min(len(matched_skills) * 20, 200)

        # Domain & job family relevance bonus
        domain_str = str(item.get("domain", "")).lower()
        fam_str = str(item.get("job_family", "")).lower()
        domain_score = 100 if (q_low in domain_str or q_low in fam_str) else 0

        # Specialization bonus
        spec_score = 120 if (item.get("badge") or src == "specialization_engine") else 0

        return src_priority + text_score + skill_score + domain_score + spec_score

    if clean_query:
        # For multi-word unknown queries (e.g. 'Quantum Cloud Governance Architect'), ensure unrelated
        # roles don't leak through on a single generic token like 'Cloud' or 'Architect'.
        q_tokens = [w for w in clean_query.lower().split() if len(w) >= 2]
        if len(q_tokens) >= 2:
            filtered = []
            for r in results:
                r_tk = title_key(r["role_name"])
                r_groups = expand_search_terms(clean_query)
                if matches_expanded_terms([r["role_name"], r_tk], r_groups):
                    filtered.append(r)
            results = filtered
    for item in results:
        src = str(item.get("source", ""))
        item["is_draft"] = item.get("is_draft", src in ("ai_catalog", "ai_draft"))
        if src == "canonical_taxonomy":
            item["match_type"] = "related_role"
            item["evidence"] = {
                "source": "canonical_taxonomy",
                "source_priority": SOURCE_TIER_PRIORITY.get(src, 2000),
                "is_draft": False,
            }
        else:
            item["match_type"] = "exact" if str(item.get("role_name", "")).lower() == q_low else "related_role"
            item["evidence"] = {
                "source": src,
                "source_priority": SOURCE_TIER_PRIORITY.get(src, 100),
                "matched_fields": item.get("matched_skills", []),
                "domain": item.get("domain"),
                "job_family": item.get("job_family"),
                "is_draft": item["is_draft"],
            }
    results.sort(key=_calc_score, reverse=True)

    # Deduplicate results by normalized title preserving highest priority tier and merging matched skills/canonical_id
    by_title: dict[str, dict[str, Any]] = {}
    deduped_results: list[dict[str, Any]] = []
    for r in results:
        k = title_key(r["role_name"]) or r["role_name"].strip().lower()
        existing = by_title.get(k)
        if existing is None:
            by_title[k] = r
            deduped_results.append(r)
        else:
            if not existing.get("canonical_role_id") and r.get("canonical_role_id"):
                existing["canonical_role_id"] = r["canonical_role_id"]
            if not existing.get("matched_skills") and r.get("matched_skills"):
                existing["matched_skills"] = r["matched_skills"]
    results = deduped_results

    return {
        "query": q or "",
        "expanded_terms": expanded_terms,
        "specializations": None,
        "clarification": None,
        # Search suggestions do not make a governed-unknown title resolved.
        # Preserve its generation eligibility when unrelated fuzzy results exist.
        "resolution": (
            {**resolved, "can_generate": True, "message": "No approved role framework found"}
            if q and resolved.get("status") == "unknown" and resolved.get("is_plausible", True)
            else ({"status":"unknown", "match_type":"unknown", "is_plausible":True, "can_generate":True, "query":q, "message":"No relevant role found"} if q and not results else None)
        ),
        "results": results[:limit],
    }


def list_role_suggestions(db: Session, q: str | None = None, limit: int = 50, company_id: str | None = None) -> list[dict[str, str]]:
    search_data = search_roles_expanded(db, q=q, limit=limit, company_id=company_id)
    return [
        {
            "role_name": r["role_name"],
            "domain": r["domain"],
            "industry": r["industry"],
            "job_family": r["job_family"],
        }
        for r in search_data["results"]
    ]


def get_filter_options(db: Session) -> dict[str, list[str]]:
    from app.models import UniversalDomain, UniversalIndustry, TaxonomyDomain
    dept_domains = set(db.execute(select(Department.name).distinct()).scalars().all())
    uni_domains = set(db.execute(select(UniversalDomain.name).distinct()).scalars().all())
    tax_domains = set(db.execute(select(TaxonomyDomain.name).distinct()).scalars().all())
    domains = sorted({d for d in (dept_domains | uni_domains | tax_domains) if d})

    kb_industries = set(db.execute(select(JobRole.industry).distinct()).scalars().all())
    market_industries = set(db.execute(select(MarketJobPosting.industry).distinct()).scalars().all())
    uni_industries = set(db.execute(select(UniversalIndustry.name).distinct()).scalars().all())
    industries = sorted({i for i in (kb_industries | market_industries | uni_industries) if i})

    market_geos = set(
        db.execute(select(MarketJobPosting.geography).distinct()).scalars().all()
    )
    geographies = ["Global"] + sorted(
        {g for g in market_geos if g and g.lower() != "global"}
    )
    kb_trends = list(
        db.execute(
            select(RoleSkillMapping.skill_trend)
            .where(RoleSkillMapping.lifecycle_status == "Active")
            .distinct()
        )
        .scalars()
        .all()
    )
    ordered_trends = [t for t in ("Current", "Emerging", "Declining") if t in kb_trends]
    for t in sorted(kb_trends):
        if t and t not in ordered_trends:
            ordered_trends.append(t)
    if not ordered_trends:
        ordered_trends = ["Current", "Emerging", "Declining"]
    return {
        "domains": domains,
        "industries": industries,
        "geographies": geographies,
        "skill_trends": ordered_trends,
    }


def check_role_ambiguity(
    db: Session,
    *,
    job_role: str,
    domain: str | None,
    industry: str | None,
) -> dict[str, Any] | None:
    """Return a concise clarification request if role is materially ambiguous without context."""
    cleaned = job_role.strip()
    if domain or industry:
        return None

    # Check canonical abbreviation mappings for multi-interpretation abbreviations (PM, Auditor)
    from app.services.canonical_role_engine import (
        ensure_canonical_abbreviations_seeded,
        resolve_role_input,
    )

    res_info = resolve_role_input(db, cleaned)
    if res_info.get("is_ambiguous"):
        return {
            "type": "ambiguous_role",
            "query": cleaned,
            "question": res_info.get("question", "Which role did you mean?"),
            "candidates": res_info.get("candidates", []),
            "suggested_contexts": [
                {"domain": c["domain"], "industry": c["industry"]}
                for c in res_info.get("candidates", [])
            ],
        }

    if cleaned.lower() in AMBIGUOUS_GENERIC_ROLES:
        return {
            "type": "generic_role",
            "query": cleaned,
            "question": (
                f"'{cleaned}' spans multiple specializations. Which domain and industry "
                "should this Role Skill Framework target?"
            ),
            "suggested_contexts": [
                {"domain": "Data & Analytics", "industry": "Banking & Financial Services"},
                {"domain": "Software Engineering", "industry": "Information Technology Services"},
                {"domain": "Clinical Informatics", "industry": "Healthcare"},
            ],
            "candidates": [],
        }

    # Check if KB has this exact role across multiple distinct industries
    matches = db.execute(
        select(JobRole, Department.name)
        .join(Department, Department.id == JobRole.department_id)
        .where(func.lower(JobRole.job_title) == cleaned.lower())
    ).all()
    distinct_contexts = sorted({(dept_name, r.industry) for r, dept_name in matches})
    if len(distinct_contexts) > 1:
        options_text = "; ".join(f"{ind} ({dom})" for dom, ind in distinct_contexts)
        return {
            "type": "ambiguous_role",
            "query": cleaned,
            "question": (
                f"'{cleaned}' appears across multiple industries in the knowledge base "
                f"({options_text}). Which industry or domain would you like?"
            ),
            "suggested_contexts": [
                {"domain": dom, "industry": ind} for dom, ind in distinct_contexts
            ],
            "candidates": [
                {
                    "canonical_role_id": f"OFFICIAL-{r.id}",
                    "canonical_title": r.job_title,
                    "display_title": f"{r.job_title} ({r.industry})",
                    "domain": dept_name,
                    "industry": r.industry,
                    "seniority": r.career_level,
                }
                for r, dept_name in matches
            ],
        }
    return None


def retrieve_kb_framework(
    db: Session,
    *,
    job_role: str,
    domain: str | None = None,
    industry: str | None = None,
    company_id: str | None = None,
    role_id: str | None = None,
) -> dict[str, Any] | None:
    """Retrieve active verified KB mappings for a role without requiring a company name."""
    cleaned = job_role.strip()
    stmt = (
        select(JobRole, Department.name)
        .join(Department, Department.id == JobRole.department_id)
        .where(func.lower(JobRole.job_title) == cleaned.lower())
        .order_by(JobRole.id)
    )
    if domain and domain.strip():
        stmt = stmt.where(Department.name.ilike(f"%{domain.strip()}%"))
    if industry and industry.strip():
        stmt = stmt.where(JobRole.industry.ilike(f"%{industry.strip()}%"))

    if company_id: stmt = stmt.where(JobRole.company_id == company_id)
    if role_id: stmt = stmt.where(JobRole.id == role_id)
    matched_roles = db.execute(stmt).all()
    if not matched_roles:
        return None

    role_ids = [r.id for r, _ in matched_roles]
    primary_role, primary_domain = matched_roles[0]

    # Active mappings ONLY (archived mappings are excluded from framework output)
    mappings = (
        db.execute(
            select(RoleSkillMapping)
            .options(joinedload(RoleSkillMapping.skill), joinedload(RoleSkillMapping.level_info))
            .where(
                RoleSkillMapping.role_id.in_(role_ids),
                RoleSkillMapping.lifecycle_status == "Active",
            )
            .order_by(RoleSkillMapping.skill_id)
        )
        .unique()
        .scalars()
        .all()
    )
    if not mappings:
        return None

    level_map = {
        lvl.level: lvl.name
        for lvl in db.execute(select(ProficiencyLevel)).scalars().all()
    }

    rows: list[dict[str, Any]] = []
    for m in mappings:
        level_label = (
            m.level_info.name
            if m.level_info
            else level_map.get(m.required_level, f"Level {m.required_level}")
        )
        rows.append(
            {
                "pixel_id": m.pixel_id,
                "source_mapping_pixel_id": m.pixel_id,
                "source_role_id": m.role_id,
                "source_company_id": m.company_id,
                "mapping_version": m.updated_at.isoformat() if m.updated_at else None,
                "source_required_proficiency": m.required_level,
                "mapping_review_required": m.review_flag,

                "role_name": primary_role.job_title,
                "domain": domain.strip() if domain and domain.strip() else primary_domain,
                "industry": industry.strip() if industry and industry.strip() else primary_role.industry,
                "approval_id": None,  # Never fabricate approval IDs
                "skill_id": m.skill_id,
                "skill_name": normalize_skill_name(m.skill.name),
                "skill_category": m.skill.category,
                "definition": m.skill.definition,
                "required_level": level_label,
                "required_proficiency": m.required_level,
                "importance": m.importance,
                "skill_trend": "Insufficient data",
                "trend_ratio": None,
                "origin": "knowledge_base",
            }
        )

    return {
        "canonical_role": primary_role.job_title,
        "domain": domain.strip() if domain and domain.strip() else primary_domain,
        "industry": industry.strip() if industry and industry.strip() else primary_role.industry,
        "matched_role_ids": role_ids,
        "rows": rows,
    }

