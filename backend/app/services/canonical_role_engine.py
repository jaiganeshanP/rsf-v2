"""Smart Role Abbreviation & Canonical Title Resolution Engine

Features:
1. Extensible Database Taxonomy: Abbreviation & synonym mappings stored in role_abbreviation_mappings table.
2. Ambiguity Clarification: Detects multi-interpretation abbreviations (PM, Auditor) and returns candidate options.
3. Unambiguous Expansion: Expands professional short forms across all industries (CFO, CEO, CTO, SDE, HRBP, ML Engineer, etc.).
4. Governance & Classification: Enforces accurate domain, industry, and seniority (e.g. CFO -> Finance & Accounting, Executive).
5. Safe Framework Generation: Prevents generating temporary frameworks from unresolved ambiguous abbreviations.
"""
from __future__ import annotations

import re
from typing import Any
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models import JobRole, RoleAbbreviationMapping, UniversalRole, UniversalDomain


STANDARD_ABBREVIATION_SEEDS: list[dict[str, Any]] = [
    # --------------------------------------------------------------------------
    # 1. Unambiguous Professional Executive & Leadership Roles
    # --------------------------------------------------------------------------
    {
        "abbreviation": "cfo",
        "canonical_role_id": "CAN-FIN-CFO",
        "canonical_title": "Chief Financial Officer",
        "display_abbreviation": "CFO",
        "domain": "Finance & Accounting",
        "industry": "Banking & Financial Services",
        "seniority": "Executive",
        "pathway_type": "executive",
        "disambiguation_hint": "Executive financial strategy, capital allocation, treasury & P&L governance",
        "is_ambiguous": False,
        "aliases_json": ["cfo", "c.f.o.", "chief financial officer", "chief finance officer", "cf0", "chief finacial officer"],
    },
    {
        "abbreviation": "ceo",
        "canonical_role_id": "CAN-EXEC-CEO",
        "canonical_title": "Chief Executive Officer",
        "display_abbreviation": "CEO",
        "domain": "Corporate Executive & Leadership",
        "industry": "Executive Management",
        "seniority": "Executive",
        "pathway_type": "executive",
        "disambiguation_hint": "Enterprise leadership, corporate strategy, stakeholder management & board governance",
        "is_ambiguous": False,
        "aliases_json": ["ceo", "c.e.o.", "chief executive officer", "chief exec officer"],
    },
    {
        "abbreviation": "cto",
        "canonical_role_id": "CAN-ENG-CTO",
        "canonical_title": "Chief Technology Officer",
        "display_abbreviation": "CTO",
        "domain": "Technology & Engineering Leadership",
        "industry": "Information Technology & Services",
        "seniority": "Executive",
        "pathway_type": "executive",
        "disambiguation_hint": "Enterprise architecture, engineering roadmap, R&D strategy & technology vision",
        "is_ambiguous": False,
        "aliases_json": ["cto", "c.t.o.", "chief technology officer", "chief tech officer"],
    },
    {
        "abbreviation": "coo",
        "canonical_role_id": "CAN-OPS-COO",
        "canonical_title": "Chief Operating Officer",
        "display_abbreviation": "COO",
        "domain": "Operations & Supply Chain",
        "industry": "Corporate Operations & Management",
        "seniority": "Executive",
        "pathway_type": "executive",
        "disambiguation_hint": "Operational efficiency, global logistics, business continuity & organizational execution",
        "is_ambiguous": False,
        "aliases_json": ["coo", "c.o.o.", "chief operating officer", "chief operations officer"],
    },
    {
        "abbreviation": "cmo",
        "canonical_role_id": "CAN-MKT-CMO",
        "canonical_title": "Chief Marketing Officer",
        "display_abbreviation": "CMO",
        "domain": "Marketing & Brand Strategy",
        "industry": "Marketing, Advertising & Media",
        "seniority": "Executive",
        "pathway_type": "executive",
        "disambiguation_hint": "Global brand strategy, customer acquisition, market positioning & revenue marketing",
        "is_ambiguous": False,
        "aliases_json": ["cmo", "c.m.o.", "chief marketing officer"],
    },
    {
        "abbreviation": "cio",
        "canonical_role_id": "CAN-IT-CIO",
        "canonical_title": "Chief Information Officer",
        "display_abbreviation": "CIO",
        "domain": "Information Technology & Systems",
        "industry": "Information Technology & Services",
        "seniority": "Executive",
        "pathway_type": "executive",
        "disambiguation_hint": "Enterprise IT infrastructure, digital transformation, business applications & IT operations",
        "is_ambiguous": False,
        "aliases_json": ["cio", "c.i.o.", "chief information officer"],
    },
    {
        "abbreviation": "ciso",
        "canonical_role_id": "CAN-SEC-CISO",
        "canonical_title": "Chief Information Security Officer",
        "display_abbreviation": "CISO",
        "domain": "Cybersecurity & Risk Management",
        "industry": "Information Security & Enterprise Risk",
        "seniority": "Executive",
        "pathway_type": "executive",
        "disambiguation_hint": "Information security posture, cyber defense, compliance frameworks & SOC operations",
        "is_ambiguous": False,
        "aliases_json": ["ciso", "c.i.s.o.", "chief information security officer"],
    },

    # --------------------------------------------------------------------------
    # 2. Professional Engineering, HR & Analytics Roles
    # --------------------------------------------------------------------------
    {
        "abbreviation": "sde",
        "canonical_role_id": "CAN-ENG-SDE",
        "canonical_title": "Software Development Engineer",
        "display_abbreviation": "SDE",
        "domain": "Software Engineering",
        "industry": "Information Technology & Services",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "Software design, algorithms, distributed systems & full-lifecycle service engineering",
        "is_ambiguous": False,
        "aliases_json": ["sde", "s.d.e.", "software development engineer", "software developer", "software engineer", "software dev", "sde 1", "sde 2", "sde-1", "sde-2", "sde i", "sde ii", "swe"],
    },
    {
        "abbreviation": "hrbp",
        "canonical_role_id": "CAN-HR-HRBP",
        "canonical_title": "Human Resources Business Partner",
        "display_abbreviation": "HRBP",
        "domain": "Human Resources & People Operations",
        "industry": "Corporate Services & Human Resources",
        "seniority": "Senior",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "Strategic people operations, talent management, organizational design & leadership coaching",
        "is_ambiguous": False,
        "aliases_json": ["hrbp", "h.r.b.p.", "human resources business partner", "hr business partner", "hr partner"],
    },
    {
        "abbreviation": "ai engineer",
        "canonical_role_id": "CAT-AI-ENGINEER",
        "canonical_title": "AI Engineer",
        "display_abbreviation": "AI Engineer",
        "domain": "Artificial Intelligence & Data Science",
        "industry": "Information Technology",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "Artificial intelligence systems, foundation models, LLMs & ML operationalization",
        "is_ambiguous": False,
        "aliases_json": ["ai engineer", "artificial intelligence engineer", "ai engneer"],
    },
    {
        "abbreviation": "genai engineer",
        "canonical_role_id": "CAT-GENAI-ENGINEER",
        "canonical_title": "Generative AI Engineer",
        "display_abbreviation": "GenAI Engineer",
        "domain": "Artificial Intelligence & Data Science",
        "industry": "Information Technology",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "Specialized generative AI systems, RAG, prompt engineering, fine-tuning & foundation model evaluation",
        "is_ambiguous": False,
        "aliases_json": ["genai engineer", "generative ai engineer", "llm engineer"],
    },
    {
        "abbreviation": "ml engineer",
        "canonical_role_id": "CAN-DATA-MLE",
        "canonical_title": "Machine Learning Engineer",
        "display_abbreviation": "ML Engineer",
        "domain": "Artificial Intelligence & Machine Learning",
        "industry": "Information Technology & Services",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "Machine learning pipelines, model training, deep neural networks & MLOps infrastructure",
        "is_ambiguous": False,
        "aliases_json": ["mle", "ml engineer", "machine learning engineer", "ml eng", "ml developer", "machne learning engineer"],
    },
    {
        "abbreviation": "sre",
        "canonical_role_id": "CAN-OPS-SRE",
        "canonical_title": "Site Reliability Engineer",
        "display_abbreviation": "SRE",
        "domain": "Infrastructure & Cloud Engineering",
        "industry": "Information Technology & Cloud Services",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "System availability, SLI/SLO tracking, chaos engineering & incident management",
        "is_ambiguous": False,
        "aliases_json": ["sre", "s.r.e.", "site reliability engineer", "site reliability"],
    },
    {
        "abbreviation": "qa",
        "canonical_role_id": "CAN-QA-AUTO",
        "canonical_title": "QA Automation Engineer",
        "display_abbreviation": "QA",
        "domain": "Software Quality & Testing",
        "industry": "Information Technology & Software",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "Automated regression suites, test frameworks, CI/CD validation & performance testing",
        "is_ambiguous": False,
        "aliases_json": ["qa", "qa engineer", "qa automation engineer", "sdet", "tester"],
    },
    {
        "abbreviation": "ba",
        "canonical_role_id": "CAN-BA-BIZ",
        "canonical_title": "Business Analyst",
        "display_abbreviation": "BA",
        "domain": "Business Analysis & Strategy",
        "industry": "Information Technology & Services",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "Requirements elicitation, process flow mapping, user stories & stakeholder alignment",
        "is_ambiguous": False,
        "aliases_json": ["ba", "b.a.", "business analyst", "biz analyst"],
    },

    # --------------------------------------------------------------------------
    # 3. Ambiguous Professional Roles (Multiple Valid Interpretations)
    # --------------------------------------------------------------------------
    # PM Candidates: Project Manager, Product Manager, Program Manager
    {
        "abbreviation": "pm",
        "canonical_role_id": "CAN-PM-PROJ",
        "canonical_title": "Project Manager",
        "display_abbreviation": "PM",
        "domain": "Project & Delivery Management",
        "industry": "Information Technology & Enterprise Services",
        "seniority": "Mid-level",
        "pathway_type": "management",
        "disambiguation_hint": "Schedule, scope, resource planning, sprint cadence, budget & delivery risk mitigation",
        "is_ambiguous": True,
        "aliases_json": ["pm", "project manager", "it project manager", "technical project manager", "proj manager", "pmp"],
    },
    {
        "abbreviation": "pm",
        "canonical_role_id": "CAN-PM-PROD",
        "canonical_title": "Product Manager",
        "display_abbreviation": "PM",
        "domain": "Product Management",
        "industry": "Technology & Software Products",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "Product discovery, customer research, feature roadmapping, PRD authoring & metrics",
        "is_ambiguous": True,
        "aliases_json": ["pm", "product manager", "associate product manager", "senior product manager", "prod manager"],
    },
    {
        "abbreviation": "pm",
        "canonical_role_id": "CAN-PM-PROG",
        "canonical_title": "Program Manager",
        "display_abbreviation": "PM",
        "domain": "Program & Operations Management",
        "industry": "Enterprise & Cross-Functional Operations",
        "seniority": "Senior",
        "pathway_type": "management",
        "disambiguation_hint": "Multi-track project portfolios, cross-functional strategic initiatives & executive governance",
        "is_ambiguous": True,
        "aliases_json": ["pm", "program manager", "technical program manager", "tpm", "enterprise program manager"],
    },

    # Auditor Candidates: Internal Auditor, External Auditor, Financial Auditor, IT Auditor
    {
        "abbreviation": "auditor",
        "canonical_role_id": "CAN-AUD-INT",
        "canonical_title": "Internal Auditor",
        "display_abbreviation": "Auditor",
        "domain": "Finance & Accounting",
        "industry": "Banking, Financial Services & Corporate",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "Internal controls assessment, operational audit, risk governance & corporate fraud reviews",
        "is_ambiguous": True,
        "aliases_json": ["auditor", "internal auditor", "internal audit analyst", "audit", "audtor"],
    },
    {
        "abbreviation": "auditor",
        "canonical_role_id": "CAN-AUD-EXT",
        "canonical_title": "External Auditor",
        "display_abbreviation": "Auditor",
        "domain": "Finance & Accounting",
        "industry": "Public Accounting & Professional Services",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "Statutory financial audit, GAAP/IFRS attestation, external assurance & audit opinions",
        "is_ambiguous": True,
        "aliases_json": ["auditor", "external auditor", "public auditor", "audit associate"],
    },
    {
        "abbreviation": "auditor",
        "canonical_role_id": "CAN-AUD-FIN",
        "canonical_title": "Financial Auditor",
        "display_abbreviation": "Auditor",
        "domain": "Finance & Accounting",
        "industry": "Banking & Financial Services",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "Balance sheet verification, general ledger integrity, SOX compliance & financial risk",
        "is_ambiguous": True,
        "aliases_json": ["auditor", "financial auditor", "financial audit specialist"],
    },
    {
        "abbreviation": "auditor",
        "canonical_role_id": "CAN-AUD-IT",
        "canonical_title": "IT Auditor",
        "display_abbreviation": "Auditor",
        "domain": "Information Security & Risk Management",
        "industry": "Information Technology & Financial Services",
        "seniority": "Mid-level",
        "pathway_type": "individual_contributor",
        "disambiguation_hint": "IT General Controls (ITGC), cybersecurity governance, SOC1/SOC2, ISO 27001 & CISA",
        "is_ambiguous": True,
        "aliases_json": ["auditor", "it auditor", "information systems auditor", "it audit specialist", "cisa auditor", "it audtor"],
    },
]


# Canonical titles explicitly required by the management audit. These aliases
# establish identity only; they do not approve any generated competencies.
STANDARD_ABBREVIATION_SEEDS.extend([
    dict(abbreviation="frontend developer", canonical_role_id="CAN-ENG-FRONTEND", canonical_title="Frontend Developer", display_abbreviation="Frontend Developer", domain="Software Engineering", industry="Information Technology & Services", seniority="Mid-level", pathway_type="individual_contributor", aliases_json=["frontend developer", "front-end developer", "frontend dev", "front-end dev", "ui developer", "frontend engineer", "front end developer"], is_ambiguous=False),
    dict(abbreviation="fsd", canonical_role_id="CAN-ENG-FSD", canonical_title="Full Stack Developer", display_abbreviation="FSD", domain="Software Engineering", industry="Information Technology & Services", seniority="Mid-level", pathway_type="individual_contributor", aliases_json=["fsd", "f.s.d.", "full stack developer", "fullstack developer", "full-stack developer", "full stack dev", "full stack engineer"], is_ambiguous=False),
    dict(abbreviation="swe", canonical_role_id="CAN-ENG-SWE", canonical_title="Software Engineer", display_abbreviation="SWE", domain="Software Engineering", industry="Information Technology & Services", seniority="Mid-level", pathway_type="individual_contributor", aliases_json=["swe", "s.w.e.", "software engineer", "software eng"], is_ambiguous=False),
    dict(abbreviation="office staff", canonical_role_id="CAN-OPS-OFFICE", canonical_title="Office Administrator", display_abbreviation="Office Staff", domain="Administrative & Office Operations", industry="Corporate Operations & Administration", seniority="Foundational", pathway_type="individual_contributor", aliases_json=["office staff", "office-staff", "office administrator", "administrative staff", "office assistant", "office clerk", "admin staff"], is_ambiguous=False),
    dict(abbreviation="chro", canonical_role_id="CAN-HR-CHRO", canonical_title="Chief Human Resources Officer", display_abbreviation="CHRO", domain="Human Resources", industry="Corporate Services", seniority="Executive", pathway_type="executive", aliases_json=["chro", "chief human resources officer"], is_ambiguous=False),
    dict(abbreviation="ca", canonical_role_id="CAN-FIN-CA", canonical_title="Chartered Accountant", display_abbreviation="CA", domain="Finance & Accounting", industry="Accounting & Professional Services", seniority="Professional", aliases_json=["ca", "chartered accountant"], is_ambiguous=False),
    dict(abbreviation="backend developer", canonical_role_id="CAN-ENG-BACKEND", canonical_title="Backend Developer", domain="Software Engineering", industry="Information Technology", seniority="Mid-level", aliases_json=["backend developer", "back-end developer"], is_ambiguous=False),
    dict(abbreviation="electrical engineer", canonical_role_id="CAN-ENG-EE", canonical_title="Electrical Engineer", display_abbreviation="EE", domain="Electrical Engineering", industry="Engineering & Technology", seniority="Mid-level", pathway_type="individual_contributor", aliases_json=["electrical engineer", "ee"], is_ambiguous=False),
    dict(abbreviation="software developer", canonical_role_id="CAN-ENG-SDE", canonical_title="Software Development Engineer", display_abbreviation="SDE", domain="Software Engineering", industry="Information Technology & Services", seniority="Mid-level", pathway_type="individual_contributor", aliases_json=["software developer", "software dev", "software development engineer", "sde", "developer"], is_ambiguous=False),
    dict(abbreviation=".net developer", canonical_role_id="CAN-ENG-DOTNET", canonical_title=".NET Developer", display_abbreviation=".NET", domain="Software Development", industry="Information Technology Services", seniority="Mid-level", pathway_type="individual_contributor", aliases_json=[".net developer", "dotnet developer", ".net engineer", "dot net developer", "c# developer", "c# .net developer", ".net", "dotnet", "dot net"], is_ambiguous=False),
    dict(abbreviation="python dev", canonical_role_id="CAN-ENG-PYTHON", canonical_title="Python Developer", display_abbreviation="Python Dev", domain="Software Engineering", industry="Information Technology Services", seniority="Mid-level", pathway_type="individual_contributor", aliases_json=["python dev", "python developer", "python engineer", "python software engineer", "python programmer"], is_ambiguous=False),
    dict(abbreviation="clinical data analyst", canonical_role_id="OFFICIAL-R013", canonical_title="Clinical Data Analyst", display_abbreviation="Clinical Data Analyst", domain="Clinical Informatics", industry="Healthcare", seniority="Mid-level", pathway_type="individual_contributor", aliases_json=["clinical data analyst", "healthcare data analyst", "clinical data specialist", "clinical informatics analyst"], is_ambiguous=False),
    dict(abbreviation="healthcare software engineer", canonical_role_id="OFFICIAL-R016", canonical_title="Healthcare Software Engineer", display_abbreviation="Healthcare SWE", domain="Technology & Engineering", industry="Healthcare", seniority="Mid-level", pathway_type="individual_contributor", aliases_json=["healthcare software engineer", "health tech engineer", "clinical software developer", "healthcare swe", "healthcare software dev"], is_ambiguous=False),
])


def ensure_canonical_abbreviations_seeded(db: Session) -> int:
    """Compatibility name for explicit setup; never called by lookup endpoints."""
    from app.services.role_taxonomy_store import seed_role_taxonomy
    return seed_role_taxonomy(db)


def _normalize_token(text: str) -> str:
    """Normalize text by trimming, lowering, and collapsing spaces/punctuation."""
    t = text.strip().lower()
    # Replace dots in abbreviations like c.f.o. -> cfo
    t = re.sub(r"\.", "", t)
    # Collapse multiple spaces
    t = re.sub(r"\s+", " ", t)
    return t


def resolve_role_input(db: Session, query: str, company_id: str | None = None) -> dict[str, Any]:
    """Resolve only persisted identities deterministically: exact title -> governed alias or clarification -> semantic."""
    from app.ai.provider import is_plausible_role_title
    from app.models import RoleAlias, RoleSeniority, SeniorityLevel, TaxonomyRole, CanonicalRoleReference
    from app.services.kb_retrieval import AMBIGUOUS_GENERIC_ROLES
    from app.services.role_normalizer import same_role, title_key, title_rank, variant_key
    from app.services.search_synonyms import COMMON_ROLE_TYPOS

    raw = query.strip()
    if not raw:
        return dict(status="empty", query=raw, is_ambiguous=False)
    normalized = _normalize_token(raw)
    normalized = " ".join(COMMON_ROLE_TYPOS.get(word, word) for word in normalized.split())
    raw_upper = raw.strip().upper()
    explicit_ids = {raw_upper} if any(raw_upper.startswith(p) for p in ("CAN-", "CAT-", "OFFICIAL-", "UNI-", "TAX-", "OCC-")) else set()

    if not explicit_ids:
        plausible, plausible_reason = is_plausible_role_title(normalized)
        if not plausible and not db.scalar(select(RoleAlias.id).where(
            RoleAlias.is_active.is_(True),
            RoleAlias.normalized_alias.in_({_normalize_token(raw), normalized}),
        ).limit(1)):
            return dict(
                status="unknown", match_type="invalid_role", is_ambiguous=False,
                is_plausible=False, query=raw, normalized_role=normalized,
                message=plausible_reason, clarification=None,
            )

    levels = list(db.scalars(select(SeniorityLevel).order_by(SeniorityLevel.rank)))
    requested_seniority = None
    base_norm = None
    for level in levels:
        tokens = [_normalize_token(level.name)] + [_normalize_token(a) for a in level.aliases_json]
        if normalized in tokens:
            return dict(
                status="unknown",
                match_type="seniority_only",
                is_ambiguous=False,
                query=raw,
                normalized_role=None,
                normalized_seniority=level.name,
                seniority=level.name,
                seniority_code=level.code,
                clarification={
                    "question": f"{level.name} is a seniority indicator. Which job role do you mean?",
                    "suggested_contexts": [],
                },
                evidence={"source": "seniority_levels", "record_id": level.code},
            )
        prefix = next((a for a in sorted(tokens, key=len, reverse=True) if normalized.startswith(a + " ")), None)
        if prefix:
            requested_seniority = level
            base_norm = normalized[len(prefix) + 1 :].strip()
            normalized = level.name.lower() + " " + base_norm
            break

    expanded = re.sub(r"\bdev\b", "developer", normalized)
    expanded = re.sub(r"\beng\b", "engineer", expanded)
    def classify(values, *, forced_match_type: str | None = None):
        backed = []
        for value in values:
            reference = db.get(CanonicalRoleReference, value["canonical_role_id"])
            if reference is not None:
                value["canonical_role_id"] = reference.canonical_role_id
                value["evidence"]["identity_registry"] = "canonical_role_references"
                backed.append(value)
            else:
                from app.models import CanonicalOccupation
                occ = db.get(CanonicalOccupation, value["canonical_role_id"])
                if occ is not None:
                    value["canonical_role_id"] = occ.id
                    value["evidence"]["identity_registry"] = "canonical_occupations"
                    backed.append(value)
        values = backed
        deduped = []
        seen_cand = set()
        for v in values:
            cand_key = (title_key(v["canonical_title"]), _normalize_token(v.get("domain", "")), _normalize_token(v.get("industry", "")))
            if cand_key not in seen_cand:
                seen_cand.add(cand_key)
                deduped.append(v)
        values = deduped
        raw_tk = title_key(raw)
        for value in values:
            value["normalized_role"] = re.sub(r"^(?:Junior|Senior|Fresher|Lead|Staff|Principal) ", "", value["canonical_title"], flags=re.I)
            if requested_seniority:
                value["seniority"] = requested_seniority.name
            value["normalized_seniority"] = value["seniority"]
            is_exact_title = (
                _normalize_token(value["canonical_title"]) == _normalize_token(raw)
                or (raw_tk and title_key(value["canonical_title"]) == raw_tk)
            )
            value["match_type"] = forced_match_type or ("exact" if is_exact_title else "approved_alias")
        if len(values) > 1:
            return dict(status="ambiguous", is_ambiguous=True, is_plausible=True, query=raw, question="Which role did you mean?", candidates=values, total_candidates=len(values))
        if values:
            value = values[0]
            return dict(value, status="exact" if value["match_type"] == "exact" else "unambiguous", query=raw, is_ambiguous=False, is_plausible=True, requires_confirmation=value["match_type"] != "exact")
        return {
            "status": "unknown",
            "match_type": "unknown",
            "is_ambiguous": False,
            "is_plausible": True,
            "query": raw,
            "normalized_role": expanded,
        }

    raw_norm_key = _normalize_token(raw)
    # Tier 1: Deterministic Exact-Title Matching BEFORE alias or semantic expansion
    raw_tk = title_key(raw)

    def _matches_exact_title(candidate_title: str) -> bool:
        return not explicit_ids and bool(raw_tk) and title_key(candidate_title) == raw_tk

    # Identify governed abbreviations whose canonical expansion differs (e.g. bi analyst -> Business Intelligence Analyst)
    active_abbrevs = list(db.scalars(select(RoleAbbreviationMapping).where(RoleAbbreviationMapping.is_active.is_(True))))
    exact_title_mappings = [m for m in active_abbrevs if _matches_exact_title(m.canonical_title) and not explicit_ids]
    if explicit_ids:
        id_mappings = [m for m in active_abbrevs if m.canonical_role_id.upper() in explicit_ids]
        if id_mappings:
            exact_title_mappings = id_mappings
    if exact_title_mappings:
        seen_exact_m: dict[tuple[str, str], RoleAbbreviationMapping] = {}
        for m in exact_title_mappings:
            k_em = (title_key(m.canonical_title), m.seniority)
            if k_em not in seen_exact_m or str(m.canonical_role_id).startswith("CAT-"):
                seen_exact_m[k_em] = m
        exact_title_mappings = list(seen_exact_m.values())

    scoped_roles = select(JobRole)
    if company_id:
        scoped_roles = scoped_roles.where(JobRole.company_id == company_id)
        visible_official_ids = {
            f"OFFICIAL-{role_id}" for role_id in db.scalars(scoped_roles.with_only_columns(JobRole.id))
        }
        active_abbrevs = [
            mapping for mapping in active_abbrevs
            if not mapping.canonical_role_id.startswith("OFFICIAL-")
            or mapping.canonical_role_id in visible_official_ids
        ]
        exact_title_mappings = [mapping for mapping in exact_title_mappings if mapping in active_abbrevs]
    all_scoped_roles = db.scalars(scoped_roles.order_by(JobRole.id))
    exact_official_roles = [
        role for role in all_scoped_roles
        if (("OFFICIAL-" + role.id).upper() in explicit_ids if explicit_ids
            else _matches_exact_title(role.job_title))
    ]

    # Imported organisation titles may store the short label of a governed role.
    # Treat a uniquely governed short label as an alias while retaining the original
    # organisation row and its mappings for explicit-ID lookups.
    if exact_official_roles and not exact_title_mappings and not explicit_ids:
        short_form_targets = {
            title_key(mapping.canonical_title)
            for mapping in active_abbrevs
            if title_key(mapping.abbreviation) == raw_tk
            and title_key(mapping.canonical_title) != raw_tk
            and not mapping.is_ambiguous
            and db.get(CanonicalRoleReference, mapping.canonical_role_id) is not None
        }
        if len(short_form_targets) == 1:
            exact_official_roles = []

    if exact_title_mappings and company_id is None:
        exact_official_roles = []

    if exact_official_roles:
        values = [
            dict(
                canonical_role_id="OFFICIAL-" + role.id,
                canonical_title=role.job_title,
                display_title=role.job_title,
                domain=role.department.name,
                industry=role.industry,
                seniority=role.career_level,
                pathway_type="individual_contributor",
                role_family=role.job_family,
                disambiguation_hint=f"Organisation role in {role.industry}",
                evidence={"source": "job_roles", "record_id": role.id, "company_id": role.company_id},
            )
            for role in exact_official_roles
        ]
        return classify(values, forced_match_type="exact")

    if exact_title_mappings:
        values = []
        for record in exact_title_mappings:
            assignment = db.get(RoleSeniority, record.canonical_role_id)
            values.append(dict(
                canonical_role_id=record.canonical_role_id,
                canonical_title=record.canonical_title,
                display_title=f"{record.canonical_title} ({record.display_abbreviation})" if record.display_abbreviation else record.canonical_title,
                domain=record.domain,
                industry=record.industry,
                seniority=record.seniority,
                pathway_type=record.pathway_type,
                abbreviation=record.display_abbreviation,
                disambiguation_hint=record.disambiguation_hint,
                role_family=assignment.role_family if assignment else record.domain,
                seniority_code=assignment.seniority_code if assignment else None,
                evidence={"source": "role_abbreviation_mappings", "record_id": record.id, "canonical_role_id": record.canonical_role_id},
            ))
        return classify(values, forced_match_type="exact")

    universal_exact = [r for r in db.scalars(select(UniversalRole)) if _matches_exact_title(r.canonical_name) or ("UNI-" + r.slug).upper() in explicit_ids]
    if universal_exact:
        return classify([
            dict(
                canonical_role_id="UNI-" + r.slug,
                canonical_title=r.canonical_name,
                display_title=r.canonical_name,
                domain=r.domain.name,
                industry=r.default_industry,
                seniority=requested_seniority.name if requested_seniority else "Mid-level",
                pathway_type=r.pathway_type,
                role_family=r.role_family,
                disambiguation_hint=r.description,
                evidence={"source": "universal_roles", "record_id": r.id, "slug": r.slug},
            )
            for r in universal_exact
        ], forced_match_type="exact")

    taxonomy_exact = [r for r in db.scalars(select(TaxonomyRole)) if _matches_exact_title(r.name) or f"TAX-{r.id}" in explicit_ids]
    if taxonomy_exact:
        return classify([
            dict(
                canonical_role_id=f"TAX-{r.id}",
                canonical_title=r.name,
                display_title=r.name,
                domain=r.domain.name,
                industry=r.default_industry,
                seniority="Mid-level",
                pathway_type="individual_contributor",
                role_family=r.domain.name,
                disambiguation_hint=r.description,
                evidence={"source": "taxonomy_roles", "record_id": r.id},
            )
            for r in taxonomy_exact
        ], forced_match_type="exact")

    from app.models import CanonicalOccupation
    can_occs_exact = [
        c for c in db.scalars(select(CanonicalOccupation))
        if c.id.upper() in explicit_ids or _matches_exact_title(c.standard_title) or _matches_exact_title(c.display_title)
    ]
    if can_occs_exact:
        return classify([
            dict(
                canonical_role_id=c.id,
                canonical_title=c.standard_title,
                display_title=c.display_title,
                domain=c.family.name if c.family else "General",
                industry="Cross-Industry",
                seniority=requested_seniority.name if requested_seniority else "Mid-level",
                pathway_type="management" if c.is_management else "individual_contributor",
                role_family=c.family.name if c.family else "General",
                disambiguation_hint=c.description,
                evidence={"source": "canonical_occupations", "record_id": c.id},
            )
            for c in can_occs_exact
        ], forced_match_type="exact")

    if explicit_ids:
        return dict(
            status="unknown", match_type="invalid_role_id", is_ambiguous=False,
            is_plausible=False, query=raw, message="No visible role matches this canonical ID.",
        )

    # Clarify ambiguous generic queries and governed aliases after exact-title lookup.
    # Check explicitly flagged multi-candidate abbreviations first (e.g. PM, Auditor)
    explicit_ambig_aliases = list(db.scalars(select(RoleAlias).where(RoleAlias.is_active.is_(True), RoleAlias.normalized_alias.in_({raw_norm_key, normalized}))))
    if explicit_ambig_aliases:
        amb_ids = {a.canonical_role_id for a in explicit_ambig_aliases}
        all_amb_rows = [mapping for mapping in active_abbrevs if mapping.canonical_role_id in amb_ids]
        if any(mapping.is_ambiguous for mapping in all_amb_rows):
            if len(all_amb_rows) > 1:
                return classify([
                    dict(
                        canonical_role_id=record.canonical_role_id,
                        canonical_title=record.canonical_title,
                        display_title=f"{record.canonical_title} ({record.display_abbreviation})" if record.display_abbreviation else record.canonical_title,
                        domain=record.domain,
                        industry=record.industry,
                        seniority=record.seniority,
                        pathway_type=record.pathway_type,
                        abbreviation=record.display_abbreviation,
                        disambiguation_hint=record.disambiguation_hint,
                        evidence={"source": "role_abbreviation_mappings", "record_id": record.id, "canonical_role_id": record.canonical_role_id},
                    )
                    for record in all_amb_rows
                ])

    if normalized in AMBIGUOUS_GENERIC_ROLES:
        candidates = sorted(
            (mapping for mapping in active_abbrevs if normalized in mapping.canonical_title.lower()),
            key=lambda mapping: (mapping.canonical_title, mapping.canonical_role_id),
        )[:8]
        if len(candidates) > 1:
            return classify([
                dict(
                    canonical_role_id=r.canonical_role_id,
                    canonical_title=r.canonical_title,
                    display_title=r.canonical_title,
                    domain=r.domain,
                    industry=r.industry,
                    seniority=r.seniority,
                    pathway_type=r.pathway_type,
                    disambiguation_hint=r.disambiguation_hint,
                    evidence={"source": "role_abbreviation_mappings", "record_id": r.id},
                )
                for r in candidates
            ])

    # Tier 2: Governed Alias & Normalized-Abbreviation Matching (only after exact match check)
    raw_vk = variant_key(raw)
    exp_vk = variant_key(expanded)
    primary_keys = {raw_norm_key, normalized, expanded, raw_tk, raw_vk, exp_vk}
    primary_keys = {k for k in primary_keys if k}

    primary_aliases = list(db.scalars(select(RoleAlias).where(RoleAlias.is_active.is_(True), RoleAlias.normalized_alias.in_(primary_keys))))
    primary_alias_ids = {a.canonical_role_id for a in primary_aliases} | explicit_ids
    primary_mapped = [
        m for m in active_abbrevs
        if m.canonical_role_id in primary_alias_ids
        or _normalize_token(m.canonical_title) in primary_keys
        or variant_key(m.canonical_title) in primary_keys
        or _normalize_token(m.abbreviation) in primary_keys
    ]

    if primary_aliases or primary_mapped:
        mapped = primary_mapped
        title_keys = set(primary_keys)
    else:
        alias_keys = set(primary_keys)
        if base_norm:
            base_expanded = re.sub(r"\bdev\b", "developer", base_norm)
            base_expanded = re.sub(r"\beng\b", "engineer", base_expanded)
            alias_keys.update({base_norm, base_expanded, title_key(base_norm), variant_key(base_norm), variant_key(base_expanded)})
        alias_keys = {k for k in alias_keys if k}
        aliases = list(db.scalars(select(RoleAlias).where(RoleAlias.is_active.is_(True), RoleAlias.normalized_alias.in_(alias_keys))))
        alias_ids = {a.canonical_role_id for a in aliases} | explicit_ids
        mapped = [
            m for m in active_abbrevs
            if m.canonical_role_id in alias_ids
            or _normalize_token(m.canonical_title) in alias_keys
            or variant_key(m.canonical_title) in alias_keys
        ]
        title_keys = set(alias_keys)

    if len(mapped) == 1:
        title_keys.add(_normalize_token(mapped[0].canonical_title))

    if mapped:
        seen_m: dict[tuple[str, str], RoleAbbreviationMapping] = {}
        for m in mapped:
            k_m = (_normalize_token(m.canonical_title), m.seniority)
            if k_m not in seen_m or str(m.canonical_role_id).startswith("CAT-"):
                seen_m[k_m] = m
        mapped = list(seen_m.values())

    official = []
    if company_id and not mapped:
        official = list(db.scalars(select(JobRole).where(
            func.lower(JobRole.job_title).in_(title_keys),
            JobRole.company_id == company_id,
        ).order_by(JobRole.id)))

    if official:
        values = [
            dict(
                canonical_role_id="OFFICIAL-" + role.id,
                canonical_title=role.job_title,
                display_title=role.job_title,
                domain=role.department.name,
                industry=role.industry,
                seniority=role.career_level,
                pathway_type="individual_contributor",
                role_family=role.job_family,
                disambiguation_hint=f"Organisation role in {role.industry}",
                evidence={"source": "job_roles", "record_id": role.id, "company_id": role.company_id},
            )
            for role in official
        ]
        return classify(values)

    if mapped:
        values = []
        for record in mapped:
            assignment = db.get(RoleSeniority, record.canonical_role_id)
            values.append(dict(
                canonical_role_id=record.canonical_role_id,
                canonical_title=record.canonical_title,
                display_title=f"{record.canonical_title} ({record.display_abbreviation})" if record.display_abbreviation else record.canonical_title,
                domain=record.domain,
                industry=record.industry,
                seniority=record.seniority,
                pathway_type=record.pathway_type,
                abbreviation=record.display_abbreviation,
                disambiguation_hint=record.disambiguation_hint,
                role_family=assignment.role_family if assignment else record.domain,
                seniority_code=assignment.seniority_code if assignment else None,
                evidence={"source": "role_abbreviation_mappings", "record_id": record.id, "canonical_role_id": record.canonical_role_id},
            ))
        return classify(values)

    # Check UniversalRole aliases via same_role / title_key before falling through
    for r in db.scalars(select(UniversalRole)):
        r_aliases = [r.canonical_name] + list(r.aliases_json or [])
        if any(
            _normalize_token(a) in title_keys
            or (variant_key(a) and variant_key(a) in title_keys and title_rank(a) == title_rank(raw))
            for a in r_aliases
        ):
            return classify([dict(
                canonical_role_id="UNI-" + r.slug,
                canonical_title=r.canonical_name,
                display_title=r.canonical_name,
                domain=r.domain.name,
                industry=r.default_industry,
                seniority=requested_seniority.name if requested_seniority else "Mid-level",
                pathway_type=r.pathway_type,
                role_family=r.role_family,
                disambiguation_hint=r.description,
                evidence={"source": "universal_roles", "record_id": r.id, "slug": r.slug},
            )])

    # Tier 3: Validated semantic / disentangler resolution (never conflate seniority or partial new roles)
    from app.services.universal_title_disentangler import disentangle_job_title
    parsed = disentangle_job_title(raw, db=db)
    if parsed.canonical_occupation_id:
        occ = db.get(CanonicalOccupation, parsed.canonical_occupation_id)
        if occ and (same_role(raw, occ.standard_title) or (parsed.confidence_score >= 0.85 and title_rank(raw) == title_rank(occ.standard_title))):
            return classify([dict(
                canonical_role_id=occ.id,
                canonical_title=occ.standard_title,
                display_title=occ.display_title,
                domain=occ.family.name if occ.family else "General",
                industry="Cross-Industry",
                seniority=parsed.seniority,
                pathway_type="management" if occ.is_management else "individual_contributor",
                role_family=occ.family.name if occ.family else "General",
                disambiguation_hint=occ.description,
                evidence={"source": "canonical_occupations", "record_id": occ.id, "disentangler": parsed.to_dict()},
            )])

    # Dynamically fetch top suggested contexts from PostgreSQL
    suggested_contexts = []
    try:
        domains = list(db.scalars(
            select(UniversalDomain)
            .join(UniversalDomain.industry)
            .order_by(UniversalDomain.name)
            .limit(10)
        ))
        suggested_contexts = [
            {"domain": d.name, "industry": d.industry.name if d.industry else "General"}
            for d in domains
        ]
    except Exception as exc:
        import logging
        logging.getLogger("canonical_role_engine").warning("Failed to fetch suggested contexts: %s", exc)
        suggested_contexts = []

    return dict(status="unknown",match_type="unknown",is_ambiguous=False,query=raw,normalized_role=parsed.clean_role_title or expanded,
        normalized_seniority=parsed.seniority or (requested_seniority.name if requested_seniority else None),
        disentangled_dimensions=parsed.to_dict(),
        clarification={
            "type": "unlisted_role",
            "question": f"Role '{raw}' is unlisted in the canonical taxonomy. Select an approved role or request taxonomy review.",
            "suggested_contexts": suggested_contexts,
            "candidates": [],
        })
