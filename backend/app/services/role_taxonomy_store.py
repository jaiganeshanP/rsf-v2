"""Explicit bootstrap and database-backed configuration for role identity.

Called by migrations/import setup, never by search or framework generation.
Configured identities do not imply approved competencies or market evidence.
"""
import json
import re
from functools import lru_cache
from pathlib import Path
from sqlalchemy import select
from app.models import RoleAbbreviationMapping, RoleAlias, RoleSeniority, SeniorityLevel

DATA_PATH = Path(__file__).resolve().parents[1] / "data/role_taxonomy_v1.json"


def normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace(".", "").strip().casefold())


@lru_cache(maxsize=1)
def load_role_taxonomy() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def seed_role_taxonomy(db, *, include_references: bool = True) -> int:
    data=load_role_taxonomy()
    if len({r["canonical_role_id"] for r in data["roles"]})!=len(data["roles"]):
        raise ValueError("Duplicate canonical IDs in configured taxonomy")
    if db.get_bind().dialect.name=="postgresql":
        from sqlalchemy.dialects.postgresql import insert
    else:
        from sqlalchemy.dialects.sqlite import insert
    def upsert(model,rows,keys):
        count=0
        if not rows:return count
        size=max(1,900//len(rows[0]))
        for start in range(0,len(rows),size):
            result=db.execute(insert(model).values(rows[start:start+size]).on_conflict_do_nothing(index_elements=keys))
            count+=max(0,result.rowcount)
        return count
    # First acquire the write transaction; do not upgrade a stale SQLite read snapshot.
    upsert(SeniorityLevel,data["seniority_levels"],["code"])
    existing={normalize(r.canonical_title):r.canonical_role_id for r in db.scalars(select(RoleAbbreviationMapping))}
    rows=[];aliases={};assignments={}
    for original in data["roles"]:
        configured=dict(original)
        cid=configured["canonical_role_id"]
        values={k:v for k,v in configured.items() if k!="role_family"}
        values.update(canonical_role_id=cid,is_active=True);rows.append(values)
        for alias in set(configured["aliases_json"]+[configured["canonical_title"],configured["abbreviation"]]):
            key=(normalize(alias),cid);aliases[key]=dict(normalized_alias=key[0],canonical_role_id=cid,is_active=True)
        seniority=normalize(configured["seniority"])
        code=next((v["code"] for v in data["seniority_levels"] if seniority==normalize(v["name"]) or seniority in v["aliases_json"]),"MID")
        assignments[cid]=dict(canonical_role_id=cid,seniority_code=code,role_family=configured["role_family"])
    count=upsert(RoleAbbreviationMapping,rows,["canonical_role_id"])
    # Ensure governed canonical title updates (e.g. BI Analyst -> Business Intelligence Analyst) sync cleanly
    for cfg in rows:
        existing_row = db.scalar(select(RoleAbbreviationMapping).where(RoleAbbreviationMapping.canonical_role_id == cfg["canonical_role_id"]))
        if existing_row and existing_row.canonical_title != cfg["canonical_title"]:
            existing_row.canonical_title = cfg["canonical_title"]
            existing_row.display_abbreviation = cfg.get("display_abbreviation")
            existing_row.aliases_json = cfg.get("aliases_json", [])
    upsert(RoleAlias,list(aliases.values()),["normalized_alias","canonical_role_id"])
    upsert(RoleSeniority,list(assignments.values()),["canonical_role_id"])
    if include_references:register_source_identities(db)
    return count

def register_source_identities(db):
    """Explicit setup/authoring registration; preserves all legacy API IDs."""
    from app.models import CanonicalRoleReference,JobRole,UniversalRole,TaxonomyRole
    if db.get_bind().dialect.name=="postgresql":
        from sqlalchemy.dialects.postgresql import insert
    else:
        from sqlalchemy.dialects.sqlite import insert
    db.flush()
    rows=[]
    for role_id in db.scalars(select(JobRole.id)):
        rows.append(dict(canonical_role_id="OFFICIAL-"+role_id,job_role_id=role_id,universal_role_id=None,taxonomy_role_id=None,mapping_id=None))
    for r in db.scalars(select(UniversalRole)):
        rows.append(dict(canonical_role_id="UNI-"+r.slug,job_role_id=None,universal_role_id=r.id,taxonomy_role_id=None,mapping_id=None))
    for r in db.scalars(select(TaxonomyRole)):
        rows.append(dict(canonical_role_id=f"TAX-{r.id}",job_role_id=None,universal_role_id=None,taxonomy_role_id=r.id,mapping_id=None))
    for r in db.scalars(select(RoleAbbreviationMapping)):
        rows.append(dict(canonical_role_id=r.canonical_role_id,job_role_id=None,universal_role_id=None,taxonomy_role_id=None,mapping_id=r.id))
    for start in range(0,len(rows),150):
        db.execute(insert(CanonicalRoleReference).values(rows[start:start+150]).on_conflict_do_nothing(index_elements=["canonical_role_id"]))
