"""M03: scoped dictionary, mapping-derived status and retained history."""
from uuid import uuid4
import csv
import io
import json
from datetime import date
from pathlib import Path
from typing import Literal
from fastapi import APIRouter, Depends, Header, HTTPException, Response, UploadFile, File
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select, or_, func
from app.services.skill_uniqueness import assert_terms_available, identity_key, approved_terms, lock_dictionary, reserve_terms
from sqlalchemy.orm import Session
from app.auth import get_current_user, get_permissions_for_role, get_scoped_company_id, require_permission
from app.database import get_db
from app.services.validator import normalize_skill_name, SKILL_SYNONYMS
from app.models import Category, Company, Skill, SkillLibraryMetadata, SkillIdentityTerm, SkillRelationship, RoleSkillMapping, MasterTermMapping, MappingLifecycleEvent, DataChangeHistory, User

router = APIRouter(prefix="/api/v1/skills", tags=["skill-library"])
FORM_CONFIG = json.loads((Path(__file__).resolve().parents[1] / "data" / "skill_library_form_config.json").read_text())

def records(db, user, scope="master"):
    company = get_scoped_company_id(user)
    identity_terms = {}
    for term in db.scalars(select(SkillIdentityTerm)):
        identity_terms.setdefault(term.skill_id, []).append(term.normalized_term)
    metadata = {m.skill_id: m for m in db.scalars(select(SkillLibraryMetadata))}
    mappings = select(RoleSkillMapping)
    if company and scope == "organisation":
        mappings = mappings.where(RoleSkillMapping.company_id == company)
    grouped = {}
    for m in db.scalars(mappings):
        grouped.setdefault(m.skill_id, []).append(m)
    aliases = {}
    for a in db.scalars(select(MasterTermMapping).where(MasterTermMapping.mapping_type == "synonym")):
        aliases.setdefault(a.target_term.casefold(), []).append(a.source_term)
    for alias, canonical in SKILL_SYNONYMS.items():
        aliases.setdefault(canonical.casefold(), []).append(alias)
    result = []
    for skill in db.scalars(select(Skill).order_by(Skill.name)):
        meta = metadata.get(skill.id)
        if company and meta and meta.company_id and meta.company_id != company:
            continue
        ms = grouped.get(skill.id, [])
        active = sum(m.lifecycle_status == "Active" for m in ms)
        archived = sum(m.lifecycle_status == "Archived" for m in ms)
        details = meta.details if meta else {}
        result.append(dict(id=skill.id, name=skill.name, definition=skill.definition,
            category=skill.category, skill_type=skill.skill_type, **{k:v for k,v in details.items() if k not in ("aliases", "library_archived", "version")},
            aliases=sorted(set(details.get("aliases", []) + aliases.get(skill.name.casefold(), []))),
            identity_terms=identity_terms.get(skill.id, []),
            status="Archived" if details.get("library_archived") else "Active" if active else "Archived (all roles)",
            library_archived=bool(details.get("library_archived")), roles_mapped=active,
            archived_mappings=archived, version=meta.version if meta else 1, version_id=skill.version_id,
            scope="Company" if meta and meta.company_id else "Global",
            company_id=meta.company_id if meta else None,
            editable=bool((meta and meta.company_id == company and company) or user.role in ("super_admin", "platform_admin"))))
    return result


def filtered(db, user, q, include_archived, category, skill_type, scope="master"):
    rows = records(db, user, scope)
    total_active = sum(r["status"] == "Active" for r in rows)
    rows = [r for r in rows if (include_archived or r["status"] == "Active")
        and (not q or any(q.casefold() in n.casefold() for n in [r["name"], *r["aliases"]]))
        and (not category or r["category"] == category)
        and (not skill_type or r["skill_type"] == skill_type)]
    return rows, total_active

class SkillInput(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    definition: str = Field(min_length=1)
    category: str = Field(min_length=1, max_length=255)
    skill_type: str = Field(min_length=1, max_length=128)
    aliases: list[str] = Field(default_factory=list)
    related_skills: list[str] = Field(default_factory=list)
    parent_skill_id: str | None = None
    assessment_criteria: str = ""
    proficiency_definitions: str = ""
    source: str = ""
    source_type: str = ""
    source_reference: str = ""
    source_evidence: str = ""
    review_date: date | None = None
    proficiency_levels: dict[str, str] = Field(default_factory=dict)
    assessment_evidence: list[str] = Field(default_factory=list)
    assessment_methods: list[str] = Field(default_factory=list)
    assessment_outcomes: list[str] = Field(default_factory=list)
    distinct_reason: str = ""
    distinct_reason_category: str = ""
    external_id: str | None = Field(default=None, max_length=128)
    version: int | None = None

    @field_validator("aliases", "related_skills", "assessment_evidence", "assessment_methods", "assessment_outcomes")
    @classmethod
    def clean_terms(cls, values):
        cleaned = [v.strip() for v in values if v.strip()]
        if len(cleaned) != len(set(cleaned)):
            raise ValueError("Values must not contain duplicates")
        return cleaned

    @field_validator("name", "definition", "category", "skill_type")
    @classmethod
    def nonblank(cls, value):
        if not value.strip(): raise ValueError("Must not be blank")
        return value.strip()

    @field_validator("proficiency_levels")
    @classmethod
    def validate_proficiency_levels(cls, levels):
        if not levels:
            return levels
        if not any(value.strip() for value in levels.values()):
            return {}
        normalized = {
            (f"L{k}" if str(k).isdigit() else str(k)): value
            for k, value in levels.items()
        }
        expected = {f"L{level}" for level in range(1, 6)}
        if set(normalized) != expected:
            raise ValueError("Provide separate non-empty definitions for L1 through L5")
        if any(len(value.strip()) < 12 for value in normalized.values()):
            raise ValueError("Each proficiency definition must describe observable capability")
        return {key: value.strip() for key, value in normalized.items()}

    @field_validator("source_type")
    @classmethod
    def approved_source_type(cls, value):
        if value and value not in FORM_CONFIG["source_types"]:
            raise ValueError("Use an approved source type")
        return value

    @field_validator("assessment_methods")
    @classmethod
    def approved_assessment_methods(cls, values):
        invalid = set(values) - set(FORM_CONFIG["assessment_methods"])
        if invalid:
            raise ValueError("Use approved assessment methods")
        return values

    @field_validator("distinct_reason_category")
    @classmethod
    def approved_distinct_reason(cls, value):
        if value and value not in FORM_CONFIG["distinct_reason_options"]:
            raise ValueError("Use an approved distinct-skill reason")
        return value

    @field_validator("source_reference")
    @classmethod
    def source_reference_format(cls, value):
        if value and not (value.startswith(("https://", "http://", "document:"))):
            raise ValueError("Reference must be an http(s) URL or document: identifier")
        return value

    def model_post_init(self, __context):
        structured_assessment = self.assessment_evidence or self.assessment_methods or self.assessment_outcomes
        if structured_assessment and not (self.assessment_evidence and self.assessment_methods and self.assessment_outcomes):
            raise ValueError("Evidence, assessment method and measurable outcome are all required")
        structured_source = self.source_type or self.source_reference or self.source_evidence
        if structured_source and not (self.source_type and self.source_reference and self.source_evidence and self.review_date):
            raise ValueError("Source type, reference, evidence and review date are all required")
        if self.distinct_reason_category and not self.distinct_reason.strip():
            raise ValueError("Explain why the skill is distinct")
        if self.parent_skill_id and self.parent_skill_id in self.related_skills:
            raise ValueError("Parent skill cannot also be a related skill")

class DistinctSkillInput(SkillInput):
    company_id: str | None = None


class DistinctReviewInput(BaseModel):
    decision: Literal["Approve", "Reject"]
    reason: str = Field(min_length=1)


@router.get("/form-options")
def skill_form_options(
    q: str = "",
    include_archived: bool = False,
    user: User = Depends(require_permission("data_mgmt:read")),
    db: Session = Depends(get_db),
):
    """Authorised form taxonomy and searchable existing-skill choices."""
    rows = records(db, user)
    visible = [row for row in rows if include_archived or row["status"] == "Active"]
    normalized_query = q.strip().casefold()
    skills = [
        {key: row[key] for key in ("id", "name", "scope", "status", "company_id", "roles_mapped", "archived_mappings")}
        for row in visible
        if not normalized_query or normalized_query in row["id"].casefold() or normalized_query in row["name"].casefold()
    ][:500]
    return {
        "categories": sorted(set(FORM_CONFIG["categories"]) | {row["category"] for row in rows}),
        "skill_types": sorted(set(FORM_CONFIG["skill_types"]) | {row["skill_type"] for row in rows}),
        "source_types": FORM_CONFIG["source_types"],
        "distinct_reason_options": FORM_CONFIG["distinct_reason_options"],
        "assessment_methods": FORM_CONFIG["assessment_methods"],
        "skills": skills,
    }


@router.post("/distinct-requests")
def request_distinct_skill(payload: DistinctSkillInput, user: User = Depends(require_permission("data_mgmt:write")), db: Session = Depends(get_db)):
    if not payload.distinct_reason.strip(): raise HTTPException(422, "Justification is required")
    company = get_scoped_company_id(user)
    if payload.company_id and company and payload.company_id != company: raise HTTPException(403, "Cannot select another company")
    owner = company or payload.company_id
    if owner and db.get(Company, owner) is None: raise HTTPException(404, "Company not found")
    matches = [m for term in [payload.name, *payload.aliases] for m in duplicate_matches(term, records(db,user), owner)]
    if any(m["match_type"] != "possible" for m in matches): raise HTTPException(409, "Confirmed duplicates must use the existing skill")
    uid = "SKREQ-" + uuid4().hex
    db.add(DataChangeHistory(entity_table="skill_distinct_requests", entity_id=uid, change_type="proposed", actor_user_id=user.id,
        after_json={"status":"Pending review", "company_id":owner, "payload":payload.model_dump(mode="json",exclude={"company_id"})}, reason=payload.distinct_reason.strip()))
    db.commit()
    return {"request_id":uid,"status":"Pending review","skill_id":None}


@router.post("/distinct-requests/{request_id}/review")
def review_distinct_skill(request_id: str, payload: DistinctReviewInput, user: User = Depends(require_permission("collection:admin")), db: Session = Depends(get_db)):
    if not payload.reason.strip(): raise HTTPException(422, "Review reason is required")
    lock_dictionary(db)
    history=db.scalar(select(DataChangeHistory).where(DataChangeHistory.entity_table=="skill_distinct_requests",DataChangeHistory.entity_id==request_id).with_for_update())
    if not history: raise HTTPException(404,"Request not found")
    state=history.after_json
    if state["status"]!="Pending review": raise HTTPException(409,"Request already reviewed")
    result=None
    if payload.decision=="Approve":
        result=save(SkillInput(**state["payload"]),db,user,commit=False,target_company_id=state["company_id"],distinct_approved=True)
    history.after_json={**state,"status":payload.decision+"d","skill_id":result["id"] if result else None}
    db.add(DataChangeHistory(entity_table="skill_distinct_requests",entity_id=request_id,change_type="review",actor_user_id=user.id,before_json={"status":"Pending review"},after_json=history.after_json,reason=payload.reason.strip()))
    db.commit()
    return {"status":history.after_json["status"],"skill_id":result["id"] if result else None}


@router.get("/export")
def export_skills(format: str = "csv", include_archived: bool = False, q: str = "", category: str = "", skill_type: str = "", scope: Literal["master", "organisation"] = "master",
                  user: User = Depends(require_permission("data_mgmt:read")), db: Session = Depends(get_db)):
    rows, _ = filtered(db, user, q, include_archived, category, skill_type, scope)
    columns = ["id", "name", "definition", "category", "skill_type", "status", "roles_mapped", "archived_mappings", "version", "aliases"]
    values = [["; ".join(r[c]) if isinstance(r[c], list) else r[c] for c in columns] for r in rows]
    if format == "xlsx":
        from openpyxl import Workbook
        wb = Workbook(); ws = wb.active; ws.append(columns)
        for row in values: ws.append(row)
        out = io.BytesIO(); wb.save(out)
        return Response(out.getvalue(), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": 'attachment; filename="skills.xlsx"'})
    if format != "csv": raise HTTPException(400, "Use csv or xlsx")
    out = io.StringIO(); writer = csv.writer(out); writer.writerow(columns); writer.writerows(values)
    return Response(out.getvalue(), media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="skills.csv"'})

@router.get("")
def list_skills(q: str = "", category: str = "", skill_type: str = "", include_archived: bool = False, scope: Literal["master", "organisation"] = "master", user: User = Depends(require_permission("data_mgmt:read")), db: Session = Depends(get_db)):
    all_rows = records(db, user, scope)
    active = sum(r["status"] == "Active" for r in all_rows)
    rows = [r for r in all_rows if (include_archived or r["status"] == "Active")
        and (not q or any(q.casefold() in n.casefold() for n in [r["name"], *r["aliases"]]))
        and (not category or r["category"] == category) and (not skill_type or r["skill_type"] == skill_type)]
    return dict(items=rows, total=len(rows), active_count=active, archived_count=len(all_rows)-active,
        categories=sorted({r["category"] for r in all_rows}), types=sorted({r["skill_type"] for r in all_rows}))


def duplicate_key(name: str) -> str:
    return identity_key(name)


def possible_duplicate_key(name: str) -> str:
    # A generic suffix can warrant review without making it a canonical alias.
    return identity_key(normalize_skill_name(name).casefold().removesuffix(" programming"))


class SkillDuplicateInput(BaseModel):
    name: str = Field(default="", max_length=255)
    aliases: list[str] = Field(default_factory=list)
    company_id: str | None = None


@router.post("/validate-duplicate")
def duplicates(payload: SkillDuplicateInput, user: User = Depends(require_permission("data_mgmt:read")), db: Session = Depends(get_db)):
    company = get_scoped_company_id(user) or payload.company_id
    if payload.company_id and user.role not in ("platform_admin", "super_admin") and payload.company_id != user.company_id:
        raise HTTPException(403, "Cannot search another company’s skill namespace")
    if company and db.get(Company, company) is None: raise HTTPException(404, "Company not found")
    catalog = records(db, user)
    rows = list({m["id"]:m for term in [payload.name, *payload.aliases] for m in duplicate_matches(term, catalog, company)}.values())
    for row in rows:
        query = select(RoleSkillMapping).where(RoleSkillMapping.skill_id == row["id"])
        if get_scoped_company_id(user): query = query.where(RoleSkillMapping.company_id == user.company_id)
        row["mappings"] = [dict(pixel_id=m.pixel_id, role_id=m.role_id, status=m.lifecycle_status) for m in db.scalars(query)]
    return {
        "matches": rows,
        "actions": ["Use Existing Skill", "Request Distinct Skill", "Request library update"],
    }


def duplicate_matches(name: str, rows: list[dict], company_id: str | None) -> list[dict]:
    candidate_key = possible_duplicate_key(name)
    name = duplicate_key(name)
    if not name:
        return []
    matches = []
    for row in rows:
        if company_id is not None and row["company_id"] is not None and row["company_id"] != company_id:
            continue
        canonical_key = duplicate_key(row["name"])
        keys = approved_terms(row["name"], row["aliases"]) | set(row.get("identity_terms", []))
        if name in keys:
            match_type = "canonical" if name == canonical_key else "alias"
        elif candidate_key and any(candidate_key == possible_duplicate_key(key) for key in [row["name"], *row["aliases"]]):
            match_type = "possible"
        else:
            continue
        matches.append({**row, "match_type": match_type})
    return matches


@router.post("/import")
def import_skills(file: UploadFile = File(...), user: User = Depends(require_permission("data_mgmt:write")), db: Session = Depends(get_db)):
    from app.services.skill_import import preview
    return preview(db,user,file.file.read(5_000_001),file.filename or "skills.csv")

@router.post("/import/{batch_uid}/confirm")
def confirm_skill_import(batch_uid: str, user: User = Depends(require_permission("data_mgmt:write")), db: Session = Depends(get_db)):
    from app.services.skill_import import confirm
    return confirm(db,user,batch_uid)

@router.post("/import/{batch_uid}/rollback")
def rollback_skill_import(batch_uid: str, user: User = Depends(require_permission("data_mgmt:write")), db: Session = Depends(get_db)):
    from app.services.skill_import import rollback
    return rollback(db,user,batch_uid)


class PostingExtractRequest(BaseModel):
    title: str = ""
    jd_text: str = Field(min_length=1)
    explicit_skills: list[str] = Field(default_factory=list)
    stage_candidates: bool = False
    source_name: str | None = None
    canonical_role: str | None = None


class CandidateTriageRequest(BaseModel):
    action: Literal["propose", "alias", "ignore", "approve", "reject"]
    target_skill_id: str | None = None
    parent_skill_id: str | None = None
    related_skill_ids: list[str] | None = None
    category: str | None = None
    definition: str | None = None
    reason: str = ""


class CandidateRescanRequest(BaseModel):
    min_employers: int = Field(default=1, ge=1, le=100)
    limit_postings: int = Field(default=250, ge=1, le=2000)
    source_name: str | None = None


@router.get("/taxonomy/classify")
def classify_skill_taxonomy(
    term: str,
    user: User = Depends(require_permission("data_mgmt:read")),
    db: Session = Depends(get_db),
):
    """Classify a skill term (exact, synonym, abbreviation, variant, parent_child, related, or new_candidate)."""
    from app.services.skill_taxonomy_matcher import classify_skill_term
    return classify_skill_term(db, term, company_id=get_scoped_company_id(user))


@router.post("/taxonomy/extract")
def extract_posting_skills(
    payload: PostingExtractRequest,
    user: User = Depends(require_permission("data_mgmt:read")),
    db: Session = Depends(get_db),
):
    """Extract matched skills and new skill candidates from a job posting compared against PostgreSQL skills."""
    from app.services.skill_taxonomy_matcher import (
        extract_skills_and_candidates_from_text,
        upsert_skill_candidates_from_postings,
    )
    company = get_scoped_company_id(user)
    extracted = extract_skills_and_candidates_from_text(
        db,
        title=payload.title,
        jd_text=payload.jd_text,
        explicit_skills=payload.explicit_skills,
        company_id=company,
    )
    staged_info = None
    if payload.stage_candidates:
        perms = set(get_permissions_for_role(user.role)) | set(getattr(user, "custom_permissions", None) or [])
        if "data_mgmt:write" not in perms and user.role not in ("super_admin", "platform_admin", "hr_admin", "org_admin"):
            raise HTTPException(403, "Write permission required to stage candidate skills for review")
        staged_info = upsert_skill_candidates_from_postings(
            db,
            postings=[
                {
                    "raw_title": payload.title,
                    "canonical_role": payload.canonical_role or payload.title or "Imported Posting",
                    "jd_text": payload.jd_text,
                    "skills": payload.explicit_skills,
                    "company": payload.source_name or (f"Company {company}" if company else "Job Posting Import"),
                }
            ],
            company_id=company,
            source_name=payload.source_name or "Posting Extraction",
        )
        db.commit()
    return {**extracted, "staging": staged_info}


@router.post("/taxonomy/seed")
def seed_taxonomy_catalogue(
    user: User = Depends(require_permission("collection:admin")),
    db: Session = Depends(get_db),
):
    """Platform Admin: Seed curated reference skills, synonyms, and parent/related links."""
    from app.services.skill_taxonomy_matcher import seed_skillprint_catalogue
    stats = seed_skillprint_catalogue(db)
    db.add(
        DataChangeHistory(
            entity_table="skills",
            entity_id="CATALOGUE-SEED",
            change_type="seed",
            actor_user_id=user.id,
            after_json=stats,
            reason="Curated reference skill taxonomy synchronization",
        )
    )
    db.commit()
    return {"status": "seeded", **stats}


@router.get("/candidates")
def list_candidate_skills(
    status: str | None = None,
    min_employers: int = 1,
    q: str = "",
    user: User = Depends(require_permission("data_mgmt:read")),
    db: Session = Depends(get_db),
):
    """List extracted skill candidates awaiting administrator triage or two-step approval."""
    from app.services.skill_taxonomy_matcher import list_skill_candidates
    return list_skill_candidates(
        db,
        user=user,
        status_filter=status,
        min_employers=max(1, min_employers),
        q=q,
    )


@router.post("/candidates/rescan")
def rescan_candidate_skills(
    payload: CandidateRescanRequest,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Rescan stored market/tenant postings and stage unrecognized candidate skills for review."""
    from app.services.skill_taxonomy_matcher import rescan_postings_for_skill_candidates
    return rescan_postings_for_skill_candidates(
        db,
        user=user,
        min_employers=payload.min_employers,
        limit_postings=payload.limit_postings,
        source_name=payload.source_name,
    )


@router.post("/candidates/rollback-run")
def rollback_candidate_growth(
    run_uid: str | None = None,
    user: User = Depends(require_permission("collection:admin")),
    db: Session = Depends(get_db),
):
    """Platform Admin: Roll back pending/proposed candidates from an automatic scan run."""
    from app.services.skill_taxonomy_matcher import rollback_candidate_run
    return rollback_candidate_run(db, user=user, run_uid=run_uid)


@router.post("/candidates/{candidate_id}/triage")
def triage_candidate_skill(
    candidate_id: str,
    payload: CandidateTriageRequest,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Admin review decision for an extracted candidate skill (propose, alias, ignore, approve, reject)."""
    if payload.action in ("approve", "reject") and user.role not in ("super_admin", "platform_admin", "org_admin", "hr_admin"):
        raise HTTPException(403, "Administrator approval privilege required")
    from app.services.skill_taxonomy_matcher import triage_skill_candidate
    return triage_skill_candidate(
        db,
        user=user,
        candidate_id=candidate_id,
        action=payload.action,
        target_skill_id=payload.target_skill_id,
        parent_skill_id=payload.parent_skill_id,
        related_skill_ids=payload.related_skill_ids,
        category=payload.category,
        definition=payload.definition,
        reason=payload.reason,
    )

@router.post("/{skill_id}/update-request")
def request_update(skill_id: str, payload: dict, user: User = Depends(require_permission("data_mgmt:write")), db: Session = Depends(get_db)):
    skill_detail(skill_id, user=user, db=db)
    reason = str(payload.get("reason", "")).strip()
    if not reason: raise HTTPException(400, "Describe the requested library update")
    db.add(DataChangeHistory(entity_table="skill_library_requests", entity_id=skill_id,
        change_type="proposed", actor_user_id=user.id, after_json={"company_id":user.company_id,"status":"Pending review"}, reason=reason))
    db.commit()
    return {"status":"Pending review"}

@router.get("/{skill_id}")
def skill_detail(skill_id: str, scope: Literal["master", "organisation"] = "master", user: User = Depends(require_permission("data_mgmt:read")), db: Session = Depends(get_db)):
    item = next((r for r in records(db, user, scope) if r["id"] == skill_id), None)
    if not item: raise HTTPException(404, "Skill not found")
    company = get_scoped_company_id(user)
    query = select(RoleSkillMapping).where(RoleSkillMapping.skill_id == skill_id)
    if company: query = query.where(RoleSkillMapping.company_id == company)
    mappings = list(db.scalars(query))
    pixels = [m.pixel_id for m in mappings]
    events = db.scalars(select(MappingLifecycleEvent).where(MappingLifecycleEvent.pixel_id.in_(pixels)).order_by(MappingLifecycleEvent.created_at))
    history = [dict(kind=e.action, date=str(e.created_at), pixel_id=e.pixel_id, reason=e.reason) for e in events]
    for m in mappings:
        history.append(dict(kind=m.lifecycle_status, date=str(m.archived_on or m.created_at), pixel_id=m.pixel_id, reason=m.archive_reason or "Mapping created"))
    for h in db.scalars(select(DataChangeHistory).where(or_(
        (DataChangeHistory.entity_table == "skills") & (DataChangeHistory.entity_id == skill_id),
        (DataChangeHistory.entity_table == "role_skill_mappings") & DataChangeHistory.entity_id.in_(pixels))).order_by(DataChangeHistory.changed_at)):
        history.append(dict(kind=h.change_type, date=str(h.changed_at), reason=h.reason or "Record updated", before=h.before_json, after=h.after_json))
    skill = db.get(Skill, skill_id)
    if company and scope=="master" and item["status"]=="Archived (all roles)":
        history.insert(0,dict(kind="Archived (all roles)",date="",reason="Master skill retained; role-level lifecycle history is restricted to each organisation. No definition or historical mapping is deleted."))
    history.insert(0, dict(kind="Skill created", date=str(skill.created_at), reason="Original definition retained", definition=skill.definition))
    rel_edges = list(
        db.scalars(
            select(SkillRelationship).where(
                SkillRelationship.approval_status == "approved",
                or_(SkillRelationship.source_skill_id == skill_id, SkillRelationship.target_skill_id == skill_id),
            )
        )
    )
    parent_skills: list[dict[str, str]] = []
    child_skills: list[dict[str, str]] = []
    relationship_edges: list[dict[str, str]] = []
    for rel in rel_edges:
        other_id = rel.target_skill_id if rel.source_skill_id == skill_id else rel.source_skill_id
        other_skill = db.get(Skill, other_id)
        if not other_skill:
            continue
        edge = {
            "skill_id": other_skill.id,
            "skill_name": other_skill.name,
            "relationship_type": rel.relationship_type,
            "direction": "outgoing" if rel.source_skill_id == skill_id else "incoming",
        }
        relationship_edges.append(edge)
        if rel.relationship_type == "part_of":
            if rel.source_skill_id == skill_id:
                parent_skills.append(edge)
            else:
                child_skills.append(edge)
    return dict(
        **item,
        history=history,
        mappings=[dict(pixel_id=m.pixel_id, role_id=m.role_id, status=m.lifecycle_status, reason=m.archive_reason) for m in mappings],
        parent_skills=parent_skills,
        child_skills=child_skills,
        relationship_edges=relationship_edges,
    )


def save(payload, db, user, skill_id=None, commit=True, target_company_id=None, distinct_approved=False, expected_version=None):
    lock_dictionary(db)
    company = get_scoped_company_id(user)
    platform = user.role in ("platform_admin", "super_admin")
    skill = db.scalar(select(Skill).where(Skill.id == skill_id).with_for_update()) if skill_id else None
    if skill_id and not skill: raise HTTPException(404, "Skill not found")
    if skill_id and skill:
        exp = expected_version if expected_version is not None else getattr(payload, "version", None)
        if exp is not None and skill.version_id != exp:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "CONCURRENCY_CONFLICT",
                    "message": "Resource was modified by another user. Reload and re-apply changes.",
                    "current_version": skill.version_id,
                    "current_state": {"id": skill.id, "name": skill.name, "version_id": skill.version_id},
                },
            )
        skill.version_id += 1
    meta = db.get(SkillLibraryMetadata, skill_id) if skill else None
    if skill and company and meta and meta.company_id and meta.company_id != company:
        raise HTTPException(404, "Skill not found")
    if skill and not platform and (not meta or meta.company_id != company):
        raise HTTPException(403, "Global skill identity is shared; request a governed library update or a distinct skill")
    if target_company_id:
        if not platform:
            raise HTTPException(403, "Only platform administrators can select a company")
        if db.get(Company, target_company_id) is None:
            raise HTTPException(404, "Company not found")
    owner = meta.company_id if meta else target_company_id if platform else company
    rows = records(db, user)
    approved_categories = set(FORM_CONFIG["categories"])
    approved_types = set(FORM_CONFIG["skill_types"])
    if payload.category not in approved_categories:
        raise HTTPException(422, "Choose a category from the approved Skill Library taxonomy")
    if payload.skill_type not in approved_types:
        raise HTTPException(422, "Choose a skill type from the approved Skill Library taxonomy")
    visible = {row["id"] for row in rows if row["company_id"] is None or row["company_id"] == owner}
    matches = [m for term in [payload.name, *payload.aliases] for m in duplicate_matches(term, rows, owner) if m["id"] != skill_id]
    if not identity_key(payload.name): raise HTTPException(422, "Skill name must contain meaningful characters")
    if any(m["match_type"] != "possible" for m in matches):
        raise HTTPException(409, "Equivalent skill already exists. Use Existing Skill; scope and justification cannot bypass duplicate prevention.")
    if matches and not (distinct_approved and payload.distinct_reason.strip()):
        raise HTTPException(409, "Similar skill requires Request Distinct Skill with justification and approval.")
    for ref in [*payload.related_skills, *([payload.parent_skill_id] if payload.parent_skill_id else [])]:
        if ref not in visible or ref == skill_id: raise HTTPException(400, "Invalid related or parent skill")
    # Reject parent cycles before writing.
    parent = payload.parent_skill_id; seen = {skill_id} if skill_id else set()
    while parent:
        if parent in seen: raise HTTPException(400, "Parent hierarchy cannot contain cycles")
        seen.add(parent); pm = db.get(SkillLibraryMetadata, parent); parent = pm.details.get("parent_skill_id") if pm else None
    before = skill_detail(skill_id, user=user, db=db) if skill else None
    if before:
        before = {k:v for k,v in before.items() if k not in ("history", "mappings")}
    if not skill:
        # Check before the application allocates a CS identifier; reserve_terms checks again under the lock.
        assert_terms_available(db, owner, payload.name, payload.aliases)
        cat_slug = db.scalar(select(Category.slug).where(func.lower(Category.name) == payload.category.strip().lower()))
        skill = Skill(id="CS" + uuid4().hex[:26], name=payload.name.strip(), category=payload.category.strip(), category_slug=cat_slug, definition=payload.definition.strip(), skill_type=payload.skill_type.strip())
        db.add(skill); db.flush()
    else:
        cat_slug = db.scalar(select(Category.slug).where(func.lower(Category.name) == payload.category.strip().lower()))
        if cat_slug:
            skill.category_slug = cat_slug
        skill.name=payload.name.strip(); skill.category=payload.category.strip(); skill.definition=payload.definition.strip(); skill.skill_type=payload.skill_type.strip()
    if not meta:
        meta = SkillLibraryMetadata(skill_id=skill.id, company_id=owner, details={}, version=0 if before is None else 1); db.add(meta)
    from app.models import SkillCanonicalIdentity
    import re
    identity=db.get(SkillCanonicalIdentity,skill.id)
    if not identity:
        identity=SkillCanonicalIdentity(skill_id=skill.id,scope_key="company:"+meta.company_id if meta.company_id else "global",normalized_name="")
        db.add(identity)
    identity.normalized_name=identity_key(skill.name)
    reserve_terms(db, skill.id, owner, payload.name, payload.aliases)
    library_archived = meta.details.get("library_archived", False)
    meta.details=payload.model_dump(mode="json", exclude={"name", "definition", "category", "skill_type", "distinct_reason"}); meta.version += 1
    if library_archived:
        meta.details = {**meta.details, "library_archived": True}
    # Synchronize formal SkillRelationship edges for parent-child and related skills
    if payload.parent_skill_id and payload.parent_skill_id != skill.id:
        exists_p = db.scalar(
            select(SkillRelationship).where(
                SkillRelationship.source_skill_id == skill.id,
                SkillRelationship.target_skill_id == payload.parent_skill_id,
                SkillRelationship.relationship_type == "part_of",
            )
        )
        if not exists_p:
            db.add(SkillRelationship(source_skill_id=skill.id, target_skill_id=payload.parent_skill_id, relationship_type="part_of", is_directed=True, confidence_score=1.0, source="skill_library", approval_status="approved", approved_by_id=user.id))
    for rel_id in payload.related_skills:
        if rel_id and rel_id != skill.id and rel_id != payload.parent_skill_id:
            exists_r = db.scalar(
                select(SkillRelationship).where(
                    SkillRelationship.source_skill_id == skill.id,
                    SkillRelationship.target_skill_id == rel_id,
                    SkillRelationship.relationship_type == "related_to",
                )
            )
            if not exists_r:
                db.add(SkillRelationship(source_skill_id=skill.id, target_skill_id=rel_id, relationship_type="related_to", is_directed=False, confidence_score=1.0, source="skill_library", approval_status="approved", approved_by_id=user.id))
    db.add(DataChangeHistory(entity_table="skills", entity_id=skill.id, change_type="update" if before else "create", actor_user_id=user.id, before_json=before, after_json=payload.model_dump(mode="json"), reason=payload.distinct_reason or "Skill library edit"))
    from sqlalchemy.exc import IntegrityError
    try:
        db.flush()
        if commit: db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409,"A canonical skill with this name already exists in this scope. Refresh and use the existing skill.") from exc
    return skill_detail(skill.id, user=user, db=db)

@router.post("")
def create_skill(payload: SkillInput, company_id: str | None = None, user: User = Depends(require_permission("data_mgmt:write")), db: Session = Depends(get_db)):
    return save(payload, db, user, target_company_id=company_id)

@router.put("/{skill_id}")
def edit_skill(
    skill_id: str,
    payload: SkillInput,
    if_match: str | None = Header(None, alias="If-Match"),
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    expected_version = payload.version
    if if_match:
        try:
            expected_version = int(if_match.strip('"').replace("W/", ""))
        except ValueError:
            pass
    return save(payload, db, user, skill_id, expected_version=expected_version)


class SkillArchiveInput(BaseModel):
    archived: bool


@router.patch("/{skill_id}/archive")
def set_skill_archived(
    skill_id: str,
    payload: SkillArchiveInput,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    skill = db.scalar(select(Skill).where(Skill.id == skill_id).with_for_update())
    if skill is None:
        raise HTTPException(404, "Skill not found")
    company = get_scoped_company_id(user)
    meta = db.get(SkillLibraryMetadata, skill_id)
    if company and meta and meta.company_id and meta.company_id != company:
        raise HTTPException(404, "Skill not found")
    platform = user.role in ("platform_admin", "super_admin")
    if not platform and not (company and meta and meta.company_id == company):
        raise HTTPException(403, "You cannot manage this skill")
    was_archived = bool(meta and meta.details.get("library_archived"))
    if was_archived == payload.archived:
        return {"library_archived": was_archived}
    if payload.archived and db.scalar(select(RoleSkillMapping.pixel_id).where(
        RoleSkillMapping.skill_id == skill_id,
        RoleSkillMapping.lifecycle_status == "Active",
    ).limit(1)):
        raise HTTPException(409, "Archive the active role mappings before archiving this skill")
    if meta is None:
        meta = SkillLibraryMetadata(skill_id=skill_id, details={}, version=1)
        db.add(meta)
    meta.details = {**meta.details, "library_archived": payload.archived}
    meta.version += 1
    db.add(DataChangeHistory(
        entity_table="skills",
        entity_id=skill_id,
        change_type="archive" if payload.archived else "restore",
        actor_user_id=user.id,
        before_json={"library_archived": was_archived},
        after_json={"library_archived": payload.archived},
        reason="Skill Library archive" if payload.archived else "Skill Library restore",
    ))
    db.commit()
    return {"library_archived": payload.archived}
