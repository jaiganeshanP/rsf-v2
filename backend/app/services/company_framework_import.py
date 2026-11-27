"""Validate and publish a company workbook through the mapping review queue."""

import io
import uuid
from collections import defaultdict
from datetime import datetime, timezone

from fastapi import HTTPException
from openpyxl import Workbook
from pydantic import ValidationError
from sqlalchemy import select

from app.importer import compute_pixel_id
from app.models import (
    Company, DataChangeHistory, DataImportBatch, Department, DepartmentProfile, JobRole,
    MappingChangeProposal, RoleAbbreviationMapping, RoleAlias, RoleResponsibility,
    RoleSkillMapping, SkillLibraryMetadata,
)

DATASET = "company_framework"
LEVEL_COLUMNS = [f"level_{level}" for level in range(1, 6)]
COLUMNS = [
    "department", "role_name", "role_id", "job_family", "career_level",
    "responsibility", "skill_name", "skill_id", "skill_category", "skill_type",
    "skill_definition", "required_proficiency", "requirement_type", "importance",
    "pixel_id", *LEVEL_COLUMNS, "assessment_criteria",
]
REQUIREMENTS = {"Mandatory", "Preferred", "Optional", "Developmental"}
IMPORTANCE = {"Critical", "High", "Medium", "Low"}


def template_bytes(fmt):
    from app.services.data_management import _serialize_rows

    sample = dict(zip(COLUMNS, [
        "Quality Operations", "Quality Systems Analyst", "", "Quality", "Intermediate",
        "Track corrective actions and verify that closure evidence is complete.",
        "Corrective Action Verification", "", "Technical Methods", "Technical",
        "Evaluate whether corrective actions address the documented cause.", "3", "Mandatory", "High", "",
        "Recognises corrective actions", "Reviews evidence with guidance",
        "Verifies closure independently", "Handles complex findings", "Defines verification standards",
        "Identify the root cause addressed; Check closure evidence against the actions",
    ], strict=True))
    if fmt == "csv":
        content, media = _serialize_rows(COLUMNS, [sample], fmt)
        return content, media, "company_framework_template.csv"
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Framework"
    sheet.append(COLUMNS)
    sheet.append([sample[column] for column in COLUMNS])
    sheet.freeze_panes = "D2"
    sheet.auto_filter.ref = sheet.dimensions
    for column in sheet.columns:
        sheet.column_dimensions[column[0].column_letter].width = 23
    guide = workbook.create_sheet("Instructions")
    guide.column_dimensions["A"].width = 32
    guide.column_dimensions["B"].width = 110
    for row in [
        ("Field", "How to fill it"),
        ("Framework sheet", "Replace the sample. Use one row per role and skill pair. Repeat role and skill details consistently."),
        ("Existing records", "Provide registered IDs or use an unambiguous name. Supply both to confirm they agree."),
        ("New role", "Leave role ID blank and supply role name, department, job family, and career level."),
        ("New skill", "Leave skill ID blank and supply name, category, type, and definition. Use the Skill Library taxonomy."),
        ("Required proficiency", "Enter an integer from 1 to 5 and a requirement type of Mandatory or Preferred."),
        ("Pixel ID", "Optional. An existing Pixel ID must belong to the selected organisation and match the role and skill."),
        ("Descriptors and assessment", "Supply all five descriptor columns together. Separate assessment criteria with semicolons."),
        ("Shared skills", "Use the existing descriptors for global skills. Company-specific metadata belongs to company-owned skills."),
        ("Responsibilities", "Enter one responsibility or put multiple responsibilities on separate lines."),
        ("Publication", "Validation and submission stage the workbook. A reviewer approves and publishes it in Organisation Mapping Review."),
    ]:
        guide.append(row)
    buffer = io.BytesIO()
    workbook.save(buffer)
    return buffer.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "company_framework_template.xlsx"


def key(value):
    return " ".join(value.split()).casefold()


def unique_match(values, label):
    if len(values) > 1:
        raise ValueError(f"Ambiguous {label}. Supply its registered ID.")
    return next(iter(values), None)


class FrameworkResolver:
    def __init__(self, db, company_id, user):
        from app.routers.skills import records, duplicate_key

        self.company_id = company_id
        self.departments = {key(item.name): item for item in db.scalars(
            select(Department).where(Department.company_id == company_id)
        )}
        self.roles = {item.id: item for item in db.scalars(select(JobRole).where(JobRole.company_id == company_id))}
        self.role_names = defaultdict(set)
        for role in self.roles.values():
            self.role_names[key(role.job_title)].add(role.id)
        self.role_aliases = defaultdict(set)
        for alias, title, canonical_id in db.execute(
            select(RoleAlias.normalized_alias, RoleAbbreviationMapping.canonical_title, RoleAlias.canonical_role_id)
            .join(RoleAbbreviationMapping, RoleAbbreviationMapping.canonical_role_id == RoleAlias.canonical_role_id)
            .where(RoleAlias.is_active.is_(True), RoleAbbreviationMapping.is_active.is_(True))
        ):
            self.role_aliases[key(alias)].update(self.role_names[key(title)])
            self.role_aliases[key(canonical_id)].update(self.role_names[key(title)])
        self.skills = {item["id"]: item for item in records(db, user) if item["company_id"] in (None, company_id)}
        self.skill_names = defaultdict(set)
        for skill in self.skills.values():
            for term in [skill["name"], *skill["aliases"], *skill["identity_terms"]]:
                self.skill_names[duplicate_key(term)].add(skill["id"])
        self.mappings = {item.pixel_id: item for item in db.scalars(
            select(RoleSkillMapping).where(RoleSkillMapping.company_id == company_id)
        )}
        self.mapping_pairs = {(item.role_id, item.skill_id): item for item in self.mappings.values()}

    def resolve(self, row, overwrite):
        from app.routers.organisation_management import snapshot
        from app.routers.skills import FORM_CONFIG, SkillInput, duplicate_key, duplicate_matches

        input_pixel = row.get("pixel_id")
        pixel_mapping = self.mappings.get(input_pixel)
        if input_pixel and not pixel_mapping:
            raise ValueError("Existing Pixel ID was not found in the selected organisation.")

        role_name = row.get("role_name", "")
        role_id = row.get("role_id") or (pixel_mapping.role_id if pixel_mapping else None)
        by_role_name = self.role_names.get(key(role_name)) or self.role_aliases.get(key(role_name), set())
        if role_id and role_id not in self.roles:
            canonical = unique_match(self.role_aliases.get(key(role_id), set()), "canonical role")
            if not canonical:
                raise ValueError("Role ID was not found in the selected organisation.")
            role_id = canonical
        if role_id and role_name and role_id not in by_role_name:
            raise ValueError("Role name and ID refer to different records.")
        role_id = role_id or unique_match(by_role_name, "role name")
        role = self.roles.get(role_id)
        department_name = row.get("department", "")
        role_data = None
        if role:
            if department_name and (department_name_key := key(department_name)) not in self.departments:
                raise ValueError("Existing role belongs to another department.")
            if department_name and self.departments[department_name_key].id != role.department_id:
                raise ValueError("Existing role belongs to another department.")
            role_name = role.job_title
        else:
            if not all(row.get(column) for column in ("role_name", "department", "job_family", "career_level")):
                raise ValueError("New roles require a name, department, job family, and career level.")
            if max(len(role_name), len(department_name), len(row["job_family"])) > 255 or len(row["career_level"]) > 64:
                raise ValueError("Role details exceed the supported field lengths.")
            role_data = {column: row[column] for column in ("role_name", "department", "job_family", "career_level")}

        skill_name = row.get("skill_name", "")
        skill_id = row.get("skill_id") or (pixel_mapping.skill_id if pixel_mapping else None)
        by_skill_name = self.skill_names.get(duplicate_key(skill_name), set())
        if skill_id and skill_id not in self.skills:
            raise ValueError("Skill ID is unavailable to the selected organisation.")
        if skill_id and skill_name and skill_id not in by_skill_name:
            raise ValueError("Skill name and ID refer to different records.")
        skill_id = skill_id or unique_match(by_skill_name, "skill name")
        skill = self.skills.get(skill_id)
        metadata = {str(level): row.get(column, "") for level, column in enumerate(LEVEL_COLUMNS, 1)}
        if any(metadata.values()) and not all(metadata.values()):
            raise ValueError("Supply all five proficiency descriptors together.")
        levels = metadata if all(metadata.values()) else {}
        criteria = row.get("assessment_criteria", "")
        skill_data = None
        if skill:
            if skill["library_archived"]:
                raise ValueError("Restore the archived skill through the Skill Library.")
            skill_name = skill["name"]
            if levels or criteria:
                changes = {}
                if levels and levels != skill.get("proficiency_levels", {}):
                    changes["proficiency_levels"] = levels
                if criteria and criteria != skill.get("assessment_criteria", ""):
                    changes["assessment_criteria"] = criteria
                if changes and skill["company_id"] is None:
                    raise ValueError("Shared skill descriptors and criteria must match the global library.")
                if changes:
                    skill_data = SkillInput.model_validate({**skill, **changes, "source": "Company framework import"}).model_dump(mode="json")
        else:
            if not all(row.get(column) for column in ("skill_name", "skill_category", "skill_type", "skill_definition")):
                raise ValueError("New skills require a name, category, type, and definition.")
            if row["skill_category"] not in FORM_CONFIG["categories"] or row["skill_type"] not in FORM_CONFIG["skill_types"]:
                raise ValueError("Use an approved Skill Library category and type.")
            if duplicate_matches(skill_name, list(self.skills.values()), self.company_id):
                raise ValueError("A similar skill requires the Skill Library distinct-skill review.")
            skill_data = SkillInput(
                name=skill_name, category=row["skill_category"], skill_type=row["skill_type"],
                definition=row["skill_definition"], proficiency_levels=levels,
                assessment_criteria=criteria, source="Company framework import",
            ).model_dump(mode="json")

        mapping = self.mapping_pairs.get((role_id, skill_id))
        if input_pixel and (not mapping or input_pixel != mapping.pixel_id):
            raise ValueError("Pixel ID does not match this role and skill.")
        if mapping and mapping.lifecycle_status != "Active":
            raise ValueError("Restore archived mappings through their lifecycle workflow.")
        try:
            proficiency = int(row.get("required_proficiency", ""))
            if not 1 <= proficiency <= 5:
                raise ValueError()
        except ValueError:
            raise ValueError("Required proficiency must be an integer from 1 to 5.") from None
        proposed = {
            "required_level": proficiency,
            "requirement_type": row.get("requirement_type") or (mapping.requirement_type if mapping else "Mandatory"),
            "importance": row.get("importance") or (mapping.importance if mapping else "Medium"),
        }
        if proposed["requirement_type"] not in REQUIREMENTS or proposed["importance"] not in IMPORTANCE:
            raise ValueError("Invalid requirement type or importance.")
        before = snapshot(mapping) if mapping else None
        changed = not mapping or any(before[field] != value for field, value in proposed.items())
        if mapping and changed and not overwrite:
            return None
        if mapping and not changed and not skill_data and not row.get("responsibility"):
            return None
        return {
            "role_name": role_name, "skill_name": skill_name, "role_id": role_id or "", "skill_id": skill_id or "",
            "pixel_id": mapping.pixel_id if mapping else "", "department": department_name,
            "required_proficiency": str(proficiency), "requirement_type": proposed["requirement_type"],
            "importance": proposed["importance"], "action": "Update framework" if mapping else "Create mapping",
            "_role": role_data, "_skill": skill_data, "_before": before,
            "_skill_version": skill["version"] if skill and skill_data else None,
            "_responsibilities": list(dict.fromkeys(line.strip() for line in row.get("responsibility", "").splitlines() if line.strip())),
            "_raw": row,
        }


def validate_rows(db, company_id, user, raw_rows, overwrite):
    from app.routers.skills import duplicate_key

    resolver = FrameworkResolver(db, company_id, user)
    ready, errors = [], []
    duplicate_count = 0
    seen, role_details, skill_details = {}, {}, {}
    for index, raw in enumerate(raw_rows, 2):
        try:
            row = resolver.resolve(raw, overwrite)
            if row is None:
                duplicate_count += 1
                continue
            role_key = row["role_id"] or key(row["role_name"])
            skill_key = row["skill_id"] or duplicate_key(row["skill_name"])
            pair = (role_key, skill_key)
            if role_key in role_details and role_details[role_key] != row["_role"]:
                raise ValueError("Conflicting details for the same new role.")
            if skill_key in skill_details and skill_details[skill_key] != row["_skill"]:
                raise ValueError("Conflicting details for the same skill. Repeat skill details consistently.")
            if pair in seen:
                if {field: val for field, val in row.items() if field != "_raw"} != seen[pair]:
                    raise ValueError("Conflicting duplicate role and skill row.")
                duplicate_count += 1
                continue
            seen[pair] = {field: val for field, val in row.items() if field != "_raw"}
            role_details[role_key] = row["_role"]
            skill_details[skill_key] = row["_skill"]
            ready.append(row)
        except (ValueError, ValidationError) as exc:
            errors.append({"row_number": index, "error": str(exc), "raw": raw})
    return ready, errors, duplicate_count


def create_batch(db, company_id, user, filename, fmt, raw_rows, overwrite):
    from app.services.data_management import _batch_to_dict

    ready, errors, duplicates = validate_rows(db, company_id, user, raw_rows, overwrite)
    batch = DataImportBatch(
        batch_uid=f"IMP-{uuid.uuid4().hex[:10].upper()}", dataset_type=DATASET, company_id=company_id,
        filename=filename, file_format=fmt, overwrite_existing=overwrite, uploaded_by_user_id=user.id,
        uploaded_by_email=user.email, status="PREVIEW", total_rows=len(raw_rows),
        valid_rows=len(ready), duplicate_rows=duplicates, error_rows=len(errors),
        parsed_rows_json=ready, errors_json=errors,
    )
    db.add(batch)
    db.commit()
    return _batch_to_dict(batch, include_preview=True)


def submit_batch(db, batch):
    from app.services.data_management import _batch_to_dict

    if batch.error_rows:
        raise ValueError("Resolve validation errors before submitting the company framework.")
    if not batch.valid_rows:
        raise ValueError("No framework changes are ready for review.")
    if not batch.company_id or not batch.uploaded_by_user_id:
        raise ValueError("Framework import has no valid company or uploader.")
    proposal_id = "MC" + uuid.uuid4().hex[:26]
    reason = f"Company framework import {batch.batch_uid}"
    new_roles = {key(row["role_name"]) for row in batch.parsed_rows_json if row["_role"]}
    new_skills = {key(row["skill_name"]) for row in batch.parsed_rows_json if not row["skill_id"]}
    summary = {"rows": batch.valid_rows, "new_roles": len(new_roles), "new_skills": len(new_skills)}
    db.add(MappingChangeProposal(
        id=proposal_id, company_id=batch.company_id, import_batch=batch,
        requested_by=batch.uploaded_by_user_id, status="In Review", before_json={}, proposed_json=summary, reason=reason,
    ))
    db.add(DataChangeHistory(
        entity_table="mapping_change_proposals", entity_id=proposal_id, change_type="create",
        actor_user_id=batch.uploaded_by_user_id, after_json=summary, reason=reason,
    ))
    batch.status = "COMMITTED"
    batch.committed_at = datetime.now(timezone.utc)
    batch.rollback_snapshot_json = {"created_proposal_ids": [proposal_id]}
    db.commit()
    return {"batch": _batch_to_dict(batch, include_preview=False), "market_summary": None}


def publish_batch(db, user, batch, reason):
    from app.routers.organisation_management import audit, create_published_mapping, snapshot
    from app.routers.skills import SkillInput, duplicate_key, save

    company = db.scalar(select(Company).where(Company.id == batch.company_id).with_for_update())
    if not company or batch.status != "COMMITTED":
        raise HTTPException(409, "The company framework batch is unavailable.")
    stored = batch.parsed_rows_json
    rows, errors, duplicates = validate_rows(db, company.id, user, [row["_raw"] for row in stored], batch.overwrite_existing)
    if errors or duplicates or rows != stored:
        raise HTTPException(409, "Company framework records changed since validation. Upload the workbook again.")

    departments = {key(item.name): item for item in db.scalars(select(Department).where(Department.company_id == company.id))}
    roles, skills = {}, {}
    inserted = updated = 0
    for row in rows:
        role_key = row["role_id"] or key(row["role_name"])
        role = roles.get(role_key)
        if role is None:
            role = db.get(JobRole, row["role_id"], with_for_update=True) if row["role_id"] else None
            if role is None:
                role_data = row["_role"]
                department_key = key(role_data["department"])
                department = departments.get(department_key)
                if not department:
                    department = Department(id="D" + uuid.uuid4().hex[:24], company_id=company.id, name=role_data["department"])
                    db.add(department)
                    db.flush()
                    db.add(DepartmentProfile(department_id=department.id))
                    audit(db, user, "departments", department.id, None, {"name": department.name}, reason)
                    departments[department_key] = department
                role = JobRole(
                    id="R" + uuid.uuid4().hex[:24], company_id=company.id, department_id=department.id,
                    job_title=role_data["role_name"], job_family=role_data["job_family"],
                    career_level=role_data["career_level"], industry=company.industry,
                )
                db.add(role)
                db.flush()
                audit(db, user, "job_roles", role.id, None, {"job_title": role.job_title, "department_id": department.id}, reason)
            roles[role_key] = role

        skill_key = row["skill_id"] or duplicate_key(row["skill_name"])
        skill_id = skills.get(skill_key)
        if not skill_id:
            skill_id = row["skill_id"]
            if row["_skill"]:
                skill_input = SkillInput.model_validate(row["_skill"])
                target_company = company.id if user.role in ("super_admin", "platform_admin") and not skill_id else None
                saved = save(
                    skill_input, db, user, skill_id=skill_id or None, commit=False,
                    target_company_id=target_company, expected_version=row["_skill_version"],
                )
                skill_id = saved["id"]
            skills[skill_key] = skill_id

        proposed = {"required_level": int(row["required_proficiency"]),
                    "requirement_type": row["requirement_type"], "importance": row["importance"]}
        if row["pixel_id"]:
            mapping = db.get(RoleSkillMapping, row["pixel_id"], with_for_update=True)
            if not mapping or snapshot(mapping) != row["_before"] or mapping.company_id != company.id:
                raise HTTPException(409, "A mapping changed during review. Upload the workbook again.")
            if any(getattr(mapping, field) != value for field, value in proposed.items()):
                before = snapshot(mapping)
                for field, value in proposed.items():
                    setattr(mapping, field, value)
                mapping.version_id += 1
                audit(db, user, "role_skill_mappings", mapping.pixel_id, before, snapshot(mapping), reason)
                updated += 1
        else:
            pixel_id = compute_pixel_id(role.id, skill_id)
            create_published_mapping(db, user, role, skill_id, pixel_id, proposed, reason)
            inserted += 1

        for task in row["_responsibilities"]:
            uid = "RESP-" + uuid.uuid5(uuid.NAMESPACE_URL, f"{company.id}/{role.id}/{key(task)}").hex
            if db.scalar(select(RoleResponsibility.id).where(RoleResponsibility.responsibility_uid == uid)) is None:
                db.add(RoleResponsibility(
                    responsibility_uid=uid, role_id=role.id, company_id=company.id,
                    task_statement=task, source=DATASET,
                ))
                audit(db, user, "role_responsibilities", uid, None, {"role_id": role.id, "task_statement": task}, reason)
                db.flush()

    batch.inserted_count = inserted
    batch.updated_count = updated
