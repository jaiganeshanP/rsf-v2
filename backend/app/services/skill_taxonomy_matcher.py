"""Skill taxonomy integration, extraction, classification, and review workflow.

Reuses and ports the Skillprint reference project's:
- `db/catalog/skills-catalogue.csv` (257 curated skills + aliases + types)
- `src/server/terms.ts` (59 variant spelling equivalence groups)
- `src/server/market/extract.ts` (synonyms, case-sensitive tokens, excludes, candidate discovery)
- `src/server/market/catalogue.ts` (boilerplate stripping and catalogue seeding)
- `src/server/modules/skills.ts` & `market.ts` (parent-child / related links, candidate triage, 2-step approval)

Preserves all existing RSF Skill IDs (`S001..`), Pixel IDs (`PX-...`), tenant isolation,
`SkillIdentityTerm` duplicate protection, and `DataChangeHistory` audit trails.
"""
from __future__ import annotations

import csv
import re
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.auth import get_scoped_company_id
from app.models import (
    Category,
    DataChangeHistory,
    MarketJobPosting,
    MarketPostingSkill,
    MasterTermMapping,
    Skill,
    SkillCandidateTerm,
    SkillCanonicalIdentity,
    SkillIdentityTerm,
    SkillLibraryMetadata,
    SkillRelationship,
    User,
)
from app.services.role_normalizer import canonical_spelling, spellings_of, title_key
from app.services.skill_uniqueness import identity_key, lock_dictionary, reserve_terms
from app.services.validator import SKILL_SYNONYMS, normalize_skill_name

CATALOGUE_CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "skills_catalogue_seed.csv"

# Ported from Skillprint src/server/market/extract.ts
CASED_TOKENS: frozenset[str] = frozenset(
    {"C", "R", "Go", "SAS", "SAP", "AI", "ML", "BI", "QA", "QC", "IT", "HR", "SQL", "AWS", "GCP", "CI", "CD"}
)

EXTRACTION_SYNONYMS: dict[str, str] = {
    "k8s": "Kubernetes",
    "kube": "Kubernetes",
    "postgres": "PostgreSQL",
    "psql": "PostgreSQL",
    "mssql": "Microsoft SQL Server",
    "sql server": "Microsoft SQL Server",
    "tsql": "Microsoft SQL Server",
    "t-sql": "Microsoft SQL Server",
    "plsql": "Oracle Database",
    "pl/sql": "Oracle Database",
    "golang": "Golang",
    "Go": "Golang",
    "go lang": "Golang",
    "csharp": "C#",
    "c sharp": "C#",
    "cpp": "C++",
    "c plus plus": "C++",
    "dotnet": ".NET",
    "dot net": ".NET",
    "asp.net": ".NET",
    ".net core": ".NET",
    "reactjs": "React",
    "react.js": "React",
    "nodejs": "Node.js",
    "node js": "Node.js",
    "vuejs": "Vue.js",
    "vue js": "Vue.js",
    "vue": "Vue.js",
    "nextjs": "Next.js",
    "next js": "Next.js",
    "sklearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "ga4": "Google Analytics 4",
    "gsc": "Google Search Console",
    "nlp": "Natural Language Processing",
    "llm": "Large Language Models",
    "llms": "Large Language Models",
    "genai": "Generative AI",
    "gen ai": "Generative AI",
    "mlops": "MLOps",
    "ml ops": "MLOps",
    "devsecops": "DevSecOps",
    "cicd": "CI/CD Pipelines",
    "ci/cd": "CI/CD Pipelines",
    "iac": "Infrastructure as Code",
    "powerbi": "Power BI",
    "ms excel": "Microsoft Excel",
    "excel": "Microsoft Excel",
    "vba": "VBA",
    "aws": "Amazon Web Services (AWS)",
    "gcp": "Google Cloud Platform (GCP)",
    "ms azure": "Microsoft Azure",
    "azure": "Microsoft Azure",
    "kibana": "Elasticsearch",
    "elk stack": "Elasticsearch",
    "opensearch": "Elasticsearch",
    "ifrs": "IFRS",
    "us gaap": "GAAP",
    "kyc": "KYC & AML Compliance",
    "aml": "Anti-Money Laundering (AML)",
    "sox": "SOX Compliance",
    "gdpr": "Data Privacy & GDPR",
    "hipaa": "HIPAA Compliance",
    "hl7": "HL7 & FHIR",
    "fhir": "HL7 & FHIR",
    "ehr": "EHR Systems",
    "emr": "EHR Systems",
}

EXTRACTION_EXCLUDE: frozenset[str] = frozenset(
    {
        "equal opportunity", "equal employment", "equal opportunity employer", "affirmative action",
        "reasonable accommodation", "diversity and inclusion", "work environment", "benefits package",
        "health insurance", "dental insurance", "vision insurance", "paid time off", "parental leave",
        "401k", "salary range", "base salary", "job description", "job summary", "key responsibilities",
        "preferred qualifications", "minimum qualifications", "basic qualifications", "bachelor degree",
        "master degree", "years of experience", "strong communication", "team player", "self starter",
        "fast paced", "remote work", "hybrid work", "full time", "part time", "privacy policy",
        "applicant privacy", "cookie policy", "click apply", "apply now", "microsoft office",
        "company overview", "about us", "our mission", "what you will do", "what we offer",
    }
)

# Emerging technical candidate terms ported from Skillprint CANDIDATE_TERMS
KNOWN_CANDIDATE_LEXICON: tuple[tuple[str, str, str], ...] = (
    ("OpenTelemetry", "Software & Platforms", "Instrument distributed traces, metrics, and logs using OpenTelemetry."),
    ("ClickHouse", "Software & Platforms", "Design and query high-throughput columnar analytical tables in ClickHouse."),
    ("DuckDB", "Tools & Applications", "Run fast in-process analytical SQL queries over columnar datasets with DuckDB."),
    ("LangGraph", "Frameworks & Technologies", "Orchestrate stateful multi-step LLM agent workflows with LangGraph."),
    ("pgvector", "Software & Platforms", "Store and query dense vector embeddings in PostgreSQL using pgvector."),
    ("dbt", "Tools & Applications", "Transform, test, and document modular SQL analytics models in dbt."),
    ("Apache Airflow", "Software & Platforms", "Author and schedule directed acyclic data workflows with Apache Airflow."),
    ("Snowflake", "Software & Platforms", "Manage cloud data warehousing, virtual warehouses, and SQL analytics in Snowflake."),
    ("Databricks", "Software & Platforms", "Build lakehouse ETL pipelines and ML workloads on Databricks."),
    ("Polars", "Frameworks & Technologies", "Process high-speed multi-threaded DataFrames in Python or Rust with Polars."),
    ("Playwright", "Frameworks & Technologies", "Write reliable end-to-end browser automation and verification suites in Playwright."),
    ("FastAPI", "Frameworks & Technologies", "Build typed, high-performance REST APIs and OpenAPI schemas in FastAPI."),
    ("Pydantic", "Frameworks & Technologies", "Enforce runtime data validation and schema serialization using Pydantic."),
    ("GraphQL", "Programming & Query Languages", "Design typed schemas, resolvers, and federated GraphQL APIs."),
    ("gRPC", "Frameworks & Technologies", "Build low-latency strongly typed service RPC contracts with gRPC and Protobuf."),
    ("WebAssembly", "Programming & Query Languages", "Compile portable high-speed binary modules for browser or edge runtimes using WebAssembly."),
    ("eBPF", "Technical Methods", "Implement kernel-level observability, tracing, and networking probes with eBPF."),
    ("ArgoCD", "Tools & Applications", "Automate declarative Kubernetes GitOps deployments using ArgoCD."),
    ("Prometheus", "Software & Platforms", "Collect time-series infrastructure and application metrics using Prometheus."),
    ("Grafana", "Tools & Applications", "Build operational observability dashboards and alert rules in Grafana."),
)

# Curated parent-child & related skill taxonomy links integrated with Skillprint catalogue
CURATED_PARENT_LINKS: tuple[tuple[str, str], ...] = (
    ("Django", "Python"),
    ("Flask Framework", "Python"),
    ("pandas", "Python"),
    ("scikit-learn", "Python"),
    ("PyTorch", "Deep Learning"),
    ("TensorFlow", "Deep Learning"),
    ("Deep Learning", "Machine Learning"),
    ("Natural Language Processing", "Machine Learning"),
    ("Computer Vision", "Machine Learning"),
    ("MLOps", "Machine Learning"),
    ("Prompt Engineering", "Large Language Models"),
    ("Power BI", "Data Visualization"),
    ("Tableau", "Data Visualization"),
    ("PostgreSQL", "SQL"),
    ("Oracle Database", "SQL"),
    ("Spring Boot", "Java"),
    ("Angular", "TypeScript"),
    ("Vue.js", "JavaScript"),
    ("Next.js", "React"),
    (".NET", "C#"),
    ("Kubernetes", "Docker"),
    ("Docker", "Containerization"),
)

CURATED_RELATED_LINKS: tuple[tuple[str, str], ...] = (
    ("Kubernetes", "Terraform"),
    ("PyTorch", "TensorFlow"),
    ("Power BI", "Tableau"),
    ("PostgreSQL", "MongoDB"),
    ("Apache Kafka", "Microservices Architecture"),
    ("Elasticsearch", "Redis"),
    ("HTML & CSS", "JavaScript"),
    ("Bash Scripting", "PowerShell"),
    ("Git", "CI/CD Pipelines"),
)

_BOILERPLATE_RE = re.compile(
    r"(?:equal\s+opportunity\s+employer|reasonable\s+accommodation|applicant\s+privacy|we\s+are\s+an\s+equal|all\s+qualified\s+applicants\s+will\s+receive|compensation\s+&\s+benefits|401\(k\)).*$",
    flags=re.IGNORECASE | re.DOTALL,
)


def strip_boilerplate(jd_text: str) -> str:
    """Remove EEO / privacy / cookie boilerplate from job description text (Skillprint catalogue.ts)."""
    if not jd_text:
        return ""
    cleaned = _BOILERPLATE_RE.sub("", jd_text)
    return re.sub(r"\s+", " ", cleaned).strip()


@lru_cache(maxsize=8192)
def flex_pattern(term: str, *, case_sensitive: bool = False) -> re.Pattern[str]:
    """Build boundary-aware regex for a skill or alias, respecting symbols (C#, C++, .NET)."""
    stripped = (term or "").strip()
    escaped = re.escape(stripped)
    # Replace whitespace runs cleanly
    escaped = re.sub(r"(\\ )+", r"\\s+", escaped)
    pattern = rf"(?<![A-Za-z0-9_]){escaped}(?![A-Za-z0-9_])"
    flags = 0 if case_sensitive else re.IGNORECASE
    return re.compile(pattern, flags)


def _skill_slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", (name or "").strip().lower()).strip("_") or "technical_methods"


def _resolve_valid_category(raw_cat: str) -> str:
    cat = (raw_cat or "").strip()
    valid = {
        "Business & Professional Skills",
        "Frameworks & Technologies",
        "Industry Knowledge",
        "Interpersonal Skills",
        "Programming & Query Languages",
        "Software & Platforms",
        "Technical Methods",
        "Tools & Applications",
        "Technical",
        "Functional",
    }
    return cat if cat in valid else "Technical Methods"


def _resolve_valid_type(raw_type: str) -> str:
    t = (raw_type or "").strip()
    return t if t in {"Technical / functional / industry", "Interpersonal", "Technical", "Functional"} else "Technical / functional / industry"


def seed_skillprint_catalogue(db: Session) -> dict[str, int]:
    """Idempotently integrate Skillprint's 257-skill catalogue, synonyms, and parent/related edges into PostgreSQL.

    Strictly preserves all existing Skill IDs (`S001..`), Pixel IDs (`PX-...`), and tenant skills.
    """
    lock_dictionary(db)
    existing_categories = {c.name.strip().lower(): c.slug for c in db.scalars(select(Category))}
    existing_cat_slugs = set(existing_categories.values())

    def _ensure_category_slug(cat_name: str) -> str:
        low = (cat_name or "").strip().lower()
        if low in existing_categories:
            return existing_categories[low]
        slug = _skill_slug(cat_name)
        if slug not in existing_cat_slugs:
            db.add(Category(slug=slug, name=cat_name, description=f"Skill taxonomy category: {cat_name}"))
            db.flush()
            existing_cat_slugs.add(slug)
        existing_categories[low] = slug
        return slug

    existing_skills = list(db.scalars(select(Skill)))
    # Imported legacy skills predate category_slug. Backfill them with a
    # canonical category before adding newer catalogue skills.
    for skill in existing_skills:
        if not skill.category_slug:
            skill.category_slug = _ensure_category_slug(skill.category or "Uncategorized")
    db.flush()
    existing_meta = {m.skill_id: m for m in db.scalars(select(SkillLibraryMetadata))}
    reserved = {t.normalized_term for t in db.scalars(select(SkillIdentityTerm).where(SkillIdentityTerm.scope_key == "global"))}

    by_ikey: dict[str, Skill] = {}
    for s in existing_skills:
        ik = identity_key(s.name)
        if ik:
            by_ikey.setdefault(ik, s)

    inserted_skills = 0
    seeded_mappings = 0
    seeded_rels = 0

    if CATALOGUE_CSV_PATH.exists():
        with open(CATALOGUE_CSV_PATH, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            csv_rows = list(reader)

        for row in csv_rows:
            name = (row.get("name") or "").strip()
            definition = (row.get("definition") or "").strip()
            category = _resolve_valid_category(row.get("category") or "")
            skill_type = _resolve_valid_type(row.get("type") or "")
            raw_aliases = [a.strip() for a in str(row.get("aliases") or "").split(";") if a.strip()]
            if not name or not definition:
                continue

            ik = identity_key(name)
            skill_obj = by_ikey.get(ik)
            if not skill_obj:
                # Check if an existing skill already claimed any of the identity keys
                all_keys = {k for k in [ik, *(identity_key(a) for a in raw_aliases)] if k}
                conflict_term = db.scalar(
                    select(SkillIdentityTerm).where(
                        SkillIdentityTerm.scope_key == "global",
                        SkillIdentityTerm.normalized_term.in_(all_keys),
                    )
                )
                if conflict_term:
                    skill_obj = db.get(Skill, conflict_term.skill_id)
                else:
                    new_id = "CS" + uuid4().hex[:26].upper()
                    cat_slug = _ensure_category_slug(category)
                    skill_obj = Skill(
                        id=new_id,
                        name=name,
                        category=category,
                        category_slug=cat_slug,
                        definition=definition,
                        skill_type=skill_type,
                    )
                    db.add(skill_obj)
                    db.flush()
                    by_ikey[ik] = skill_obj
                    inserted_skills += 1

                    meta = SkillLibraryMetadata(
                        skill_id=skill_obj.id,
                        company_id=None,
                        details={
                            "aliases": raw_aliases,
                            "source": "Skillprint Curated Catalogue",
                            "source_type": "Industry Framework",
                        },
                        version=1,
                    )
                    db.add(meta)
                    db.add(SkillCanonicalIdentity(skill_id=skill_obj.id, scope_key="global", normalized_name=ik))
                    existing_meta[skill_obj.id] = meta

            if skill_obj:
                meta = existing_meta.get(skill_obj.id)
                if meta and raw_aliases:
                    cur_aliases = list((meta.details or {}).get("aliases", []))
                    merged_aliases = sorted(set(cur_aliases + raw_aliases))
                    if merged_aliases != cur_aliases:
                        meta.details = {**(meta.details or {}), "aliases": merged_aliases}
                # Safely reserve unclaimed identity terms without triggering conflicts
                for term_candidate in [skill_obj.name, *raw_aliases]:
                    t_ik = identity_key(term_candidate)
                    if t_ik and t_ik not in reserved:
                        db.add(SkillIdentityTerm(skill_id=skill_obj.id, scope_key="global", normalized_term=t_ik))
                        reserved.add(t_ik)

                # Upsert MasterTermMapping synonyms for CSV aliases
                for alias in raw_aliases:
                    src_l = alias.strip().lower()
                    if not src_l or src_l == skill_obj.name.lower():
                        continue
                    exists_mtm = db.scalar(
                        select(MasterTermMapping).where(
                            MasterTermMapping.mapping_type == "synonym",
                            func.lower(MasterTermMapping.source_term) == src_l,
                        )
                    )
                    if not exists_mtm:
                        db.add(
                            MasterTermMapping(
                                mapping_type="synonym",
                                source_term=alias.strip(),
                                target_term=skill_obj.name,
                                category=category,
                            )
                        )
                        seeded_mappings += 1

        db.flush()

    # Backfill EXTRACTION_SYNONYMS & SKILL_SYNONYMS into MasterTermMapping when target exists
    for src, tgt in [*EXTRACTION_SYNONYMS.items(), *SKILL_SYNONYMS.items()]:
        tgt_skill = by_ikey.get(identity_key(tgt))
        if not tgt_skill:
            continue
        m_type = "short_form" if (len(src) <= 5 and " " not in src) else "synonym"
        src_l = src.strip().lower()
        exists_mtm = db.scalar(
            select(MasterTermMapping).where(
                MasterTermMapping.mapping_type == m_type,
                func.lower(MasterTermMapping.source_term) == src_l,
            )
        )
        if not exists_mtm:
            db.add(
                MasterTermMapping(
                    mapping_type=m_type,
                    source_term=src.strip(),
                    target_term=tgt_skill.name,
                    category=tgt_skill.category,
                )
            )
            seeded_mappings += 1

    # Seed curated parent-child (`part_of`) and related (`related_to`) links in SkillRelationship
    for child_name, parent_name in CURATED_PARENT_LINKS:
        child = by_ikey.get(identity_key(child_name))
        parent = by_ikey.get(identity_key(parent_name))
        if child and parent and child.id != parent.id:
            exists_rel = db.scalar(
                select(SkillRelationship).where(
                    SkillRelationship.source_skill_id == child.id,
                    SkillRelationship.target_skill_id == parent.id,
                    SkillRelationship.relationship_type == "part_of",
                )
            )
            if not exists_rel:
                db.add(
                    SkillRelationship(
                        source_skill_id=child.id,
                        target_skill_id=parent.id,
                        relationship_type="part_of",
                        is_directed=True,
                        confidence_score=0.95,
                        source="skillprint_catalogue",
                        approval_status="approved",
                    )
                )
                seeded_rels += 1
            meta = existing_meta.get(child.id)
            if meta and not (meta.details or {}).get("parent_skill_id"):
                meta.details = {**(meta.details or {}), "parent_skill_id": parent.id}

    for left_name, right_name in CURATED_RELATED_LINKS:
        left = by_ikey.get(identity_key(left_name))
        right = by_ikey.get(identity_key(right_name))
        if left and right and left.id != right.id:
            exists_rel = db.scalar(
                select(SkillRelationship).where(
                    SkillRelationship.source_skill_id == left.id,
                    SkillRelationship.target_skill_id == right.id,
                    SkillRelationship.relationship_type == "related_to",
                )
            )
            if not exists_rel:
                db.add(
                    SkillRelationship(
                        source_skill_id=left.id,
                        target_skill_id=right.id,
                        relationship_type="related_to",
                        is_directed=False,
                        confidence_score=0.9,
                        source="skillprint_catalogue",
                        approval_status="approved",
                    )
                )
                seeded_rels += 1

    db.flush()
    return {
        "inserted_skills": inserted_skills,
        "seeded_mappings": seeded_mappings,
        "seeded_relationships": seeded_rels,
        "total_skills": len(by_ikey),
    }


def _load_taxonomy_lookup(db: Session, company_id: str | None = None) -> dict[str, Any]:
    skills = list(db.scalars(select(Skill).order_by(Skill.id)))
    meta_map = {m.skill_id: m for m in db.scalars(select(SkillLibraryMetadata))}
    mtms = list(db.scalars(select(MasterTermMapping)))
    rels = list(db.scalars(select(SkillRelationship).where(SkillRelationship.approval_status == "approved")))
    id_terms = list(db.scalars(select(SkillIdentityTerm)))

    visible_skills: dict[str, Skill] = {}
    exact_map: dict[str, Skill] = {}
    alias_map: dict[str, Skill] = {}
    abbrev_map: dict[str, Skill] = {}
    variant_map: dict[str, Skill] = {}
    skill_aliases: dict[str, set[str]] = {}

    for s in skills:
        meta = meta_map.get(s.id)
        if company_id and meta and meta.company_id and meta.company_id != company_id:
            continue
        if not company_id and meta and meta.company_id:
            # Global view excludes company-private skills
            continue
        visible_skills[s.id] = s
        ik = identity_key(s.name)
        exact_map[s.name.strip().casefold()] = s
        if ik:
            exact_map.setdefault(ik, s)
        for sp in spellings_of(s.name):
            variant_map.setdefault(sp.casefold(), s)
        tk = title_key(s.name)
        if tk:
            variant_map.setdefault(tk, s)

        aliases = list((meta.details or {}).get("aliases", [])) if meta else []
        skill_aliases[s.id] = set(aliases)
        for al in aliases:
            al_l = al.strip().casefold()
            al_ik = identity_key(al)
            if len(al.strip()) <= 5 and al.strip().isupper():
                abbrev_map.setdefault(al_l, s)
            else:
                alias_map.setdefault(al_l, s)
            if al_ik:
                alias_map.setdefault(al_ik, s)

    for it in id_terms:
        if it.skill_id in visible_skills:
            if it.scope_key == "global" or (company_id and it.scope_key == f"company:{company_id}"):
                alias_map.setdefault(it.normalized_term, visible_skills[it.skill_id])

    for m in mtms:
        tgt_s = exact_map.get(m.target_term.strip().casefold()) or exact_map.get(identity_key(m.target_term))
        if not tgt_s:
            continue
        src_l = m.source_term.strip().casefold()
        skill_aliases[tgt_s.id].add(m.source_term.strip())
        if m.mapping_type == "short_form":
            abbrev_map.setdefault(src_l, tgt_s)
        else:
            alias_map.setdefault(src_l, tgt_s)

    for src, tgt in EXTRACTION_SYNONYMS.items():
        tgt_s = exact_map.get(tgt.casefold()) or exact_map.get(identity_key(tgt))
        if tgt_s:
            src_l = src.casefold()
            skill_aliases[tgt_s.id].add(src)
            if len(src) <= 5 and " " not in src:
                abbrev_map.setdefault(src_l, tgt_s)
            else:
                alias_map.setdefault(src_l, tgt_s)

    parents_of: dict[str, list[dict[str, str]]] = {}
    children_of: dict[str, list[dict[str, str]]] = {}
    related_of: dict[str, list[dict[str, str]]] = {}

    for rel in rels:
        src_s = visible_skills.get(rel.source_skill_id)
        tgt_s = visible_skills.get(rel.target_skill_id)
        if not src_s or not tgt_s:
            continue
        if rel.relationship_type == "part_of":
            parents_of.setdefault(src_s.id, []).append(
                {"skill_id": tgt_s.id, "skill_name": tgt_s.name, "relationship_type": "part_of"}
            )
            children_of.setdefault(tgt_s.id, []).append(
                {"skill_id": src_s.id, "skill_name": src_s.name, "relationship_type": "has_child"}
            )
        else:
            related_of.setdefault(src_s.id, []).append(
                {"skill_id": tgt_s.id, "skill_name": tgt_s.name, "relationship_type": rel.relationship_type}
            )
            related_of.setdefault(tgt_s.id, []).append(
                {"skill_id": src_s.id, "skill_name": src_s.name, "relationship_type": rel.relationship_type}
            )

    return {
        "visible_skills": visible_skills,
        "meta_map": meta_map,
        "exact_map": exact_map,
        "alias_map": alias_map,
        "abbrev_map": abbrev_map,
        "variant_map": variant_map,
        "skill_aliases": skill_aliases,
        "parents_of": parents_of,
        "children_of": children_of,
        "related_of": related_of,
    }


def classify_skill_term(db: Session, term: str, company_id: str | None = None) -> dict[str, Any]:
    """Classify a skill string deterministically against authoritative PostgreSQL skill taxonomy."""
    return _classify_skill_term(term, _load_taxonomy_lookup(db, company_id=company_id))


def _classify_skill_term(term: str, lookup: dict[str, Any]) -> dict[str, Any]:
    clean = (term or "").strip()
    if not clean:
        return {"term": clean, "classification": "invalid", "matched_skill": None, "parent_skills": [], "child_skills": [], "related_skills": []}

    key_cf = clean.casefold()
    key_ik = identity_key(clean)
    key_tk = title_key(clean)
    key_sp = canonical_spelling(clean)

    matched: Skill | None = None
    classification = "new_candidate"

    if key_cf in lookup["exact_map"]:
        matched = lookup["exact_map"][key_cf]
        classification = "exact"
    elif key_ik in lookup["exact_map"]:
        matched = lookup["exact_map"][key_ik]
        classification = "exact" if matched.name.casefold() == key_cf else "variant"
    elif key_cf in lookup["abbrev_map"] or (key_ik in lookup["abbrev_map"]):
        matched = lookup["abbrev_map"].get(key_cf) or lookup["abbrev_map"].get(key_ik)
        classification = "abbreviation"
    elif key_cf in lookup["alias_map"] or (key_ik in lookup["alias_map"]):
        matched = lookup["alias_map"].get(key_cf) or lookup["alias_map"].get(key_ik)
        classification = "synonym"
    elif key_tk in lookup["variant_map"] or key_sp in lookup["variant_map"]:
        matched = lookup["variant_map"].get(key_tk) or lookup["variant_map"].get(key_sp)
        classification = "variant"

    if matched is None:
        return {
            "term": clean,
            "normalized_term": normalize_skill_name(clean),
            "classification": "new_candidate",
            "matched_skill": None,
            "synonyms": [],
            "parent_skills": [],
            "child_skills": [],
            "related_skills": [],
        }

    meta = lookup["meta_map"].get(matched.id)
    parents = list(lookup["parents_of"].get(matched.id, []))
    if meta and (meta.details or {}).get("parent_skill_id"):
        pid = meta.details["parent_skill_id"]
        if pid in lookup["visible_skills"] and not any(p["skill_id"] == pid for p in parents):
            parents.append({"skill_id": pid, "skill_name": lookup["visible_skills"][pid].name, "relationship_type": "part_of"})

    return {
        "term": clean,
        "normalized_term": matched.name,
        "classification": classification,
        "matched_skill": {
            "id": matched.id,
            "name": matched.name,
            "category": matched.category,
            "skill_type": matched.skill_type,
            "definition": matched.definition,
            "scope": "Company" if (meta and meta.company_id) else "Global",
            "company_id": meta.company_id if meta else None,
        },
        "synonyms": sorted(lookup["skill_aliases"].get(matched.id, set())),
        "parent_skills": parents,
        "child_skills": list(lookup["children_of"].get(matched.id, [])),
        "related_skills": list(lookup["related_of"].get(matched.id, [])),
    }


def extract_skills_and_candidates_from_text(
    db: Session,
    *,
    title: str = "",
    jd_text: str = "",
    explicit_skills: list[str] | tuple[str, ...] = (),
    company_id: str | None = None,
) -> dict[str, Any]:
    """Extract authoritative matched skills and unmapped new skill candidates from posting text."""
    return _extract_skills(title, jd_text, explicit_skills, _load_taxonomy_lookup(db, company_id=company_id))


def _extract_skills(
    title: str, jd_text: str, explicit_skills: list[str] | tuple[str, ...], lookup: dict[str, Any],
) -> dict[str, Any]:
    cleaned_body = strip_boilerplate(jd_text)
    full_text = f"{title}\n{cleaned_body}".strip()

    matched_by_id: dict[str, dict[str, Any]] = {}
    candidates_by_norm: dict[str, dict[str, Any]] = {}

    # 1. Explicit structured skills list
    for raw_sk in explicit_skills:
        cls_res = _classify_skill_term(raw_sk, lookup)
        ms = cls_res["matched_skill"]
        if ms:
            matched_by_id[ms["id"]] = {
                "skill_id": ms["id"],
                "skill_name": ms["name"],
                "category": ms["category"],
                "match_kind": cls_res["classification"],
            }
        else:
            norm = normalize_skill_name(raw_sk)
            if len(norm) >= 2 and norm.lower() not in EXTRACTION_EXCLUDE:
                candidates_by_norm.setdefault(
                    identity_key(norm) or norm.lower(),
                    {
                        "term": norm,
                        "detected_category": "Technical Methods",
                        "proposed_definition": f"Apply {norm} in operational delivery and role workflows.",
                        "classification": "new_candidate",
                    },
                )

    # 2. Match library skills + aliases in text body using boundary regexes
    if full_text:
        for sid, skill in lookup["visible_skills"].items():
            terms_to_check = [skill.name, *sorted(lookup["skill_aliases"].get(sid, set()))]
            matched_via = None
            for term in terms_to_check:
                if len(term.strip()) < 1:
                    continue
                is_cased = term.strip() in CASED_TOKENS
                pat = flex_pattern(term.strip(), case_sensitive=is_cased)
                if pat.search(full_text):
                    classification = _classify_skill_term(term, lookup)
                    resolved = classification["matched_skill"]
                    if not resolved or resolved["id"] != sid:
                        continue
                    matched_via = classification["classification"]
                    break
            if matched_via:
                matched_by_id.setdefault(
                    sid,
                    {
                        "skill_id": sid,
                        "skill_name": skill.name,
                        "category": skill.category,
                        "match_kind": matched_via,
                    },
                )

        # 3. Discover known emerging candidate lexicon terms NOT yet in authoritative skills
        for cand_name, cand_cat, cand_def in KNOWN_CANDIDATE_LEXICON:
            c_ik = identity_key(cand_name)
            if c_ik in lookup["exact_map"] or c_ik in lookup["alias_map"]:
                continue
            is_cased = cand_name in CASED_TOKENS
            if flex_pattern(cand_name, case_sensitive=is_cased).search(full_text):
                candidates_by_norm.setdefault(
                    c_ik,
                    {
                        "term": cand_name,
                        "detected_category": cand_cat,
                        "proposed_definition": cand_def,
                        "classification": "new_candidate",
                    },
                )

        # 4. Discover parenthetical acronyms or explicit capitalized tech phrases ("experience with X")
        for m in re.finditer(r"(?:experience\s+with|proficiency\s+in|knowledge\s+of|using)\s+([A-Z][A-Za-z0-9.+#-]{2,30}(?:\s+[A-Z][A-Za-z0-9.+#-]{1,20})?)", full_text):
            phrase = m.group(1).strip(".,;:")
            p_low = phrase.lower()
            p_ik = identity_key(phrase)
            if not p_ik or p_low in EXTRACTION_EXCLUDE:
                continue
            if p_ik in lookup["exact_map"] or p_ik in lookup["alias_map"] or p_ik in lookup["abbrev_map"]:
                continue
            if len(phrase) >= 3:
                candidates_by_norm.setdefault(
                    p_ik,
                    {
                        "term": phrase,
                        "detected_category": "Technical Methods",
                        "proposed_definition": f"Practical competency using {phrase} as evidenced in job specifications.",
                        "classification": "new_candidate",
                    },
                )

    return {
        "matched_skills": list(matched_by_id.values()),
        "candidate_terms": list(candidates_by_norm.values()),
    }


def upsert_skill_candidates_from_postings(
    db: Session,
    *,
    postings: list[dict[str, Any]],
    company_id: str | None = None,
    source_name: str | None = None,
    batch_uid: str | None = None,
    growth_run_uid: str | None = None,
) -> dict[str, Any]:
    """Compare posting skills & descriptions against PostgreSQL skills and stage new candidates for review."""
    run_id = growth_run_uid or f"SGR-{uuid4().hex[:10].upper()}"
    staged = 0
    updated = 0
    matched_total = 0

    if db.get_bind().dialect.name == "postgresql":
        db.execute(select(func.pg_advisory_xact_lock(
            func.hashtext("rsf.skill_candidate_terms"), func.hashtext(company_id or "__global__"),
        )))
    lookup = _load_taxonomy_lookup(db, company_id=company_id)
    candidates: dict[str, SkillCandidateTerm] = {}
    for item in postings:
        ext_res = _extract_skills(
            str(item.get("raw_title") or item.get("canonical_role") or ""),
            str(item.get("jd_text") or ""),
            item.get("skills") or [],
            lookup,
        )
        matched_total += len(ext_res["matched_skills"])
        employer_label = str(item.get("company") or item.get("source_name") or source_name or "Market Source").strip()
        role_label = str(item.get("canonical_role") or item.get("raw_title") or "Unmapped Role").strip()

        for cand in ext_res["candidate_terms"]:
            norm_key = (identity_key(cand["term"]) or cand["term"].lower())[:255]
            existing = candidates.get(norm_key) or db.scalar(
                select(SkillCandidateTerm).where(
                    SkillCandidateTerm.normalized_term == norm_key,
                    SkillCandidateTerm.company_id == company_id if company_id else SkillCandidateTerm.company_id.is_(None),
                ).order_by(SkillCandidateTerm.id).limit(1).with_for_update()
            )
            if existing:
                candidates[norm_key] = existing
                if existing.status not in ("Approved", "Added as Alias"):
                    existing.postings_count += 1
                    roles = list(existing.sample_roles_json or [])
                    if role_label and role_label not in roles:
                        roles = (roles + [role_label])[:8]
                        existing.sample_roles_json = roles
                    emps = list(existing.sample_employers_json or [])
                    if employer_label and employer_label not in emps:
                        emps = (emps + [employer_label])[:25]
                        existing.sample_employers_json = emps
                        existing.employers_count = len(emps)
                    if not existing.growth_run_uid:
                        existing.growth_run_uid = run_id
                    updated += 1
            else:
                new_id = f"SKC-{uuid4().hex[:12].upper()}"
                candidate = SkillCandidateTerm(
                    id=new_id,
                    company_id=company_id,
                    term=cand["term"][:255],
                    normalized_term=norm_key[:255],
                    detected_category=cand.get("detected_category") or "Technical Methods",
                    proposed_definition=cand.get("proposed_definition"),
                    postings_count=1,
                    employers_count=1,
                    sample_roles_json=[role_label] if role_label else [],
                    sample_employers_json=[employer_label] if employer_label else [],
                    source_batch_uid=batch_uid,
                    source_name=source_name,
                    match_classification="new_candidate",
                    status="Pending",
                    growth_run_uid=run_id,
                )
                db.add(candidate)
                candidates[norm_key] = candidate
                staged += 1

    db.flush()
    return {
        "growth_run_uid": run_id,
        "staged_candidates": staged,
        "updated_candidates": updated,
        "matched_library_skills": matched_total,
    }


def rescan_postings_for_skill_candidates(
    db: Session,
    *,
    user: User,
    min_employers: int = 1,
    limit_postings: int = 250,
    source_name: str | None = None,
) -> dict[str, Any]:
    """Scan stored MarketJobPosting records and stage new skill candidates in PostgreSQL."""
    company = get_scoped_company_id(user)
    stmt = select(MarketJobPosting).order_by(MarketJobPosting.id.desc()).limit(limit_postings)
    if company:
        stmt = select(MarketJobPosting).where(
            MarketJobPosting.external_posting_id.like(f"{company}:%")
        ).order_by(MarketJobPosting.id.desc()).limit(limit_postings)
    postings = list(db.scalars(stmt))

    payloads = [
        {
            "canonical_role": p.canonical_role,
            "raw_title": p.raw_title,
            "jd_text": p.jd_text or "",
            "company": p.source.name if p.source else (source_name or "Market Source"),
            "skills": [s.skill_name_normalized for s in (p.skills or []) if s.skill_name_normalized],
        }
        for p in postings
    ]
    run_uid = f"SGR-{uuid4().hex[:10].upper()}"
    res = upsert_skill_candidates_from_postings(
        db,
        postings=payloads,
        company_id=company,
        source_name=source_name or "Market Rescan",
        growth_run_uid=run_uid,
    )
    db.add(
        DataChangeHistory(
            entity_table="skill_candidate_terms",
            entity_id=run_uid,
            change_type="rescan",
            actor_user_id=user.id,
            after_json={**res, "scanned_postings": len(postings), "min_employers": min_employers, "company_id": company},
            reason=f"Skill candidate discovery scan across {len(postings)} postings",
        )
    )
    db.commit()
    return {**res, "scanned_postings": len(postings)}


def _candidate_to_dict(c: SkillCandidateTerm, db: Session) -> dict[str, Any]:
    matched_name = None
    if c.matched_skill_id:
        sk = db.get(Skill, c.matched_skill_id)
        matched_name = sk.name if sk else None
    created_name = None
    if c.created_skill_id:
        sk2 = db.get(Skill, c.created_skill_id)
        created_name = sk2.name if sk2 else None
    return {
        "id": c.id,
        "company_id": c.company_id,
        "term": c.term,
        "normalized_term": c.normalized_term,
        "detected_category": c.detected_category,
        "proposed_definition": c.proposed_definition or f"Core competency in {c.term}.",
        "proposed_skill_type": c.proposed_skill_type,
        "parent_skill_id": c.parent_skill_id,
        "related_skill_ids": c.related_skill_ids or [],
        "postings_count": c.postings_count,
        "employers_count": c.employers_count,
        "sample_roles": c.sample_roles_json or [],
        "sample_employers": c.sample_employers_json or [],
        "source_batch_uid": c.source_batch_uid,
        "source_name": c.source_name,
        "match_classification": c.match_classification,
        "matched_skill_id": c.matched_skill_id,
        "matched_skill_name": matched_name,
        "created_skill_id": c.created_skill_id,
        "created_skill_name": created_name,
        "status": c.status,
        "proposed_by_user_id": c.proposed_by_user_id,
        "proposed_by_name": c.proposed_by_name,
        "proposed_at": c.proposed_at.isoformat() if c.proposed_at else None,
        "reviewed_by_user_id": c.reviewed_by_user_id,
        "reviewed_by_name": c.reviewed_by_name,
        "reviewed_at": c.reviewed_at.isoformat() if c.reviewed_at else None,
        "review_notes": c.review_notes,
        "growth_run_uid": c.growth_run_uid,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    }


def list_skill_candidates(
    db: Session,
    *,
    user: User,
    status_filter: str | None = None,
    min_employers: int = 1,
    q: str | None = None,
) -> dict[str, Any]:
    """List tenant-isolated or global skill candidates awaiting triage or approval."""
    company = get_scoped_company_id(user)
    stmt = select(SkillCandidateTerm).where(SkillCandidateTerm.employers_count >= min_employers)
    if company:
        stmt = stmt.where(SkillCandidateTerm.company_id == company)
    if status_filter and status_filter.lower() != "all":
        stmt = stmt.where(SkillCandidateTerm.status == status_filter)
    if q and q.strip():
        pat = f"%{q.strip()}%"
        stmt = stmt.where(or_(SkillCandidateTerm.term.ilike(pat), SkillCandidateTerm.detected_category.ilike(pat)))
    rows = list(db.scalars(stmt.order_by(SkillCandidateTerm.postings_count.desc(), SkillCandidateTerm.created_at.desc()).limit(200)))
    return {
        "total": len(rows),
        "candidates": [_candidate_to_dict(c, db) for c in rows],
    }


def triage_skill_candidate(
    db: Session,
    *,
    user: User,
    candidate_id: str,
    action: str,
    target_skill_id: str | None = None,
    parent_skill_id: str | None = None,
    related_skill_ids: list[str] | None = None,
    category: str | None = None,
    definition: str | None = None,
    reason: str = "",
) -> dict[str, Any]:
    """Perform admin triage or two-step review on a skill candidate term with audit logging."""
    lock_dictionary(db)
    cand = db.scalar(select(SkillCandidateTerm).where(SkillCandidateTerm.id == candidate_id).with_for_update())
    if not cand:
        raise HTTPException(404, "Skill candidate not found")
    company = get_scoped_company_id(user)
    if company and cand.company_id != company:
        raise HTTPException(404, "Skill candidate not found")

    act = action.strip().lower()
    now = datetime.now(timezone.utc)
    before_state = {"status": cand.status, "matched_skill_id": cand.matched_skill_id, "created_skill_id": cand.created_skill_id}

    if act == "ignore":
        cand.status = "Ignored"
        cand.reviewed_by_user_id = user.id
        cand.reviewed_by_name = user.full_name
        cand.reviewed_at = now
        cand.review_notes = reason or "Ignored during candidate triage"
    elif act == "reject":
        cand.status = "Rejected"
        cand.reviewed_by_user_id = user.id
        cand.reviewed_by_name = user.full_name
        cand.reviewed_at = now
        cand.review_notes = reason or "Rejected during administrator review"
    elif act == "alias":
        if not target_skill_id:
            raise HTTPException(422, "Select an existing canonical skill to attach this alias")
        target = db.get(Skill, target_skill_id)
        if not target:
            raise HTTPException(404, "Target canonical skill not found")
        t_meta = db.get(SkillLibraryMetadata, target.id)
        if company and t_meta and t_meta.company_id and t_meta.company_id != company:
            raise HTTPException(404, "Target canonical skill not found")
        if not company and t_meta and t_meta.company_id is not None:
            raise HTTPException(403, "Global alias cannot reference a company-private skill")

        reserve_terms(db, target.id, cand.company_id, target.name, [cand.term])
        if t_meta:
            cur = list((t_meta.details or {}).get("aliases", []))
            if cand.term not in cur:
                t_meta.details = {**(t_meta.details or {}), "aliases": [*cur, cand.term]}
        exists_mtm = db.scalar(
            select(MasterTermMapping).where(
                MasterTermMapping.mapping_type == "synonym",
                func.lower(MasterTermMapping.source_term) == cand.term.lower(),
            )
        )
        if not exists_mtm:
            db.add(
                MasterTermMapping(
                    mapping_type="synonym",
                    source_term=cand.term,
                    target_term=target.name,
                    category=target.category,
                    updated_by_email=user.email,
                )
            )
        cand.matched_skill_id = target.id
        cand.status = "Added as Alias"
        cand.reviewed_by_user_id = user.id
        cand.reviewed_by_name = user.full_name
        cand.reviewed_at = now
        cand.review_notes = reason or f"Mapped as alias of {target.name}"
    elif act == "propose":
        if category:
            cand.detected_category = _resolve_valid_category(category)
        if definition and definition.strip():
            cand.proposed_definition = definition.strip()
        if parent_skill_id is not None:
            cand.parent_skill_id = parent_skill_id or None
        if related_skill_ids is not None:
            cand.related_skill_ids = related_skill_ids
        cand.status = "Proposed"
        cand.proposed_by_user_id = user.id
        cand.proposed_by_name = user.full_name
        cand.proposed_at = now
        cand.review_notes = reason or "Proposed for second-reviewer approval"
    elif act == "approve":
        # Two-step (4-eyes) guard for global skills proposed by an admin
        is_global_promotion = cand.company_id is None
        if is_global_promotion and cand.proposed_by_user_id and cand.proposed_by_user_id == user.id:
            raise HTTPException(
                409,
                "Two-step approval violation: an independent second administrator must approve a proposed global skill.",
            )
        from app.routers.skills import SkillInput, save

        skill_payload = SkillInput(
            name=cand.term,
            definition=(definition or cand.proposed_definition or f"Core technical competency in {cand.term}.").strip(),
            category=_resolve_valid_category(category or cand.detected_category),
            skill_type=_resolve_valid_type(cand.proposed_skill_type),
            aliases=[],
            parent_skill_id=parent_skill_id if parent_skill_id is not None else cand.parent_skill_id,
            related_skills=related_skill_ids if related_skill_ids is not None else list(cand.related_skill_ids or []),
            distinct_reason=reason or f"Approved market candidate skill ({cand.id})",
        )
        created = save(skill_payload, db, user, commit=False, target_company_id=cand.company_id)
        created_id = created["id"]

        # Persist formal SkillRelationship edges if parent/related specified
        effective_parent = parent_skill_id if parent_skill_id is not None else cand.parent_skill_id
        if effective_parent and effective_parent != created_id:
            exists_p = db.scalar(
                select(SkillRelationship).where(
                    SkillRelationship.source_skill_id == created_id,
                    SkillRelationship.target_skill_id == effective_parent,
                    SkillRelationship.relationship_type == "part_of",
                )
            )
            if not exists_p:
                db.add(
                    SkillRelationship(
                        source_skill_id=created_id,
                        target_skill_id=effective_parent,
                        relationship_type="part_of",
                        is_directed=True,
                        confidence_score=1.0,
                        source="admin_review",
                        approval_status="approved",
                        approved_by_id=user.id,
                        approved_at=now,
                    )
                )
        for rel_id in (related_skill_ids if related_skill_ids is not None else list(cand.related_skill_ids or [])):
            if rel_id and rel_id != created_id and rel_id != effective_parent:
                exists_r = db.scalar(
                    select(SkillRelationship).where(
                        SkillRelationship.source_skill_id == created_id,
                        SkillRelationship.target_skill_id == rel_id,
                        SkillRelationship.relationship_type == "related_to",
                    )
                )
                if not exists_r:
                    db.add(
                        SkillRelationship(
                            source_skill_id=created_id,
                            target_skill_id=rel_id,
                            relationship_type="related_to",
                            is_directed=False,
                            confidence_score=1.0,
                            source="admin_review",
                            approval_status="approved",
                            approved_by_id=user.id,
                            approved_at=now,
                        )
                    )

        cand.created_skill_id = created_id
        cand.status = "Approved"
        cand.reviewed_by_user_id = user.id
        cand.reviewed_by_name = user.full_name
        cand.reviewed_at = now
        cand.review_notes = reason or "Approved and promoted to Skill Library"
    else:
        raise HTTPException(422, f"Unsupported candidate triage action '{action}'")

    db.add(
        DataChangeHistory(
            entity_table="skill_candidate_terms",
            entity_id=cand.id,
            change_type=act,
            actor_user_id=user.id,
            before_json=before_state,
            after_json={"status": cand.status, "matched_skill_id": cand.matched_skill_id, "created_skill_id": cand.created_skill_id},
            reason=reason or f"Candidate {cand.term} -> {cand.status}",
        )
    )
    db.commit()
    db.refresh(cand)
    return {"status": "ok", "candidate": _candidate_to_dict(cand, db)}


def rollback_candidate_run(
    db: Session,
    *,
    user: User,
    run_uid: str | None = None,
) -> dict[str, Any]:
    """Roll back pending/proposed unapproved candidates from the latest growth scan run."""
    company = get_scoped_company_id(user)
    target_run = run_uid
    if not target_run:
        stmt = select(SkillCandidateTerm.growth_run_uid).where(
            SkillCandidateTerm.growth_run_uid.is_not(None),
            SkillCandidateTerm.status.in_(("Pending", "Proposed")),
        )
        if company:
            stmt = stmt.where(SkillCandidateTerm.company_id == company)
        target_run = db.scalar(stmt.order_by(SkillCandidateTerm.created_at.desc()).limit(1))

    if not target_run:
        return {"status": "noop", "reverted_count": 0, "growth_run_uid": None}

    q = select(SkillCandidateTerm).where(
        SkillCandidateTerm.growth_run_uid == target_run,
        SkillCandidateTerm.status.in_(("Pending", "Proposed")),
    )
    if company:
        q = q.where(SkillCandidateTerm.company_id == company)
    items = list(db.scalars(q))
    for item in items:
        item.status = "Rolled Back"
        item.reviewed_by_user_id = user.id
        item.reviewed_by_name = user.full_name
        item.reviewed_at = datetime.now(timezone.utc)
        item.review_notes = f"Rolled back growth run {target_run}"

    if items:
        db.add(
            DataChangeHistory(
                entity_table="skill_candidate_terms",
                entity_id=target_run,
                change_type="rollback",
                actor_user_id=user.id,
                after_json={"reverted_count": len(items), "growth_run_uid": target_run},
                reason=f"Rollback candidate growth run {target_run}",
            )
        )
        db.commit()
    return {"status": "rolled_back", "reverted_count": len(items), "growth_run_uid": target_run}
