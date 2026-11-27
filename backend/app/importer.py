from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import openpyxl
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import SessionLocal
from app.models import (
    Company,
    Department,
    FCPRProvisional,
    ImportRun,
    JobRole,
    PixelIdCrosswalk,
    ProficiencyLevel,
    RoleResponsibility,
    RoleSkillMapping,
    Skill,
    TrendChange,
    TrendExample,
    TrendTaxonomy,
)

EXPECTED_COUNTS = {
    "companies": 3,
    "departments": 12,
    "roles": 36,
    "skills_total": 65,
    "skills_active": 60,
    "skills_archived_all_roles": 5,
    "mappings_active": 268,
    "mappings_archived": 10,
    "mappings_total": 278,
    "duplicate_pixel_ids": 0,
    "archived_leaking_into_active_view": 0,
    "crosswalk_rows": 278,
}


class ImportReconciliationError(RuntimeError):
    """Raised when workbook parsing or reconciliation checks fail."""


@dataclass
class ReconciliationReport:
    source_filename: str
    source_sha256: str
    companies: int
    departments: int
    roles: int
    skills_total: int
    skills_active: int
    skills_archived_all_roles: int
    archived_all_roles_skill_ids: list[str]
    mappings_active: int
    mappings_archived: int
    mappings_total: int
    duplicate_pixel_ids: int
    archived_leaking_into_active_view: int
    crosswalk_rows: int
    fcpr_provisional_rows: int
    trend_taxonomy_rows: int
    trend_change_rows: int
    trend_example_rows: int
    trend_breakdown_active: dict[str, int]
    mappings_with_verified_evidence: int
    passed: bool
    failures: list[str]


def excel_to_date(value: Any) -> date | None:
    """Convert Excel serial numbers, datetimes, dates, or ISO strings to plain date."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, (int, float)):
        # Excel 1900 date system (with leap-year bug offset -> epoch 1899-12-30)
        return date(1899, 12, 30) + timedelta(days=int(value))
    if isinstance(value, str):
        cleaned = value.strip()
        if not cleaned:
            return None
        if cleaned.isdigit():
            return date(1899, 12, 30) + timedelta(days=int(cleaned))
        return date.fromisoformat(cleaned[:10])
    raise ValueError(f"Unsupported date value: {value!r}")


def compute_pixel_id(role_id: str, skill_id: str) -> str:
    return f"PX-{role_id.strip()}-{skill_id.strip()}"


def derive_skill_status(active_mapping_count: int, archived_mapping_count: int) -> str:
    if active_mapping_count > 0:
        return "Active"
    if archived_mapping_count > 0:
        return "Archived (all roles)"
    return "Unmapped"


def _clean_str(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _read_sheet_dicts(wb: openpyxl.Workbook, sheet_name: str) -> list[dict[str, Any]]:
    if sheet_name not in wb.sheetnames:
        raise ImportReconciliationError(f"Missing required sheet: {sheet_name}")
    ws = wb[sheet_name]
    rows = list(ws.iter_rows(values_only=True))
    non_empty = [
        r for r in rows if any(c is not None and str(c).strip() != "" for c in r)
    ]
    if not non_empty:
        return []
    headers = [_clean_str(h) for h in non_empty[0]]
    records: list[dict[str, Any]] = []
    for raw_row in non_empty[1:]:
        record = {
            headers[idx]: raw_row[idx] if idx < len(raw_row) else None
            for idx in range(len(headers))
            if headers[idx]
        }
        records.append(record)
    return records


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _upsert_pk(db: Session, model: type[Any], pk: Any, values: dict[str, Any]) -> Any:
    obj = db.get(model, pk)
    if obj is None:
        obj = model(**values)
        db.add(obj)
    else:
        for k, v in values.items():
            setattr(obj, k, v)
    return obj


def _count_archived_in_active_view(db: Session) -> int:
    dialect = db.bind.dialect.name if db.bind is not None else ""
    if dialect == "postgresql":
        return int(
            db.execute(
                text(
                    "SELECT COUNT(*) FROM active_role_skill_mappings "
                    "WHERE lifecycle_status = 'Archived' OR skill_trend = 'Archived'"
                )
            ).scalar_one()
        )
    return int(
        db.execute(
            select(func.count())
            .select_from(RoleSkillMapping)
            .where(
                RoleSkillMapping.lifecycle_status == "Active",
                RoleSkillMapping.skill_trend == "Archived",
            )
        ).scalar_one()
    )


def build_reconciliation_report(
    db: Session,
    source_filename: str,
    source_sha256: str,
    duplicate_pixel_ids: int = 0,
) -> ReconciliationReport:
    seed_company_ids = ["C001", "C002", "C003"]
    companies = int(
        db.execute(
            select(func.count()).select_from(Company).where(Company.id.in_(seed_company_ids))
        ).scalar_one()
    )
    departments = int(
        db.execute(
            select(func.count())
            .select_from(Department)
            .where(Department.company_id.in_(seed_company_ids))
        ).scalar_one()
    )
    roles = int(
        db.execute(
            select(func.count()).select_from(JobRole).where(JobRole.company_id.in_(seed_company_ids))
        ).scalar_one()
    )
    skills_total = int(db.execute(select(func.count()).select_from(Skill)).scalar_one())

    all_skills = list(db.execute(select(Skill.id)).scalars().all())
    active_counts = dict(
        db.execute(
            select(RoleSkillMapping.skill_id, func.count())
            .where(RoleSkillMapping.lifecycle_status == "Active")
            .group_by(RoleSkillMapping.skill_id)
        ).all()
    )
    archived_counts = dict(
        db.execute(
            select(RoleSkillMapping.skill_id, func.count())
            .where(RoleSkillMapping.lifecycle_status == "Archived")
            .group_by(RoleSkillMapping.skill_id)
        ).all()
    )

    skills_active = 0
    archived_all_roles_ids: list[str] = []
    for skill_id in sorted(all_skills):
        status = derive_skill_status(
            active_counts.get(skill_id, 0), archived_counts.get(skill_id, 0)
        )
        if status == "Active":
            skills_active += 1
        elif status == "Archived (all roles)":
            archived_all_roles_ids.append(skill_id)

    mappings_active = int(
        db.execute(
            select(func.count())
            .select_from(RoleSkillMapping)
            .where(RoleSkillMapping.lifecycle_status == "Active")
        ).scalar_one()
    )
    mappings_archived = int(
        db.execute(
            select(func.count())
            .select_from(RoleSkillMapping)
            .where(RoleSkillMapping.lifecycle_status == "Archived")
        ).scalar_one()
    )
    mappings_total = int(
        db.execute(select(func.count()).select_from(RoleSkillMapping)).scalar_one()
    )
    archived_leaking = _count_archived_in_active_view(db)
    crosswalk_rows = int(
        db.execute(select(func.count()).select_from(PixelIdCrosswalk)).scalar_one()
    )
    fcpr_rows = int(db.execute(select(func.count()).select_from(FCPRProvisional)).scalar_one())
    taxonomy_rows = int(db.execute(select(func.count()).select_from(TrendTaxonomy)).scalar_one())
    trend_change_rows = int(db.execute(select(func.count()).select_from(TrendChange)).scalar_one())
    trend_example_rows = int(db.execute(select(func.count()).select_from(TrendExample)).scalar_one())

    trend_breakdown_rows = db.execute(
        select(RoleSkillMapping.skill_trend, func.count())
        .where(RoleSkillMapping.lifecycle_status == "Active")
        .group_by(RoleSkillMapping.skill_trend)
    ).all()
    trend_breakdown_active = {str(k): int(v) for k, v in trend_breakdown_rows}

    verified_count = int(
        db.execute(
            select(func.count())
            .select_from(RoleSkillMapping)
            .where(RoleSkillMapping.evidence_status == "Verified")
        ).scalar_one()
    )

    actual = {
        "companies": companies,
        "departments": departments,
        "roles": roles,
        "skills_total": skills_total,
        "skills_active": skills_active,
        "skills_archived_all_roles": len(archived_all_roles_ids),
        "mappings_active": mappings_active,
        "mappings_archived": mappings_archived,
        "mappings_total": mappings_total,
        "duplicate_pixel_ids": duplicate_pixel_ids,
        "archived_leaking_into_active_view": archived_leaking,
        "crosswalk_rows": crosswalk_rows,
    }
    failures = [
        f"{key}: expected {expected}, got {actual[key]}"
        for key, expected in EXPECTED_COUNTS.items()
        if actual[key] != expected
    ]

    return ReconciliationReport(
        source_filename=source_filename,
        source_sha256=source_sha256,
        companies=companies,
        departments=departments,
        roles=roles,
        skills_total=skills_total,
        skills_active=skills_active,
        skills_archived_all_roles=len(archived_all_roles_ids),
        archived_all_roles_skill_ids=archived_all_roles_ids,
        mappings_active=mappings_active,
        mappings_archived=mappings_archived,
        mappings_total=mappings_total,
        duplicate_pixel_ids=duplicate_pixel_ids,
        archived_leaking_into_active_view=archived_leaking,
        crosswalk_rows=crosswalk_rows,
        fcpr_provisional_rows=fcpr_rows,
        trend_taxonomy_rows=taxonomy_rows,
        trend_change_rows=trend_change_rows,
        trend_example_rows=trend_example_rows,
        trend_breakdown_active=trend_breakdown_active,
        mappings_with_verified_evidence=verified_count,
        passed=len(failures) == 0,
        failures=failures,
    )


def run_import(
    db: Session, workbook_path: str | Path, *, preview: bool = False
) -> ReconciliationReport:
    """Validate the complete workbook and publish it in one transaction."""
    try:
        report = _stage_import(db, workbook_path)
        if preview:
            db.rollback()
        else:
            db.commit()
        return report
    except Exception:
        db.rollback()
        raise


def _stage_import(db: Session, workbook_path: str | Path) -> ReconciliationReport:
    path = Path(workbook_path)
    if not path.exists():
        raise ImportReconciliationError(f"Workbook not found: {path}")

    source_sha = _sha256_file(path)
    wb = openpyxl.load_workbook(path, data_only=True)

    # 1. Companies
    company_name_to_id: dict[str, str] = {}
    for row in _read_sheet_dicts(wb, "Companies"):
        cid = _clean_str(row["Company ID"])
        name = _clean_str(row["Company Name"])
        company_name_to_id[name] = cid
        _upsert_pk(
            db,
            Company,
            cid,
            {
                "id": cid,
                "name": name,
                "industry": _clean_str(row["Industry"]),
                "industry_domain": _clean_str(row["Industry Domain"]),
            },
        )
    db.flush()

    # 2. Departments
    dept_key_to_id: dict[tuple[str, str], str] = {}
    for row in _read_sheet_dicts(wb, "Departments"):
        did = _clean_str(row["Department ID"])
        cname = _clean_str(row["Company"])
        dname = _clean_str(row["Department Name"])
        cid = company_name_to_id[cname]
        dept_key_to_id[(cid, dname)] = did
        _upsert_pk(
            db,
            Department,
            did,
            {"id": did, "company_id": cid, "name": dname},
        )
    db.flush()

    # 3. Job_Roles
    role_to_company_dept: dict[str, tuple[str, str]] = {}
    for row in _read_sheet_dicts(wb, "Job_Roles"):
        rid = _clean_str(row["Role ID"])
        cname = _clean_str(row["Company"])
        dname = _clean_str(row["Department"])
        cid = company_name_to_id[cname]
        did = dept_key_to_id[(cid, dname)]
        role_to_company_dept[rid] = (cid, did)
        _upsert_pk(
            db,
            JobRole,
            rid,
            {
                "id": rid,
                "company_id": cid,
                "department_id": did,
                "job_title": _clean_str(row["Job Title"]),
                "job_family": _clean_str(row["Job Family"]),
                "career_level": _clean_str(row["Career Level"]),
                "industry": _clean_str(row["Industry"]),
            },
        )
    db.flush()

    # 4. Skills_Library
    for row in _read_sheet_dicts(wb, "Skills_Library"):
        sid = _clean_str(row["Skill ID"])
        raw_cat = _clean_str(row["Category"])
        cat_lower = raw_cat.lower()
        cat_slug = None
        if "programming" in cat_lower:
            cat_slug = "programming_query_languages"
        elif "industry" in cat_lower:
            cat_slug = "industry_knowledge"
        elif "technical" in cat_lower:
            cat_slug = "technical_methods"
        elif "software" in cat_lower:
            cat_slug = "software_platforms"
        elif "framework" in cat_lower:
            cat_slug = "frameworks_technologies"
        elif "tool" in cat_lower:
            cat_slug = "tools_applications"

        _upsert_pk(
            db,
            Skill,
            sid,
            {
                "id": sid,
                "name": _clean_str(row["Skill Name"]),
                "category": raw_cat,
                "category_slug": cat_slug,
                "definition": _clean_str(row["Definition"]),
                "skill_type": _clean_str(row["Type"]),
            },
        )
    db.flush()

    from app.models import SkillCanonicalIdentity
    import re
    for source_row in _read_sheet_dicts(wb,"Skills_Library"):
        source_id=_clean_str(source_row["Skill ID"])
        identity=db.get(SkillCanonicalIdentity,source_id)
        if identity is None:
            db.add(SkillCanonicalIdentity(skill_id=source_id,scope_key="global",normalized_name=re.sub(r"\s+"," ",_clean_str(source_row["Skill Name"])).casefold()))
    db.flush()

    # 5. Proficiency_Levels
    for row in _read_sheet_dicts(wb, "Proficiency_Levels"):
        level = int(row["Level"])
        src = _clean_str(row.get("Source Level ID"))
        _upsert_pk(
            db,
            ProficiencyLevel,
            level,
            {
                "level": level,
                "name": _clean_str(row["Name"]),
                "descriptor": _clean_str(row["Descriptor"]),
                "source_level_id": None if src in ("", "—") else src,
            },
        )
    db.flush()

    # 6 & 7. Role_Skill_Framework (Active) + Archived_Skills (Archived)
    seen_pixels: Counter[str] = Counter()

    for row in _read_sheet_dicts(wb, "Role_Skill_Framework"):
        pixel_id = _clean_str(row["Pixel ID"])
        role_id = _clean_str(row["Role ID"])
        skill_id = _clean_str(row["Skill ID"])
        expected_pixel = compute_pixel_id(role_id, skill_id)
        if pixel_id != expected_pixel:
            raise ImportReconciliationError(
                f"Pixel ID mismatch: got {pixel_id}, expected {expected_pixel}"
            )
        seen_pixels[pixel_id] += 1
        cid, did = role_to_company_dept[role_id]
        trend = _clean_str(row["Skill Trend"])
        if trend not in ("Current", "Emerging", "Declining"):
            raise ImportReconciliationError(
                f"Invalid active trend {trend!r} on {pixel_id}"
            )
        req_level = int(row["Required Level (1-5)"])
        if not 1 <= req_level <= 5:
            raise ImportReconciliationError(f"Invalid required level {req_level} on {pixel_id}")

        _upsert_pk(
            db,
            RoleSkillMapping,
            pixel_id,
            {
                "pixel_id": pixel_id,
                "company_id": cid,
                "department_id": did,
                "role_id": role_id,
                "skill_id": skill_id,
                "industry": _clean_str(row["Industry"]),
                "required_level": req_level,
                "requirement_type": _clean_str(row["Requirement Type"]),
                "importance": _clean_str(row["Importance"]),
                "lifecycle_status": "Active",
                "skill_trend": trend,
                "demand_direction": _clean_str(row["Demand Direction"]),
                "observation_period": _clean_str(row["Observation Period"]),
                "trend_rationale": _clean_str(row["Trend Rationale (knowledge-based)"]),
                "confidence_score": float(row["Confidence Score"]),
                "evidence_status": "Unverified",
                "archived_on": None,
                "archive_reason_category": None,
                "archive_reason": None,
                "review_flag": False,
            },
        )

    for row in _read_sheet_dicts(wb, "Archived_Skills"):
        pixel_id = _clean_str(row["Pixel ID"])
        role_id = _clean_str(row["Role ID"])
        skill_id = _clean_str(row["Skill ID"])
        expected_pixel = compute_pixel_id(role_id, skill_id)
        if pixel_id != expected_pixel:
            raise ImportReconciliationError(
                f"Archived Pixel ID mismatch: got {pixel_id}, expected {expected_pixel}"
            )
        seen_pixels[pixel_id] += 1
        cid, did = role_to_company_dept[role_id]
        archived_on = excel_to_date(row.get("Archived On"))
        reason_cat = _clean_str(row.get("Archive Reason Category"))
        reason_text = _clean_str(row.get("Archive Reason"))
        if not reason_cat or not reason_text or archived_on is None:
            raise ImportReconciliationError(
                f"Archived row {pixel_id} missing required reason/category/date"
            )
        req_level = int(row["Last Required Level (1-5)"])
        _upsert_pk(
            db,
            RoleSkillMapping,
            pixel_id,
            {
                "pixel_id": pixel_id,
                "company_id": cid,
                "department_id": did,
                "role_id": role_id,
                "skill_id": skill_id,
                "industry": _clean_str(row["Industry"]),
                "required_level": req_level,
                "requirement_type": _clean_str(row["Requirement Type"]),
                "importance": _clean_str(row["Importance"]),
                "lifecycle_status": "Archived",
                "skill_trend": "Archived",
                "demand_direction": _clean_str(row["Demand Direction"]),
                "observation_period": _clean_str(row["Observation Period"]),
                "trend_rationale": _clean_str(row["Trend Rationale (knowledge-based)"]),
                "confidence_score": float(row["Confidence Score"]),
                "evidence_status": "Unverified",
                "archived_on": archived_on,
                "archive_reason_category": reason_cat,
                "archive_reason": reason_text,
                "review_flag": False,
            },
        )
    db.flush()

    duplicate_pixel_ids = sum(1 for count in seen_pixels.values() if count > 1)

    # 8. Pixel_ID_Crosswalk
    for row in _read_sheet_dicts(wb, "Pixel_ID_Crosswalk"):
        old_rs = _clean_str(row["Old Role Skill ID"])
        pixel_id = _clean_str(row["Pixel ID (= PX-RoleID-SkillID)"])
        existing = db.execute(
            select(PixelIdCrosswalk).where(
                PixelIdCrosswalk.old_role_skill_id == old_rs,
                PixelIdCrosswalk.pixel_id == pixel_id,
            )
        ).scalar_one_or_none()
        vals = {
            "old_role_skill_id": old_rs,
            "old_framework_id": _clean_str(row["Old Framework ID"]),
            "pixel_id": pixel_id,
            "role_id": _clean_str(row["Role ID"]),
            "skill_id": _clean_str(row["Skill ID"]),
            "lifecycle_status": _clean_str(row["Lifecycle Status"]),
            "where_it_appears": _clean_str(row["Where It Appears"]),
        }
        if existing is None:
            db.add(PixelIdCrosswalk(**vals))
        else:
            for k, v in vals.items():
                setattr(existing, k, v)
    db.flush()

    # 9. Trend_Taxonomy
    taxonomy_note = None
    taxonomy_rows_raw = _read_sheet_dicts(wb, "Trend_Taxonomy")
    for row in taxonomy_rows_raw:
        if _clean_str(row.get("Trend")) == "Note":
            taxonomy_note = _clean_str(row.get("Meaning"))
    for row in taxonomy_rows_raw:
        trend_name = _clean_str(row.get("Trend"))
        if not trend_name or trend_name == "Note":
            continue
        displayed_str = _clean_str(row.get("Displayed In Framework"))
        _upsert_pk(
            db,
            TrendTaxonomy,
            trend_name,
            {
                "trend": trend_name,
                "meaning": _clean_str(row.get("Meaning")),
                "evidence_needed": _clean_str(row.get("Evidence Needed Before Publishing")),
                "displayed_in_framework": displayed_str.lower().startswith("yes"),
                "notes": taxonomy_note if trend_name == "Archived" else None,
            },
        )
    db.flush()

    # 10. Trend_Changes
    for row in _read_sheet_dicts(wb, "Trend_Changes"):
        pixel_id = _clean_str(row.get("Pixel ID"))
        if not pixel_id.startswith("PX-"):
            continue
        existing = db.execute(
            select(TrendChange).where(TrendChange.pixel_id == pixel_id)
        ).scalar_one_or_none()
        vals = {
            "pixel_id": pixel_id,
            "role_name": _clean_str(row["Role Name"]),
            "skill_name": _clean_str(row["Skill Name"]),
            "industry": _clean_str(row["Industry"]),
            "trend_previous": _clean_str(row["Trend In Uploaded File"]),
            "trend_current": _clean_str(row["Trend In This File"]),
            "reason": _clean_str(row["Reason"]),
        }
        if existing is None:
            db.add(TrendChange(**vals))
        else:
            for k, v in vals.items():
                setattr(existing, k, v)
    db.flush()

    # 11. Trend_Examples
    for row in _read_sheet_dicts(wb, "Trend_Examples"):
        trend_val = _clean_str(row["Trend"])
        industry_val = _clean_str(row["Industry"])
        role_name = _clean_str(row["Role Name"])
        skill_name = _clean_str(row["Skill Name"])
        existing = db.execute(
            select(TrendExample).where(
                TrendExample.trend == trend_val,
                TrendExample.industry == industry_val,
                TrendExample.role_name == role_name,
                TrendExample.skill_name == skill_name,
            )
        ).scalar_one_or_none()
        vals = {
            "trend": trend_val,
            "industry": industry_val,
            "role_name": role_name,
            "skill_name": skill_name,
            "required_level_label": _clean_str(row["Required Level"]),
            "requirement_type": _clean_str(row["Requirement Type"]),
            "why": _clean_str(row["Why"]),
        }
        if existing is None:
            db.add(TrendExample(**vals))
        else:
            for k, v in vals.items():
                setattr(existing, k, v)
    db.flush()

    # 12. FCPR_Provisional
    for row in _read_sheet_dicts(wb, "FCPR_Provisional"):
        role_id = _clean_str(row["Role ID"])
        func_id = _clean_str(row["Function ID"])
        task_id = _clean_str(row["Task ID"])
        cid, _ = role_to_company_dept[role_id]
        existing = db.execute(
            select(FCPRProvisional).where(
                FCPRProvisional.role_id == role_id,
                FCPRProvisional.function_id == func_id,
                FCPRProvisional.task_id == task_id,
            )
        ).scalar_one_or_none()
        vals = {
            "role_id": role_id,
            "company_id": cid,
            "function_id": func_id,
            "function_text": _clean_str(row["Function"]),
            "task_id": task_id,
            "task_text": _clean_str(row["Task"]),
            "status": _clean_str(row["Status"]),
        }
        if existing is None:
            db.add(FCPRProvisional(**vals))
        else:
            for k, v in vals.items():
                setattr(existing, k, v)

        # Mirror to normalized role_responsibilities
        resp_uid = f"RESP-{role_id}-{func_id}-{task_id}"
        existing_resp = db.execute(
            select(RoleResponsibility).where(RoleResponsibility.responsibility_uid == resp_uid)
        ).scalar_one_or_none()
        resp_vals = {
            "responsibility_uid": resp_uid,
            "role_id": role_id,
            "company_id": cid,
            "function_name": _clean_str(row["Function"]),
            "task_statement": _clean_str(row["Task"]),
            "source": "fcpr_provisional",
        }
        if existing_resp is None:
            db.add(RoleResponsibility(**resp_vals))
        else:
            for k, v in resp_vals.items():
                setattr(existing_resp, k, v)
    db.flush()

    report = build_reconciliation_report(
        db=db,
        source_filename=path.name,
        source_sha256=source_sha,
        duplicate_pixel_ids=duplicate_pixel_ids,
    )
    if not report.passed:
        raise ImportReconciliationError(
            "Reconciliation check failed: " + "; ".join(report.failures)
        )

    db.add(
        ImportRun(
            source_filename=report.source_filename,
            source_sha256=report.source_sha256,
            reconciliation_json=asdict(report),
            passed=report.passed,
        )
    )
    # Explicit setup installs the reviewed identity dictionary, never a search request.
    from app.services.role_taxonomy_store import seed_role_taxonomy
    seed_role_taxonomy(db)
    from app.services.skill_uniqueness import backfill_terms
    backfill_terms(db)
    db.flush()
    return report


def format_reconciliation_report(report: ReconciliationReport) -> str:
    return json.dumps(asdict(report), indent=2)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate and import the v3 reference workbook")
    parser.add_argument("workbook", nargs="?", default=get_settings().workbook_path)
    parser.add_argument("--preview", action="store_true", help="Validate and roll back the staged rows")
    args = parser.parse_args(argv)
    db = SessionLocal()
    try:
        report = run_import(db, args.workbook, preview=args.preview)
        print("Import preview validated and rolled back" if args.preview else "Import committed")
        print(format_reconciliation_report(report))
        return 0
    except Exception as exc:
        print(f"Import FAILED: {exc}", file=sys.stderr)
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())

