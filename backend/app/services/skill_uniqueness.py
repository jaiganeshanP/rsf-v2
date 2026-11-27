"""Skill identity reservations. Names and approved aliases share a scoped namespace."""
import re
import unicodedata
from sqlalchemy import select, text
from fastapi import HTTPException
from app.models import Skill, SkillLibraryMetadata, SkillIdentityTerm, MasterTermMapping
from app.services.validator import SKILL_SYNONYMS


def identity_key(term: str) -> str:
    # Keep language operators: C, C++ and C# are different skills.
    return re.sub(r"[^\w+#]", "", unicodedata.normalize("NFKC", term).casefold()).replace("_", "")


def approved_terms(name, aliases=()):
    terms = {identity_key(name), *(identity_key(a) for a in aliases)}
    for alias, canonical in SKILL_SYNONYMS.items():
        if identity_key(canonical) == identity_key(name): terms.add(identity_key(alias))
    return terms - {""}


def lock_dictionary(db):
    if db.bind.dialect.name == "postgresql":
        db.execute(text("SELECT pg_advisory_xact_lock(734210053)"))


def reserve_terms(db, skill_id, company_id, name, aliases=()):
    scope = "company:" + company_id if company_id else "global"
    keys = approved_terms(name, aliases)
    current = list(db.scalars(select(SkillIdentityTerm).where(SkillIdentityTerm.normalized_term.in_(keys))))
    for claim in current:
        if claim.skill_id != skill_id and (scope == "global" or claim.scope_key == "global" or scope == claim.scope_key):
            raise HTTPException(409, "Equivalent skill name or approved alias already exists. Use Existing Skill; changing scope or justification cannot bypass identity checks.")
    owned = {c.normalized_term for c in current if c.skill_id == skill_id}
    for key in keys - owned:
        db.add(SkillIdentityTerm(skill_id=skill_id, scope_key=scope, normalized_term=key))


def assert_terms_available(db, company_id, name, aliases=()):
    """Preflight before allocating an application Skill ID; reservation repeats it under the lock."""
    scope = "company:" + company_id if company_id else "global"
    keys = approved_terms(name, aliases)
    for claim in db.scalars(select(SkillIdentityTerm).where(SkillIdentityTerm.normalized_term.in_(keys))):
        if scope == "global" or claim.scope_key == "global" or claim.scope_key == scope:
            raise HTTPException(409, "Equivalent skill name or approved alias already exists. Use Existing Skill; changing scope or justification cannot bypass identity checks.")


def backfill_terms(db):
    """Explicit setup only; fail safely rather than merge historical skill IDs."""
    lock_dictionary(db)
    metadata = {m.skill_id: m for m in db.scalars(select(SkillLibraryMetadata))}
    synonyms = list(db.scalars(select(MasterTermMapping).where(MasterTermMapping.mapping_type == "synonym")))
    for skill_id, skill_name in db.execute(select(Skill.id, Skill.name).order_by(Skill.id)):
        meta = metadata.get(skill_id)
        aliases = list((meta.details or {}).get("aliases", [])) if meta else []
        aliases += [a.source_term for a in synonyms if identity_key(a.target_term) == identity_key(skill_name)]
        reserve_terms(db, skill_id, meta.company_id if meta else None, skill_name, aliases)
        db.flush()
