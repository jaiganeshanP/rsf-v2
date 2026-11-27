"""Scoped skill import: preview is metadata only; confirmation is atomic."""
import csv
import io
from itertools import islice
from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy import select
from app.auth import get_scoped_company_id
from app.models import DataImportBatch, Skill, SkillLibraryMetadata, RoleSkillMapping, EmployeeSkillAssessment, DataChangeHistory
from app.services.validator import normalize_skill_name


def _batch(db, uid, user):
    batch=db.scalar(select(DataImportBatch).where(DataImportBatch.batch_uid==uid).with_for_update())
    if not batch or batch.dataset_type!='skill_library': raise HTTPException(404,'Skill import not found')
    if user.role not in ('super_admin','platform_admin') and batch.uploaded_by_user_id!=user.id:
        raise HTTPException(404,'Skill import not found')
    return batch


def preview(db, user, content, filename):
    from app.routers.skills import SkillInput, duplicate_matches, possible_duplicate_key, records
    from app.services.smart_import_classifier import normalize_header
    if len(content)>5_000_000: raise HTTPException(400,'File must be at most 5 MB')
    try:
        column_aliases = {
            "skill_name": "name",
            "skill_definition": "definition",
            "skill_category": "category",
            "skill_id": "external_id",
            "id": "external_id",
        }
        if filename.lower().endswith('.xlsx'):
            from openpyxl import load_workbook
            workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
            try:
                values = iter(workbook.active.values)
                raw_headers = next(values, ())
                raw_rows = list(islice(values, 501))
            finally:
                workbook.close()
        elif filename.lower().endswith('.csv'):
            values = csv.reader(io.StringIO(content.decode('utf-8-sig')))
            raw_headers = next(values, ())
            raw_rows = list(islice(values, 501))
        else: raise ValueError('Use CSV or Excel (.xlsx)')
        headers = [normalize_header(str(value or "")) for value in raw_headers]
        headers = [column_aliases.get(header, header) for header in headers]
        required = {"name", "definition", "category"}
        missing = required.difference(headers)
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
        populated_headers = [header for header in headers if header]
        if len(populated_headers) != len(set(populated_headers)):
            raise ValueError("Duplicate column names after header normalization")
        rows = [dict(zip(headers, row)) for row in raw_rows]
        if not rows or len(rows)>500: raise ValueError('Import between 1 and 500 rows')
    except Exception as exc: raise HTTPException(400,f'Cannot parse skills: {exc}') from exc
    company = get_scoped_company_id(user)
    existing = [row for row in records(db, user) if row["company_id"] is None or row["company_id"] == company]
    staged=[]; errors=[]; duplicates=[]; seen={};external_seen={}
    for number,row in enumerate(rows,2):
        try:
            payload=SkillInput(name=row.get('name') or row.get('skill_name') or '',definition=row.get('definition') or '',category=row.get('category') or row.get('skill_category') or '',skill_type=row.get('skill_type') or 'Technical',aliases=[a.strip() for a in str(row.get('aliases') or '').split(';') if a.strip()],distinct_reason=str(row.get('distinct_reason') or ''),external_id=str(row.get('external_id') or row.get('skill_id') or row.get('id') or '').strip() or None)
            key=normalize_skill_name(payload.name).casefold()
            same_id=next((s for s in existing if payload.external_id and (s['id']==payload.external_id or s.get('external_id')==payload.external_id)),None)
            matches=[s for s in existing if key in {normalize_skill_name(n).casefold() for n in [s['name'],*s['aliases']]}]
            if same_id and same_id not in matches: raise ValueError('ID conflict: supplied ID belongs to a different canonical skill')
            if payload.external_id and payload.external_id in external_seen and external_seen[payload.external_id]!=key:
                raise ValueError('External ID is used for different skills in this file')
            if payload.external_id: external_seen[payload.external_id]=key
            if matches or key in seen:
                duplicates.append({'row_number':number,'name':payload.name,'canonical_skill_id':matches[0]['id'] if matches else None,'action':'use_existing','status':matches[0]['status'] if matches else 'duplicate in file'})
                continue
            possible = [r["name"] for r in duplicate_matches(payload.name, existing, company) if r["match_type"] == "possible"]
            possible.extend(name for previous, name in seen.items() if possible_duplicate_key(previous) == possible_duplicate_key(key))
            if possible and not payload.distinct_reason.strip():
                raise ValueError(f"Possible duplicate of {', '.join(possible)}; supply a distinct_reason or reuse the existing skill")
            seen[key]=payload.name;staged.append(payload.model_dump(mode='json'))
        except Exception as exc:
            errors.append({'row_number':number,'error':str(exc)})
    batch=DataImportBatch(batch_uid='SKIMP-'+uuid4().hex[:16].upper(),dataset_type='skill_library',filename=filename,file_format='xlsx' if filename.lower().endswith('.xlsx') else 'csv',overwrite_existing=False,uploaded_by_user_id=user.id,uploaded_by_email=user.email,status='PREVIEW',total_rows=len(rows),valid_rows=len(staged),duplicate_rows=len(duplicates),error_rows=len(errors),parsed_rows_json=staged,errors_json=errors,rollback_snapshot_json={'duplicates':duplicates,'company_id':user.company_id})
    db.add(batch);db.commit()
    return {'batch_uid':batch.batch_uid,'dataset_type':'skill_library','filename':filename,'file_format':batch.file_format,'overwrite_existing':False,'status':'PREVIEW','total_rows':len(rows),'valid_rows':len(staged),'duplicate_rows':len(duplicates),'error_rows':len(errors),'inserts':len(staged),'updates':0,'conflicts':len(errors),'duplicates':duplicates,'errors':errors,'preview_rows':staged[:100],'message':'No skills saved. Confirm to insert validated new skills; duplicates reuse existing records.'}


def confirm(db,user,uid):
    from app.routers.skills import SkillInput, save
    batch=_batch(db,uid,user)
    if batch.status!='PREVIEW': raise HTTPException(409,'This import is no longer awaiting confirmation')
    if batch.error_rows: raise HTTPException(409,'Resolve all import errors before confirming')
    if (batch.rollback_snapshot_json or {}).get('company_id')!=user.company_id and user.role not in ('platform_admin','super_admin'):
        raise HTTPException(403,'Organisation changed since preview')
    try:
        ids=[save(SkillInput(**r),db,user,commit=False)['id'] for r in batch.parsed_rows_json]
        from datetime import datetime,timezone
        batch.status='CONFIRMED';batch.committed_at=datetime.now(timezone.utc);batch.inserted_count=len(ids);batch.rollback_snapshot_json={**(batch.rollback_snapshot_json or {}),'created_ids':ids}
        db.commit()
    except Exception:
        db.rollback();raise
    return {'status':'CONFIRMED','imported':len(ids),'ids':ids,'duplicate_rows':batch.duplicate_rows}


def rollback(db,user,uid):
    batch=_batch(db,uid,user)
    if batch.status!='CONFIRMED':raise HTTPException(409,'Only confirmed imports can be rolled back')
    ids=(batch.rollback_snapshot_json or {}).get('created_ids',[])
    for sid in ids:
        if db.scalar(select(RoleSkillMapping.pixel_id).where(RoleSkillMapping.skill_id==sid).limit(1)) or db.scalar(select(EmployeeSkillAssessment.id).where(EmployeeSkillAssessment.skill_id==sid).limit(1)):
            raise HTTPException(409,'An imported skill is now referenced; rollback is blocked to preserve history')
        meta=db.get(SkillLibraryMetadata,sid)
        if meta and meta.version!=1: raise HTTPException(409,'An imported skill was edited; rollback is blocked to preserve history')
    from app.models import SkillCanonicalIdentity, SkillIdentityTerm
    from app.database import Base
    for sid in ids:
        for table in Base.metadata.tables.values():
            if table.name in ("skill_library_metadata", "skill_canonical_identities", "skill_identity_terms"):continue
            for column in table.columns:
                if any(fk.column.table.name=="skills" for fk in column.foreign_keys):
                    if db.scalar(select(column).where(column==sid).limit(1)):
                        raise HTTPException(409,"Imported skill has dependent records; rollback is blocked to preserve integrity")
        if any(m.details.get("parent_skill_id")==sid or sid in m.details.get("related_skills",[]) for m in db.scalars(select(SkillLibraryMetadata)) if m.skill_id not in ids):
            raise HTTPException(409,"Imported skill is referenced by library relationships")
    for sid in ids:
        for term in db.scalars(select(SkillIdentityTerm).where(SkillIdentityTerm.skill_id==sid)): db.delete(term)
        identity=db.get(SkillCanonicalIdentity,sid)
        if identity:db.delete(identity)
        meta=db.get(SkillLibraryMetadata,sid)
        if meta:db.delete(meta)
        db.flush()
        skill=db.get(Skill,sid)
        if skill:db.delete(skill)
        db.add(DataChangeHistory(entity_table='skills',entity_id=sid,change_type='import_rollback',actor_user_id=user.id,reason=f'Rollback {uid}'))
    from datetime import datetime,timezone
    batch.status='ROLLED_BACK';batch.rolled_back_at=datetime.now(timezone.utc);db.commit()
    return {'batch_uid':uid,'status':'ROLLED_BACK','removed':len(ids)}
