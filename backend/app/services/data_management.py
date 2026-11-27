from __future__ import annotations

import csv
import io
import json
import uuid
from itertools import chain
from pathlib import Path
from datetime import date, datetime, timezone
from typing import Any, BinaryIO

from openpyxl import Workbook, load_workbook
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models import (
    Company,
    DataImportBatch,
    JobRole,
    MappingChangeProposal,
    MappingDraft,
    MarketJobPosting,
    MarketPostingSkill,
    MarketSource,
    MasterTermMapping,
    RoleSkillMapping,
    Skill,
    SkillLibraryMetadata,
    TaxonomyDomain,
    TaxonomyRole,
    TaxonomyTechStack,
    User,
)
from app.services.common_foundational_skills import COMMON_FOUNDATIONAL_SKILLS
from app.services.market_analytics import (
    _build_dedup_hash,
    _normalize_jd_text,
    get_market_dataset_summary,
    ingest_market_postings,
)
from app.services.taxonomy_catalog import (
    _slugify,
    ensure_taxonomy_seeded,
)
from app.services.validator import normalize_skill_name

STAGING_DIR = Path(__file__).resolve().parents[2] / "storage" / "import_staging"

DATASET_SPECS: dict[str, dict[str, Any]] = {
    "job_descriptions": {
        "label": "1. Original Job Descriptions",
        "required": ["external_posting_id", "canonical_role", "industry"],
        "columns": [
            "external_posting_id",
            "source_name",
            "canonical_role",
            "domain",
            "industry",
            "geography",
            "posted_date",
            "raw_title",
            "source_url",
            "jd_text",
            "skills",
        ],
        "sample": {
            "external_posting_id": "JD-BULK-001",
            "source_name": "Admin Bulk JD Import",
            "canonical_role": "Full Stack Developer",
            "domain": "Full Stack Development",
            "industry": "Information Technology Services",
            "geography": "Global",
            "posted_date": "2026-06-15",
            "raw_title": "Java Full Stack Developer",
            "source_url": "https://careers.example.com/jobs/jd-bulk-001",
            "jd_text": "Hiring Java Full Stack Developer with Java, Spring Boot, React, and SQL.",
            "skills": "Java;Spring Boot;React;SQL",
        },
    },
    "job_roles": {
        "label": "2. Job Roles & Role Variations",
        "required": ["domain", "role_name"],
        "columns": ["role_id", "domain", "role_name", "default_industry", "description"],
        "sample": {
            "role_id": "",
            "domain": "Full Stack Development",
            "role_name": "Full Stack Architect",
            "default_industry": "Information Technology Services",
            "description": "Designs end-to-end web and cloud-native architectures.",
        },
    },
    "domains": {
        "label": "3. Domains & Subdomains",
        "required": ["domain_name"],
        "columns": ["domain_id", "domain_name", "description"],
        "sample": {
            "domain_id": "",
            "domain_name": "Platform Engineering",
            "description": "Internal developer platforms, Golden Paths, and self-service infra.",
        },
    },
    "tech_stacks": {
        "label": "4. Technology Stacks",
        "required": ["role_name", "stack_name", "skills"],
        "columns": ["stack_id", "domain_name", "role_name", "stack_name", "skills", "experience_notes"],
        "sample": {
            "stack_id": "",
            "domain_name": "Full Stack Development",
            "role_name": "Full Stack Developer",
            "stack_name": "Go + React Stack",
            "skills": "Go|Gin|React|PostgreSQL|Docker",
            "experience_notes": "Experienced microservices full-stack delivery.",
        },
    },
    "skills": {
        "label": "5. Skills & Skill Categories",
        "required": ["skill_name", "skill_category"],
        "columns": ["skill_id", "skill_name", "skill_category", "definition", "status"],
        "sample": {
            "skill_id": "SKL-CUSTOM-001",
            "skill_name": "FastAPI",
            "skill_category": "Frameworks & Libraries",
            "definition": "Build high-performance typed REST APIs in Python.",
            "status": "active",
        },
    },
    "short_forms": {
        "label": "6. Short-Form Words & Full Forms",
        "required": ["short_form", "full_form"],
        "columns": ["short_form", "full_form", "category"],
        "sample": {
            "short_form": "K8S",
            "full_form": "Kubernetes",
            "category": "Cloud & DevOps",
        },
    },
    "skill_synonyms": {
        "label": "7. Skill Synonyms & Aliases",
        "required": ["alias", "canonical_skill"],
        "columns": ["alias", "canonical_skill", "category"],
        "sample": {
            "alias": "postgres",
            "canonical_skill": "PostgreSQL",
            "category": "Databases",
        },
    },
    "experience_rules": {
        "label": "8. Fresher & Experienced Skill Configs",
        "required": ["experience_level", "skill_name", "skill_category", "base_proficiency"],
        "columns": [
            "experience_level",
            "skill_id",
            "skill_name",
            "skill_category",
            "base_proficiency",
            "definition",
        ],
        "sample": {
            "experience_level": "Fresher",
            "skill_id": "COM-001",
            "skill_name": "Listening",
            "skill_category": "Communication",
            "base_proficiency": "2",
            "definition": "Comprehend verbal instructions and stakeholder feedback accurately.",
        },
    },
    "role_skill_mappings": {
        "label": "9. Mandatory & Preferred Role-Skill Mappings",
        "required": ["role_id", "skill_id", "required_proficiency"],
        "columns": ["role_id", "skill_id", "required_proficiency", "requirement_type", "importance", "status"],
        "sample": {
            "role_id": "R001",
            "skill_id": "S001",
            "required_proficiency": "4",
            "importance": "High",
            "requirement_type": "Mandatory",
            "status": "In Review",
        },
    },
    "market_evidence": {
        "label": "10. Market Evidence & P1/P2 Datasets",
        "required": ["external_posting_id", "canonical_role", "industry", "posted_date"],
        "columns": [
            "external_posting_id",
            "source_name",
            "canonical_role",
            "domain",
            "industry",
            "geography",
            "posted_date",
            "jd_text",
            "skills",
        ],
        "sample": {
            "external_posting_id": "MKT-P1-001",
            "source_name": "Verified P1/P2 Feed",
            "canonical_role": "Data Analyst",
            "domain": "Data Analytics",
            "industry": "Information Technology Services",
            "geography": "Global",
            "posted_date": "2026-01-15",
            "jd_text": "Data Analyst requiring SQL, Python, and Power BI.",
            "skills": "SQL;Python;Power BI",
        },
    },
}


def _parse_uploaded_file(filename: str, raw_bytes: bytes | BinaryIO) -> tuple[str, list[str], list[dict[str, str]]]:
    lower = filename.lower()
    if lower.endswith(".csv"):
        try:
            content = raw_bytes if isinstance(raw_bytes, bytes) else raw_bytes.read()
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValueError("CSV file must be UTF-8 encoded.") from exc
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            raise ValueError("CSV file has no header row.")
        headers = [h.strip() for h in reader.fieldnames if h and h.strip()]
        from app.services.smart_import_classifier import normalize_header
        if len({normalize_header(h) for h in headers})!=len(headers):raise ValueError("Duplicate normalized column headers")
        rows = [
            {(k.strip().lower() if k else ""): (v.strip() if isinstance(v, str) else "") for k, v in r.items()}
            for r in reader
        ]
        return "csv", headers, rows

    if lower.endswith(".xlsx"):
        try:
            source = io.BytesIO(raw_bytes) if isinstance(raw_bytes, bytes) else raw_bytes
            wb = load_workbook(source, read_only=True, data_only=True)
        except Exception as exc:
            raise ValueError("Unable to read .xlsx Excel workbook.") from exc
        try:
            worksheet = wb.active
            if worksheet is None or not hasattr(worksheet, "iter_rows"):
                raise ValueError("Excel workbook has no active data worksheet.")
            worksheet_rows = worksheet.iter_rows(values_only=True)
            header_row = next(worksheet_rows, None)
            if header_row is None:
                raise ValueError("Excel worksheet is empty.")
            headers = [str(c).strip() if c is not None else "" for c in header_row]
            if not any(headers):
                raise ValueError("Excel worksheet has no header row.")
            from app.services.smart_import_classifier import normalize_header
            nonempty = [normalize_header(h) for h in headers if h]
            if len(set(nonempty)) != len(nonempty):
                raise ValueError("Duplicate normalized column headers")
            columns = [(idx, name.lower()) for idx, name in enumerate(headers) if name]
            rows: list[dict[str, str]] = []
            for raw_row in worksheet_rows:
                if all(v is None or str(v).strip() == "" for v in raw_row):
                    continue
                item: dict[str, str] = {}
                for idx, name in columns:
                    val = raw_row[idx] if idx < len(raw_row) else None
                    if isinstance(val, datetime):
                        item[name] = val.date().isoformat()
                    else:
                        item[name] = str(val).strip() if val is not None else ""
                rows.append(item)
        finally:
            wb.close()
        return "xlsx", headers, rows

    raise ValueError("Unsupported file format. Please upload a .csv or .xlsx file.")


def _serialize_rows(columns: list[str], rows: list[dict[str, Any]], fmt: str) -> tuple[bytes, str]:
    if fmt == "xlsx":
        wb = Workbook()
        ws = wb.active
        ws.title = "Data"
        ws.append(columns)
        for row in rows:
            ws.append([row.get(c, "") for c in columns])
        buf = io.BytesIO()
        wb.save(buf)
        return (
            buf.getvalue(),
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    buf_str = io.StringIO()
    writer = csv.DictWriter(buf_str, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({c: row.get(c, "") for c in columns})
    return buf_str.getvalue().encode("utf-8"), "text/csv"


def get_dataset_records(
    db: Session,
    dataset_type: str,
    *,
    search: str = "",
    page: int = 1,
    page_size: int = 20,
) -> dict[str, Any]:
    spec = DATASET_SPECS.get(dataset_type)
    if spec is None:
        raise ValueError(f"Unsupported dataset_type '{dataset_type}'.")
    ensure_taxonomy_seeded(db)

    offset = (page - 1) * page_size
    records: list[dict[str, Any]] = []
    total = 0

    if dataset_type in ("job_descriptions", "market_evidence"):
        stmt = select(MarketJobPosting)
        if search.strip():
            pat = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    MarketJobPosting.raw_title.ilike(pat),
                    MarketJobPosting.canonical_role.ilike(pat),
                    MarketJobPosting.industry.ilike(pat),
                    MarketJobPosting.geography.ilike(pat),
                    MarketJobPosting.external_posting_id.ilike(pat),
                )
            )
        total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        items = db.scalars(
            stmt.options(joinedload(MarketJobPosting.skills), joinedload(MarketJobPosting.source))
            .order_by(MarketJobPosting.id.desc())
            .offset(offset)
            .limit(page_size)
        ).unique().all()

        for p in items:
            records.append({
                "external_posting_id": p.external_posting_id,
                "source_name": p.source.name if p.source else "Dataset",
                "canonical_role": p.canonical_role,
                "domain": p.domain or "",
                "industry": p.industry,
                "geography": p.geography,
                "posted_date": p.posted_date.isoformat(),
                "raw_title": p.raw_title or "",
                "skills": "; ".join(s.skill_name_normalized for s in p.skills[:6]),
            })
        columns = ["external_posting_id", "source_name", "canonical_role", "industry", "geography", "posted_date", "raw_title", "skills"]

    elif dataset_type == "job_roles":
        stmt = select(TaxonomyRole)
        if search.strip():
            pat = f"%{search.strip()}%"
            stmt = stmt.where(or_(TaxonomyRole.name.ilike(pat), TaxonomyRole.default_industry.ilike(pat)))
        total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        items = db.scalars(stmt.order_by(TaxonomyRole.id).offset(offset).limit(page_size)).all()
        for r in items:
            records.append({
                "role_id": r.id,
                "domain": r.domain.name if r.domain else "",
                "role_name": r.name,
                "default_industry": r.default_industry,
                "description": r.description or "",
            })
        columns = ["role_id", "domain", "role_name", "default_industry", "description"]

    elif dataset_type == "domains":
        stmt = select(TaxonomyDomain)
        if search.strip():
            pat = f"%{search.strip()}%"
            stmt = stmt.where(TaxonomyDomain.name.ilike(pat))
        total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        items = db.scalars(stmt.order_by(TaxonomyDomain.id).offset(offset).limit(page_size)).all()
        for d in items:
            records.append({"domain_id": d.id, "domain_name": d.name, "description": d.description or ""})
        columns = ["domain_id", "domain_name", "description"]

    elif dataset_type == "skills":
        stmt = select(Skill)
        if search.strip():
            pat = f"%{search.strip()}%"
            stmt = stmt.where(or_(Skill.name.ilike(pat), Skill.category.ilike(pat)))
        total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        items = db.scalars(stmt.order_by(Skill.id).offset(offset).limit(page_size)).all()
        for sk in items:
            records.append({
                "skill_id": sk.id,
                "skill_name": sk.name,
                "skill_category": sk.category,
                "definition": sk.definition,
                "status": sk.status,
            })
        columns = ["skill_id", "skill_name", "skill_category", "definition", "status"]

    else:
        columns = spec.get("columns", [])
        total = 0

    return {
        "dataset_type": dataset_type,
        "total": total,
        "page": page,
        "page_size": page_size,
        "columns": columns,
        "records": records,
    }


def list_supported_datasets(db: Session) -> list[dict[str, Any]]:
    ensure_taxonomy_seeded(db)
    counts = {
        "job_descriptions": int(db.execute(select(func.count()).select_from(MarketJobPosting)).scalar_one()),
        "job_roles": int(db.execute(select(func.count()).select_from(TaxonomyRole)).scalar_one()),
        "domains": int(db.execute(select(func.count()).select_from(TaxonomyDomain)).scalar_one()),
        "tech_stacks": int(db.execute(select(func.count()).select_from(TaxonomyTechStack)).scalar_one()),
        "skills": int(db.execute(select(func.count()).select_from(Skill)).scalar_one()),
        "short_forms": int(
            db.execute(
                select(func.count()).select_from(MasterTermMapping).where(MasterTermMapping.mapping_type == "short_form")
            ).scalar_one()
        ),
        "skill_synonyms": int(
            db.execute(
                select(func.count()).select_from(MasterTermMapping).where(MasterTermMapping.mapping_type == "synonym")
            ).scalar_one()
        ),
        "experience_rules": len(COMMON_FOUNDATIONAL_SKILLS),
        "role_skill_mappings": int(db.execute(select(func.count()).select_from(RoleSkillMapping)).scalar_one()),
        "market_evidence": int(db.execute(select(func.count()).select_from(MarketJobPosting)).scalar_one()),
    }
    return [
        {
            "dataset_type": key,
            "label": spec["label"],
            "required_columns": spec["required"],
            "columns": spec["columns"],
            "record_count": counts.get(key, 0),
        }
        for key, spec in DATASET_SPECS.items()
    ]


def generate_template_bytes(dataset_type: str, fmt: str) -> tuple[bytes, str, str]:
    from app.services.company_framework_import import DATASET, template_bytes

    if dataset_type == DATASET:
        return template_bytes(fmt)
    spec = DATASET_SPECS.get(dataset_type)
    if spec is None:
        raise ValueError(f"Unsupported dataset_type '{dataset_type}'.")
    content, media = _serialize_rows(spec["columns"], [spec["sample"]], fmt)
    ext = "xlsx" if fmt == "xlsx" else "csv"
    return content, media, f"{dataset_type}_template.{ext}"


def export_dataset_bytes(
    db: Session, dataset_type: str, fmt: str, *, company_id: str | None = None
) -> tuple[bytes, str, str]:
    spec = DATASET_SPECS.get(dataset_type)
    if spec is None:
        raise ValueError(f"Unsupported dataset_type '{dataset_type}'.")
    ensure_taxonomy_seeded(db)
    rows: list[dict[str, Any]] = []

    if dataset_type in ("job_descriptions", "market_evidence"):
        postings = db.execute(select(MarketJobPosting).limit(500)).scalars().all()
        for p in postings:
            rows.append(
                {
                    "external_posting_id": p.external_posting_id,
                    "source_name": p.source.name if p.source else "Dataset",
                    "canonical_role": p.canonical_role,
                    "domain": p.domain or "",
                    "industry": p.industry,
                    "geography": p.geography,
                    "posted_date": p.posted_date.isoformat(),
                    "raw_title": p.raw_title or "",
                    "source_url": p.source_url or "",
                    "jd_text": p.jd_text or "",
                    "skills": ";".join(s.skill_name_normalized for s in p.skills),
                }
            )
    elif dataset_type == "domains":
        for d in db.execute(select(TaxonomyDomain).order_by(TaxonomyDomain.id)).scalars().all():
            rows.append({"domain_id": d.id, "domain_name": d.name, "description": d.description or ""})
    elif dataset_type == "job_roles":
        for r in db.execute(select(TaxonomyRole).order_by(TaxonomyRole.id)).scalars().all():
            rows.append(
                {
                    "role_id": r.id,
                    "domain": r.domain.name if r.domain else "",
                    "role_name": r.name,
                    "default_industry": r.default_industry,
                    "description": r.description or "",
                }
            )
    elif dataset_type == "tech_stacks":
        for s in db.execute(select(TaxonomyTechStack).order_by(TaxonomyTechStack.id)).scalars().all():
            rows.append(
                {
                    "stack_id": s.id,
                    "domain_name": s.role.domain.name if s.role and s.role.domain else "",
                    "role_name": s.role.name if s.role else "",
                    "stack_name": s.name,
                    "skills": "|".join(sk.get("skill_name", "") for sk in (s.skills_json or [])),
                    "experience_notes": s.experience_notes or "",
                }
            )
    elif dataset_type == "skills":
        for sk in db.execute(select(Skill).order_by(Skill.id)).scalars().all():
            rows.append(
                {
                    "skill_id": sk.id,
                    "skill_name": sk.name,
                    "skill_category": sk.category,
                    "definition": sk.definition,
                    "status": sk.status,
                }
            )
    elif dataset_type == "short_forms":
        for m in db.execute(
            select(MasterTermMapping).where(MasterTermMapping.mapping_type == "short_form")
        ).scalars().all():
            rows.append(
                {"short_form": m.source_term, "full_form": m.target_term, "category": m.category or ""}
            )
    elif dataset_type == "skill_synonyms":
        for m in db.execute(
            select(MasterTermMapping).where(MasterTermMapping.mapping_type == "synonym")
        ).scalars().all():
            rows.append(
                {"alias": m.source_term, "canonical_skill": m.target_term, "category": m.category or ""}
            )
    elif dataset_type == "experience_rules":
        for spec_item in COMMON_FOUNDATIONAL_SKILLS:
            rows.append(
                {
                    "experience_level": "Fresher",
                    "skill_id": spec_item.skill_id,
                    "skill_name": spec_item.skill_name,
                    "skill_category": spec_item.category,
                    "base_proficiency": spec_item.base_proficiency,
                    "definition": spec_item.definition,
                }
            )
    elif dataset_type == "role_skill_mappings":
        mappings = select(RoleSkillMapping).where(
            RoleSkillMapping.lifecycle_status == "Active",
            RoleSkillMapping.approval_status == "Published",
        )
        if company_id is not None:
            mappings = mappings.where(RoleSkillMapping.company_id == company_id)
        for mp in db.scalars(mappings.order_by(RoleSkillMapping.pixel_id)):
            rows.append(
                {
                    "Pixel ID": mp.pixel_id,
                    "role_id": mp.role_id,
                    "skill_id": mp.skill_id,
                    "required_proficiency": mp.required_level,
                    "requirement_type": mp.requirement_type,
                    "importance": mp.importance,
                    "status": mp.lifecycle_status,
                }
            )

    columns = spec["columns"]
    if dataset_type == "role_skill_mappings":
        columns = ["Pixel ID", *columns]
    content, media = _serialize_rows(columns, rows, fmt)
    ext = "xlsx" if fmt == "xlsx" else "csv"
    return content, media, f"{dataset_type}_export.{ext}"


def scoped_mapping_target(db: Session, company_id: str, role_id: str, skill_id: str, *, lock: bool = False):
    from app.importer import compute_pixel_id

    role_query = select(JobRole).where(JobRole.id == role_id, JobRole.company_id == company_id)
    role = db.scalar(role_query.with_for_update() if lock else role_query)
    if not role:
        raise ValueError("Role is not registered in the selected organisation.")
    skill = db.get(Skill, skill_id)
    metadata = db.get(SkillLibraryMetadata, skill_id) if skill else None
    if not skill or (metadata and metadata.company_id not in (None, company_id)):
        raise ValueError("Skill is not available to the selected organisation.")
    if metadata and (metadata.details or {}).get("library_archived"):
        raise ValueError("Skill is archived in the library.")
    pixel_id = compute_pixel_id(role_id, skill_id)
    if len(pixel_id) > 64:
        raise ValueError("Role and skill IDs exceed the supported Pixel ID length.")
    query = select(RoleSkillMapping).where(
        RoleSkillMapping.company_id == company_id,
        RoleSkillMapping.role_id == role_id,
        RoleSkillMapping.skill_id == skill_id,
    )
    mapping = db.scalar(query.with_for_update() if lock else query)
    if mapping and mapping.lifecycle_status != "Active":
        raise ValueError("Restore archived mappings through their lifecycle workflow.")
    if not mapping and db.get(RoleSkillMapping, pixel_id):
        raise ValueError("The generated Pixel ID is already assigned to another mapping.")
    return role, pixel_id, mapping


def _scoped_mapping_row(db, company_id, row, overwrite_existing, *, lock=False):
    role_id, skill_id = row["role_id"].strip(), row["skill_id"].strip()
    _, pixel_id, mapping = scoped_mapping_target(db, company_id, role_id, skill_id, lock=lock)
    try:
        level = int(row["required_proficiency"])
        if not 1 <= level <= 5:
            raise ValueError()
    except ValueError:
        raise ValueError("Required proficiency must be an integer from 1 to 5.") from None
    proposed = {
        "required_level": level,
        "requirement_type": row.get("requirement_type") or (mapping.requirement_type if mapping else "Mandatory"),
        "importance": row.get("importance") or (mapping.importance if mapping else "Medium"),
    }
    if proposed["importance"] not in {"Critical", "High", "Medium", "Low"} or proposed["requirement_type"] not in {"Mandatory", "Optional", "Preferred", "Developmental"}:
        raise ValueError("Invalid importance or requirement type.")
    if mapping:
        if not overwrite_existing or all(getattr(mapping, key) == value for key, value in proposed.items()):
            return pixel_id, mapping, proposed, True
        pending = db.scalar(select(MappingChangeProposal.id).where(
            MappingChangeProposal.pixel_id == mapping.pixel_id, MappingChangeProposal.status == "In Review",
        ).limit(1))
        return pixel_id, mapping, proposed, bool(pending)
    draft = db.scalar(select(MappingDraft.id).where(
        MappingDraft.pixel_id == pixel_id, MappingDraft.status == "Draft",
    ).limit(1))
    return pixel_id, mapping, proposed, bool(draft)


def preview_data_import(
    db: Session,
    *,
    dataset_type: str,
    filename: str,
    raw_bytes: bytes | BinaryIO,
    overwrite_existing: bool,
    user: User,
    company_id: str | None = None,
) -> dict[str, Any]:
    from app.services.company_framework_import import DATASET, create_batch

    if dataset_type == DATASET:
        if not company_id or not db.get(Company, company_id):
            raise ValueError("Select a valid organisation for the framework import.")
        file_format, _, rows = _parse_uploaded_file(filename, raw_bytes)
        if len(rows) > 10_000:
            raise ValueError("Framework imports support up to 10,000 rows per file.")
        if not rows:
            raise ValueError("The framework file contains no data rows.")
        return create_batch(db, company_id, user, filename, file_format, rows, overwrite_existing)
    spec = DATASET_SPECS.get(dataset_type)
    if spec is None:
        raise ValueError(f"Unsupported dataset_type '{dataset_type}'.")
    if company_id is not None and (dataset_type != "role_skill_mappings" or not db.get(Company, company_id)):
        raise ValueError("Select a valid organisation for the framework import.")

    file_format, headers, raw_rows = _parse_uploaded_file(filename, raw_bytes)
    if company_id is not None and len(raw_rows) > 10_000:
        raise ValueError("Framework imports support up to 10,000 rows per file.")

    # Smart column detection and auto-classification for job_descriptions
    _smart_mode = dataset_type in ("job_descriptions", "market_evidence")
    _col_map: dict[str, str] = {}
    if _smart_mode:
        from app.services.smart_import_classifier import (
            classify_row as _classify_row,
            detect_column_mapping as _detect_col_map,
            clear_role_input_cache as _clear_role_cache,
        )
        _clear_role_cache()
        _col_map = _detect_col_map(headers)
    else:
        header_set = {h.lower() for h in headers}
        missing_cols = [c for c in spec["required"] if c not in header_set]
        if missing_cols:
            raise ValueError(f"Missing required column(s): {', '.join(missing_cols)}")

    errors: list[dict[str, Any]] = []
    duplicate_count = 0
    seen_keys: set[str] = set()
    _batch_uid_prefix = f"PREV-{uuid.uuid4().hex[:8].upper()}"

    # Load existing external_posting_ids and taxonomy lookup once to eliminate 100k+ DB queries in the loop
    existing_external_ids: set[str] = set()
    _taxonomy_lookup: dict[str, Any] = {}
    if _smart_mode:
        existing_external_ids = set(
            db.scalars(select(MarketJobPosting.external_posting_id)).all()
        )
        from app.services.smart_import_classifier import build_taxonomy_lookup
        _taxonomy_lookup = build_taxonomy_lookup(db)

    batch_uid = f"IMP-{uuid.uuid4().hex[:10].upper()}"
    staging_file = STAGING_DIR / f"{batch_uid}.jsonl"
    if company_id is None:
        STAGING_DIR.mkdir(parents=True, exist_ok=True)

    preview_sample_rows: list[dict[str, Any]] = []
    valid_count = 0

    with (io.StringIO() if company_id is not None else open(staging_file, "w", encoding="utf-8")) as stage_f:
        for idx, row in enumerate(raw_rows, start=2):
            # For smart mode: auto-classify missing fields instead of rejecting
            if _smart_mode:
                row = _classify_row(row, _col_map, _batch_uid_prefix, idx, db=db, taxonomy_lookup=_taxonomy_lookup)
                # Only skip truly unresolvable rows (no title, no JD, no company = confidence 0)
                if row.get("_classification_confidence", 1.0) == 0.0:
                    if len(errors) < 200:
                        errors.append(
                            {"row_number": idx, "error": "Unresolved field(s): " + ", ".join(row.get("_unresolved",[])), "raw": row}
                        )
                    continue
            else:
                missing_vals = [c for c in spec["required"] if not (row.get(c) or "").strip()]
                if missing_vals:
                    if company_id is not None or len(errors) < 200:
                        errors.append(
                            {"row_number": idx, "error": f"Missing required value(s): {', '.join(missing_vals)}", "raw": row}
                        )
                    continue

            # Build deduplication key per dataset
            if dataset_type in ("job_descriptions", "market_evidence"):
                comp_prefix = str(row.get("company") or row.get("source_name") or "").strip().lower()
                _ext_id = (row.get("external_posting_id") or "").strip()
                key = f"{comp_prefix}:{_ext_id.lower()}"
                
                raw_date = row.get("posted_date")
                if isinstance(raw_date, (datetime, date)):
                    posted_date = raw_date.strftime("%Y-%m-%d")
                else:
                    posted_date = str(raw_date or date.today().isoformat()).strip()
                    if " " in posted_date:
                        posted_date = posted_date.split(" ")[0]
                    elif "T" in posted_date:
                        posted_date = posted_date.split("T")[0]
                try:
                    date.fromisoformat(posted_date)
                except ValueError:
                    posted_date = date.today().isoformat()
                row["posted_date"] = posted_date

                if not _ext_id.startswith("SYNTH-"):
                    if _ext_id in existing_external_ids and not overwrite_existing:
                        duplicate_count += 1
                        continue
            elif dataset_type == "domains":
                key = _slugify(row["domain_name"])
            elif dataset_type == "job_roles":
                key = _slugify(f"{row['domain']}-{row['role_name']}")
            elif dataset_type == "tech_stacks":
                key = _slugify(f"{row['role_name']}-{row['stack_name']}")
            elif dataset_type == "skills":
                row["skill_id"] = (row.get("skill_id") or ("CS" + uuid.uuid4().hex[:26])).strip().upper()
                key = normalize_skill_name(row["skill_name"]).casefold()
                existing_skill = next((skill for skill in db.scalars(select(Skill)) if normalize_skill_name(skill.name).casefold()==key),None)
                if existing_skill:
                    duplicate_count += 1
                    continue
            elif dataset_type == "short_forms":
                key = f"sf:{row['short_form'].strip().lower()}"
            elif dataset_type == "skill_synonyms":
                key = f"syn:{row['alias'].strip().lower()}"
            elif dataset_type == "role_skill_mappings":
                if company_id is not None:
                    try:
                        key, mapping, proposed, duplicate = _scoped_mapping_row(db, company_id, row, overwrite_existing)
                    except ValueError as exc:
                        errors.append({"row_number": idx, "error": str(exc), "raw": row})
                        continue
                    if duplicate or key in seen_keys:
                        duplicate_count += 1
                        continue
                    seen_keys.add(key)
                    row = {
                        "role_id": row["role_id"].strip(), "skill_id": row["skill_id"].strip(),
                        "required_proficiency": str(proposed["required_level"]),
                        "requirement_type": proposed["requirement_type"], "importance": proposed["importance"],
                        "action": "Update mapping" if mapping else "Create mapping",
                        "_before": _mapping_snapshot(mapping) if mapping else None,
                    }
                    preview_sample_rows.append(row)
                    valid_count += 1
                    continue
                existing_mapping=db.scalar(select(RoleSkillMapping).where(RoleSkillMapping.role_id==row["role_id"].strip(),RoleSkillMapping.skill_id==row["skill_id"].strip()))
                if not existing_mapping or existing_mapping.lifecycle_status!="Active":
                    errors.append({"row_number":idx,"error":"Select an existing active mapping. New Draft authoring and archived lifecycle changes require their governance workflow.","raw":row})
                    continue
                row["importance"]=row.get("importance") or existing_mapping.importance
                row["requirement_type"]=row.get("requirement_type") or existing_mapping.requirement_type
                if row["importance"] not in {"High","Medium","Low"} or row["requirement_type"] not in {"Mandatory","Optional","Preferred","Developmental"}:
                    errors.append({"row_number":idx,"error":"Invalid importance or requirement type","raw":row});continue
                key = f"{row['role_id'].strip()}:{row['skill_id'].strip()}"
                try:
                    prof = int(row["required_proficiency"])
                    if prof < 1 or prof > 5:
                        raise ValueError()
                except ValueError:
                    if len(errors) < 200:
                        errors.append(
                            {"row_number": idx, "error": "required_proficiency must be an integer 1..5.", "raw": row}
                        )
                    continue
            else:
                key = f"{row.get('experience_level','')}:{row.get('skill_name','')}".lower()

            if key in seen_keys:
                duplicate_count += 1
                continue
            seen_keys.add(key)
            stage_f.write(json.dumps(row) + "\n")
            valid_count += 1
            if len(preview_sample_rows) < 100:
                preview_sample_rows.append(row)

    batch = DataImportBatch(
        batch_uid=batch_uid,
        dataset_type=dataset_type,
        company_id=company_id,
        filename=filename,
        file_format=file_format,
        overwrite_existing=overwrite_existing,
        uploaded_by_user_id=user.id,
        uploaded_by_email=user.email,
        status="PREVIEW",
        total_rows=len(raw_rows),
        valid_rows=valid_count,
        duplicate_rows=duplicate_count,
        error_rows=len(raw_rows)-valid_count-duplicate_count,
        parsed_rows_json=preview_sample_rows,
        errors_json=errors if company_id is not None else errors[:200],
    )
    db.add(batch)
    db.commit()
    db.refresh(batch)
    return _batch_to_dict(batch, include_preview=True)


def _mapping_snapshot(mapping):
    from app.routers.organisation_management import snapshot
    return snapshot(mapping)


def confirm_data_import(db: Session, batch_uid: str) -> dict[str, Any]:
    try:
        return _confirm_data_import(db,batch_uid)
    except Exception:
        db.rollback()
        raise


def _confirm_data_import(db: Session, batch_uid: str) -> dict[str, Any]:
    batch = db.execute(
        select(DataImportBatch).where(DataImportBatch.batch_uid == batch_uid).with_for_update()
    ).scalar_one_or_none()
    if batch is None:
        raise ValueError("Import batch not found.")
    if batch.status != "PREVIEW":
        raise ValueError(f"Batch '{batch_uid}' is already '{batch.status}'.")

    from app.services.company_framework_import import DATASET, submit_batch

    if batch.dataset_type == DATASET:
        return submit_batch(db, batch)

    staging_file = STAGING_DIR / f"{batch_uid}.jsonl"
    if batch.company_id is None and staging_file.exists():
        def _stream_rows():
            with open(staging_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        yield json.loads(line)
        rows_gen = _stream_rows()
    else:
        rows_gen = iter(list(batch.parsed_rows_json or []))

    first_row = next(rows_gen, None)
    if first_row is None:
        raise ValueError("No valid rows available to confirm.")
    rows = chain([first_row], rows_gen)

    inserted = 0
    updated = 0
    snapshot: dict[str, Any] = {"dataset_type": batch.dataset_type, "created_ids": [], "previous_rows": []}

    dtype = batch.dataset_type
    if dtype in ("job_descriptions", "market_evidence"):
        from sqlalchemy.dialects.postgresql import insert as pg_insert
        source_name = (first_row.get("source_name") or f"Admin Import {batch.batch_uid}").strip()
        sources_cache: dict[str, MarketSource] = {
            s.name: s for s in db.execute(select(MarketSource)).scalars().all()
        }

        def _get_or_create_source(company_name: str) -> MarketSource:
            name_clean = (company_name or f"Admin Import {batch.batch_uid}").strip()[:255]
            if not name_clean:
                name_clean = f"Admin Import {batch.batch_uid}"
            if name_clean not in sources_cache:
                stmt = (
                    pg_insert(MarketSource)
                    .values(name=name_clean, source_type="csv_upload", license_note=f"Batch {batch.batch_uid}")
                    .on_conflict_do_update(
                        index_elements=[MarketSource.name],
                        set_={"name": name_clean},
                    )
                    .returning(MarketSource)
                )
                s = db.execute(stmt).scalar_one()
                sources_cache[name_clean] = s
            return sources_cache[name_clean]

        from app.services.skill_taxonomy_matcher import upsert_skill_candidates_from_postings

        uploader = db.get(User, batch.uploaded_by_user_id) if batch.uploaded_by_user_id else None
        candidate_company_id = (
            uploader.company_id if uploader and uploader.role not in ("platform_admin", "super_admin") else None
        )

        def _stage_posting_terms(postings: list[dict[str, Any]]) -> None:
            stats = upsert_skill_candidates_from_postings(
                db,
                postings=postings,
                company_id=candidate_company_id,
                source_name=source_name,
                batch_uid=batch.batch_uid,
                growth_run_uid=batch.batch_uid,
            )
            discovery = snapshot.setdefault("candidate_discovery", {"growth_run_uid": batch.batch_uid})
            for key in ("staged_candidates", "updated_candidates", "matched_library_skills"):
                discovery[key] = discovery.get(key, 0) + stats[key]

        if batch.overwrite_existing:
            CHUNK_SIZE = 1000
            chunk: list[dict[str, Any]] = []

            def _process_overwrite_chunk(c: list[dict[str, Any]]) -> None:
                nonlocal inserted, updated
                c_ext_ids = [str(x["external_posting_id"]).strip()[:255] for x in c]
                existing_objs = {
                    p.external_posting_id: p
                    for p in db.execute(
                        select(MarketJobPosting).where(MarketJobPosting.external_posting_id.in_(c_ext_ids))
                    ).scalars().all()
                }
                to_insert_chunk: list[tuple[MarketJobPosting, list[str]]] = []
                accepted = {}
                for item in c:
                    raw_skills = item.get("skills") or ""
                    sep = ";" if ";" in raw_skills else ("|" if "|" in raw_skills else ",")
                    skills_list = [skill.strip() for skill in raw_skills.split(sep) if skill.strip()]
                    ext_id = str(item["external_posting_id"]).strip()[:255]
                    existing = existing_objs.get(ext_id)
                    comp_name = str(item.get("company") or item.get("source_name") or "").strip()
                    src = _get_or_create_source(comp_name)
                    accepted[ext_id] = dict(item, skills=skills_list)
                    if existing is not None:
                        if len(snapshot["previous_rows"]) < 200:
                            snapshot["previous_rows"].append(
                                {"id": existing.id, "raw_title": existing.raw_title}
                            )
                        existing.jd_text = (item.get("jd_text") or existing.jd_text)
                        existing.raw_title = (item.get("raw_title") or existing.raw_title)
                        existing.source_id = src.id
                        updated += 1
                    else:
                        p_date = date.fromisoformat(item["posted_date"]) if isinstance(item["posted_date"], str) else item["posted_date"]
                        canonical_role = str(item["canonical_role"]).strip()[:512]
                        industry = str(item["industry"]).strip()[:512]
                        geography = str(item.get("geography") or "Global").strip()[:1024]
                        raw_title = str(item.get("raw_title") or canonical_role).strip()[:1024]
                        posting = MarketJobPosting(
                            source_id=src.id,
                            external_posting_id=ext_id,
                            dedup_hash=_build_dedup_hash(src.name, ext_id, canonical_role, industry, geography, p_date),
                            canonical_role=canonical_role,
                            domain=item.get("domain") or None,
                            industry=industry,
                            geography=geography,
                            posted_date=p_date,
                            raw_title=raw_title,
                            source_url=item.get("source_url") or None,
                            jd_text=item.get("jd_text") or None,
                        )
                        db.add(posting)
                        existing_objs[ext_id] = posting
                        to_insert_chunk.append((posting, skills_list))
                if to_insert_chunk:
                    db.flush()
                    for posting, s_list in to_insert_chunk:
                        snapshot["created_ids"].append(posting.id)
                        seen_skills: set[str] = set()
                        for sk_raw in s_list:
                            sk_norm = normalize_skill_name(sk_raw)[:255]
                            if sk_norm and sk_norm not in seen_skills:
                                seen_skills.add(sk_norm)
                                db.add(MarketPostingSkill(posting_id=posting.id, skill_name_normalized=sk_norm))
                        inserted += 1
                db.flush()
                _stage_posting_terms(list(accepted.values()))

            for r in rows:
                chunk.append(r)
                if len(chunk) >= CHUNK_SIZE:
                    _process_overwrite_chunk(chunk)
                    chunk = []
            if chunk:
                _process_overwrite_chunk(chunk)
        else:
            chunk = []
            CHUNK_SIZE = 2000
            for r in rows:
                raw_skills = r.get("skills") or ""
                sep = ";" if ";" in raw_skills else ("|" if "|" in raw_skills else ",")
                item_payload = {
                    "external_posting_id": r["external_posting_id"],
                    "canonical_role": r["canonical_role"],
                    "domain": r.get("domain") or None,
                    "industry": r["industry"],
                    "geography": r.get("geography") or "Global",
                    "posted_date": r["posted_date"],
                    "raw_title": r.get("raw_title") or r["canonical_role"],
                    "source_url": r.get("source_url") or None,
                    "jd_text": r.get("jd_text") or None,
                    "company": r.get("company") or r.get("source_name") or source_name,
                    "skills": [s.strip() for s in raw_skills.split(sep) if s.strip()],
                }
                chunk.append(item_payload)
                if len(chunk) >= CHUNK_SIZE:
                    res = ingest_market_postings(
                        db,
                        source_name=source_name,
                        source_type="csv_upload",
                        license_note=f"Batch {batch.batch_uid}",
                        postings=chunk,
                        commit=False,
                        on_insert=_stage_posting_terms,
                    )
                    inserted += res["inserted"]
                    snapshot["created_ids"].extend(res["inserted_ids"])
                    chunk = []
            if chunk:
                res = ingest_market_postings(
                    db,
                    source_name=source_name,
                    source_type="csv_upload",
                    license_note=f"Batch {batch.batch_uid}",
                    postings=chunk,
                    commit=False,
                    on_insert=_stage_posting_terms,
                )
                inserted += res["inserted"]
                snapshot["created_ids"].extend(res["inserted_ids"])
    elif dtype == "domains":
        for r in rows:
            slug = _slugify(r["domain_name"])
            existing = db.execute(select(TaxonomyDomain).where(TaxonomyDomain.slug == slug)).scalar_one_or_none()
            if existing:
                snapshot["previous_rows"].append({"id": existing.id, "description": existing.description})
                existing.description = r.get("description") or existing.description
                updated += 1
            else:
                dom = TaxonomyDomain(name=r["domain_name"], slug=slug, description=r.get("description") or None, is_custom=True)
                db.add(dom)
                db.flush()
                snapshot["created_ids"].append(dom.id)
                inserted += 1
    elif dtype == "job_roles":
        for r in rows:
            dom = db.execute(select(TaxonomyDomain).where(func.lower(TaxonomyDomain.name) == r["domain"].lower())).scalar_one_or_none()
            if dom is None:
                dom = TaxonomyDomain(name=r["domain"], slug=_slugify(r["domain"]), is_custom=True)
                db.add(dom)
                db.flush()
            slug = _slugify(f"{dom.slug}-{r['role_name']}")[:250]
            existing = db.execute(select(TaxonomyRole).where(TaxonomyRole.slug == slug)).scalar_one_or_none()
            if existing:
                snapshot["previous_rows"].append({"id": existing.id, "default_industry": existing.default_industry})
                existing.default_industry = r.get("default_industry") or existing.default_industry
                updated += 1
            else:
                role = TaxonomyRole(
                    domain_id=dom.id,
                    name=r["role_name"],
                    slug=slug,
                    default_industry=r.get("default_industry") or "Information Technology Services",
                    description=r.get("description") or None,
                    is_custom=True,
                )
                db.add(role)
                db.flush()
                snapshot["created_ids"].append(role.id)
                inserted += 1
    elif dtype == "tech_stacks":
        for r in rows:
            role = db.execute(select(TaxonomyRole).where(func.lower(TaxonomyRole.name) == r["role_name"].lower())).scalar_one_or_none()
            if role is None:
                continue
            slug = _slugify(f"{role.slug}-{r['stack_name']}")[:250]
            raw_sk = r.get("skills") or ""
            sep = "|" if "|" in raw_sk else (";" if ";" in raw_sk else ",")
            sk_list = [
                {
                    "skill_name": s.strip(),
                    "skill_category": "Technical & Domain",
                    "skill_group": "Tool",
                    "requirement_type": "Mandatory",
                    "base_proficiency": 3,
                }
                for s in raw_sk.split(sep)
                if s.strip()
            ]
            existing = db.execute(select(TaxonomyTechStack).where(TaxonomyTechStack.slug == slug)).scalar_one_or_none()
            if existing:
                snapshot["previous_rows"].append({"id": existing.id, "skills_json": existing.skills_json})
                existing.skills_json = sk_list
                updated += 1
            else:
                stk = TaxonomyTechStack(role_id=role.id, name=r["stack_name"], slug=slug, skills_json=sk_list, is_custom=True)
                db.add(stk)
                db.flush()
                snapshot["created_ids"].append(stk.id)
                inserted += 1
    elif dtype == "skills":
        for r in rows:
            sid = r["skill_id"].strip().upper()
            raw_cat = r.get("skill_category") or ""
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
            elif "aptitude" in cat_lower:
                cat_slug = "aptitude"
            elif "communication" in cat_lower:
                cat_slug = "communication"
            elif "foundational" in cat_lower:
                cat_slug = "common_foundational"

            existing = db.get(Skill, sid)
            if existing:
                if normalize_skill_name(existing.name).casefold()!=normalize_skill_name(r["skill_name"]).casefold():
                    raise ValueError("Skill ID conflicts with a different canonical skill")
                snapshot["previous_rows"].append(
                    {"id": existing.id, "name": existing.name, "category": existing.category, "category_slug": existing.category_slug, "definition": existing.definition}
                )
                existing.name = r["skill_name"]
                existing.category = raw_cat
                if cat_slug:
                    existing.category_slug = cat_slug
                if r.get("definition"):
                    existing.definition = r["definition"]
                updated += 1
            else:
                sk = Skill(
                    id=sid,
                    name=r["skill_name"],
                    category=raw_cat,
                    category_slug=cat_slug,
                    definition=r.get("definition") or r["skill_name"],
                    skill_type=r.get("skill_type") or "Technical",
                )
                db.add(sk)
                snapshot["created_ids"].append(sid)
                inserted += 1
    elif dtype in ("short_forms", "skill_synonyms"):
        mtype = "short_form" if dtype == "short_forms" else "synonym"
        src_col = "short_form" if dtype == "short_forms" else "alias"
        tgt_col = "full_form" if dtype == "short_forms" else "canonical_skill"
        for r in rows:
            src_val = r[src_col].strip()
            existing = db.execute(
                select(MasterTermMapping).where(
                    MasterTermMapping.mapping_type == mtype,
                    func.lower(MasterTermMapping.source_term) == src_val.lower(),
                )
            ).scalar_one_or_none()
            if existing:
                snapshot["previous_rows"].append({"id": existing.id, "target_term": existing.target_term})
                existing.target_term = r[tgt_col].strip()
                existing.category = r.get("category") or existing.category
                existing.updated_by_email = batch.uploaded_by_email
                updated += 1
            else:
                mp = MasterTermMapping(
                    mapping_type=mtype,
                    source_term=src_val,
                    target_term=r[tgt_col].strip(),
                    category=r.get("category") or None,
                    updated_by_email=batch.uploaded_by_email,
                )
                db.add(mp)
                db.flush()
                snapshot["created_ids"].append(mp.id)
                inserted += 1
    elif dtype == "role_skill_mappings":
        from app.models import DataChangeHistory
        snapshot["created_proposal_ids"]=[]
        if batch.company_id:
            # Acquire role locks in a consistent order across overlapping imports.
            rows = sorted(rows, key=lambda row: (row["role_id"], row["skill_id"]))
        for row in rows:
            draft = None
            reason = f"Mapping import {batch.batch_uid}; authorised review required before publication"
            if batch.company_id:
                pixel_id, mapping, proposed, duplicate = _scoped_mapping_row(
                    db, batch.company_id, row, batch.overwrite_existing, lock=True,
                )
                if duplicate or (_mapping_snapshot(mapping) if mapping else None) != row["_before"]:
                    raise ValueError("Mapping changed after preview; preview again.")
                if not mapping:
                    draft = MappingDraft(
                        id=uuid.uuid4().hex, pixel_id=pixel_id, company_id=batch.company_id,
                        role_id=row["role_id"], skill_id=row["skill_id"], authored_by=batch.uploaded_by_user_id,
                        reason=reason, **proposed,
                    )
                    db.add(draft)
                    db.add(DataChangeHistory(entity_table="mapping_drafts", entity_id=draft.id,
                        change_type="create", actor_user_id=batch.uploaded_by_user_id, after_json=proposed, reason=reason))
            else:
                mapping=db.scalar(select(RoleSkillMapping).where(RoleSkillMapping.role_id==row["role_id"].strip(),RoleSkillMapping.skill_id==row["skill_id"].strip()))
                if not mapping or mapping.lifecycle_status!="Active":raise ValueError("Mapping changed after preview; preview again")
                proposed={"required_level":int(row["required_proficiency"]),"requirement_type":row["requirement_type"],"importance":row["importance"]}
            proposal_id="MC"+uuid.uuid4().hex[:26]
            proposal=MappingChangeProposal(id=proposal_id,company_id=batch.company_id or mapping.company_id,
                pixel_id=mapping.pixel_id if mapping else None, draft=draft, requested_by=batch.uploaded_by_user_id,
                status="In Review",before_json=_mapping_snapshot(mapping) if mapping else {},proposed_json=proposed,reason=reason)
            db.add(proposal)
            db.add(DataChangeHistory(entity_table="mapping_change_proposals",entity_id=proposal_id,change_type="create",actor_user_id=batch.uploaded_by_user_id,after_json=proposed,reason=f"Imported review proposal from {batch.batch_uid}"))
            snapshot["created_proposal_ids"].append(proposal_id)

    batch.status = "COMMITTED"
    batch.inserted_count = inserted
    batch.updated_count = updated
    batch.rollback_snapshot_json = snapshot
    batch.committed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(batch)

    market_summary = None if batch.company_id else get_market_dataset_summary(db)
    return {
        "batch": _batch_to_dict(batch, include_preview=False),
        "market_summary": market_summary,
    }


def rollback_data_import(db: Session, batch_uid: str) -> dict[str, Any]:
    batch = db.execute(
        select(DataImportBatch).where(DataImportBatch.batch_uid == batch_uid).with_for_update()
    ).scalar_one_or_none()
    if batch is None:
        raise ValueError("Import batch not found.")
    if batch.status != "COMMITTED":
        raise ValueError("Only COMMITTED batches can be rolled back.")

    from app.services.company_framework_import import DATASET

    if batch.dataset_type == DATASET:
        raise ValueError("Review the company framework proposal to request changes.")

    snap = batch.rollback_snapshot_json or {}
    dtype = snap.get("dataset_type") or batch.dataset_type
    created_ids = snap.get("created_ids") or []
    prev_rows = snap.get("previous_rows") or []

    if dtype in ("job_descriptions", "market_evidence") and created_ids:
        db.query(MarketPostingSkill).filter(MarketPostingSkill.posting_id.in_(created_ids)).delete(synchronize_session=False)
        db.query(MarketJobPosting).filter(MarketJobPosting.id.in_(created_ids)).delete(synchronize_session=False)
    elif dtype == "domains" and created_ids:
        db.query(TaxonomyDomain).filter(TaxonomyDomain.id.in_(created_ids)).delete(synchronize_session=False)
    elif dtype == "job_roles" and created_ids:
        db.query(TaxonomyRole).filter(TaxonomyRole.id.in_(created_ids)).delete(synchronize_session=False)
    elif dtype == "tech_stacks" and created_ids:
        db.query(TaxonomyTechStack).filter(TaxonomyTechStack.id.in_(created_ids)).delete(synchronize_session=False)
    elif dtype == "skills" and created_ids:
        db.query(Skill).filter(Skill.id.in_(created_ids)).delete(synchronize_session=False)
    elif dtype in ("short_forms", "skill_synonyms") and created_ids:
        db.query(MasterTermMapping).filter(MasterTermMapping.id.in_(created_ids)).delete(synchronize_session=False)
    elif dtype == "role_skill_mappings":
        from app.models import MappingChangeProposal
        proposals=list(db.scalars(select(MappingChangeProposal).where(
            MappingChangeProposal.id.in_(snap.get("created_proposal_ids", [])),
        ).order_by(MappingChangeProposal.id).with_for_update()))
        if created_ids or prev_rows:raise ValueError("Legacy mapping rollback requires an authorised governance review")
        if any(p is None or p.status!="In Review" for p in proposals):raise ValueError("A mapping proposal was already reviewed; rollback cannot alter published requirements")
        for proposal in proposals:
            proposal.status="Withdrawn";proposal.review_reason=f"Import rollback {batch.batch_uid}"
            if proposal.draft:
                proposal.draft.status = "Withdrawn"


    for prev in prev_rows:
        if dtype == "skills":
            sk = db.get(Skill, prev["id"])
            if sk:
                sk.name = prev["name"]
                sk.category = prev["category"]
                sk.category_slug = prev.get("category_slug")
                sk.definition = prev["definition"]
        elif dtype in ("short_forms", "skill_synonyms"):
            mp = db.get(MasterTermMapping, prev["id"])
            if mp:
                mp.target_term = prev["target_term"]

    batch.status = "ROLLED_BACK"
    batch.rolled_back_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(batch)
    return _batch_to_dict(batch, include_preview=False)


def export_batch_errors_csv(db: Session, batch_uid: str) -> bytes:
    batch = db.execute(
        select(DataImportBatch).where(DataImportBatch.batch_uid == batch_uid)
    ).scalar_one_or_none()
    if batch is None:
        raise ValueError("Import batch not found.")
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=["row_number", "error", "raw_data"])
    writer.writeheader()
    for err in batch.errors_json or []:
        writer.writerow(
            {
                "row_number": err.get("row_number", ""),
                "error": err.get("error", ""),
                "raw_data": str(err.get("raw", "")),
            }
        )
    return buf.getvalue().encode("utf-8")


def list_import_history(db: Session, limit: int = 30, company_id: str | None = None) -> list[dict[str, Any]]:
    query = select(DataImportBatch)
    if company_id is not None:
        query = query.where(DataImportBatch.company_id == company_id)
    batches = (
        db.execute(query.order_by(DataImportBatch.created_at.desc()).limit(limit))
        .scalars()
        .all()
    )
    return [_batch_to_dict(b, include_preview=False) for b in batches]


def _batch_to_dict(batch: DataImportBatch, *, include_preview: bool) -> dict[str, Any]:
    out: dict[str, Any] = {
        "batch_uid": batch.batch_uid,
        "dataset_type": batch.dataset_type,
        "company_id": batch.company_id,
        "filename": batch.filename,
        "file_format": batch.file_format,
        "overwrite_existing": batch.overwrite_existing,
        "uploaded_by_email": batch.uploaded_by_email,
        "status": batch.status,
        "total_rows": batch.total_rows,
        "valid_rows": batch.valid_rows,
        "duplicate_rows": batch.duplicate_rows,
        "error_rows": batch.error_rows,
        "review_proposals_created": len((batch.rollback_snapshot_json or {}).get("created_proposal_ids",[])),
        "proposal_ids": (batch.rollback_snapshot_json or {}).get("created_proposal_ids", []),
        "inserted_count": batch.inserted_count,
        "updated_count": batch.updated_count,
        "errors": (batch.errors_json or [])[:25],
        "created_at": batch.created_at.isoformat() if batch.created_at else None,
        "committed_at": batch.committed_at.isoformat() if batch.committed_at else None,
        "rolled_back_at": batch.rolled_back_at.isoformat() if batch.rolled_back_at else None,
    }
    if include_preview:
        out["preview_rows"] = (batch.parsed_rows_json or [])[:25]
    return out

