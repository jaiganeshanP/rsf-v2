from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Response, UploadFile, status
from starlette.concurrency import run_in_threadpool
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import require_permission
from app.config import get_settings
from app.database import get_db
from app.models import User, DataImportBatch
from app.services.data_management import (
    confirm_data_import,
    export_batch_errors_csv,
    export_dataset_bytes,
    generate_template_bytes,
    get_dataset_records,
    list_import_history,
    list_supported_datasets,
    preview_data_import,
    rollback_data_import,
)

settings = get_settings()
router = APIRouter(
    prefix=f"{settings.api_v1_prefix}/data-management",
    tags=["data-management"],
)


def _platform(user):
    return user.role in ("platform_admin", "super_admin")


def _owned_batch(db, uid, user):
    from sqlalchemy import select
    batch=db.scalar(select(DataImportBatch).where(DataImportBatch.batch_uid==uid))
    if not batch or (not _platform(user) and batch.uploaded_by_user_id!=user.id):
        raise HTTPException(404, "Import batch not found")
    return batch


@router.get("/datasets")
def api_list_datasets(
    current_user: User = Depends(require_permission("data_mgmt:read")),
    db: Session = Depends(get_db),
):
    _ = current_user
    datasets=list_supported_datasets(db)
    if not _platform(current_user):datasets=[d for d in datasets if d["dataset_type"]=="skills"]
    return {"datasets": datasets}


@router.get("/records/{dataset_type}")
def api_get_dataset_records(
    dataset_type: str,
    search: str = Query(default=""),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(require_permission("data_mgmt:read")),
    db: Session = Depends(get_db),
):
    _ = current_user
    try:
        return get_dataset_records(db, dataset_type, search=search, page=page, page_size=page_size)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/templates/{dataset_type}")
def api_download_template(
    dataset_type: str,
    format: str = Query(default="csv", pattern="^(csv|xlsx)$"),
    current_user: User = Depends(require_permission("data_mgmt:read")),
):
    _ = current_user
    try:
        content, media_type, filename = generate_template_bytes(dataset_type, format)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/export/{dataset_type}")
def api_export_dataset(
    dataset_type: str,
    format: str = Query(default="csv", pattern="^(csv|xlsx)$"),
    current_user: User = Depends(require_permission("data_mgmt:read")),
    db: Session = Depends(get_db),
):
    company_id = None
    if not _platform(current_user):
        if dataset_type == "skills":
            from app.routers.skills import export_skills
            return export_skills(format=format,user=current_user,db=db)
        if dataset_type != "role_skill_mappings" or not current_user.company_id or current_user.role not in {"hr_admin", "org_admin"}:
            raise HTTPException(403,"Dataset export is unavailable for your role")
        company_id = current_user.company_id
    try:
        content, media_type, filename = export_dataset_bytes(db, dataset_type, format, company_id=company_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/preview")
async def api_preview_import(
    dataset_type: str = Form(...),
    overwrite_existing: bool = Form(default=False),
    company_id: str | None = Form(default=None, min_length=1, max_length=32),
    file: UploadFile = File(...),
    current_user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    if dataset_type == "skills":
        from app.services.skill_import import preview
        return preview(db,current_user,await file.read(),file.filename or "skills.csv")
    if not _platform(current_user):
        raise HTTPException(403,"Global taxonomy and evidence imports require a platform administrator. Use Skill Library for company skills.")
    if company_id is not None and file.size is not None and file.size > 10 * 1024 * 1024:
        raise HTTPException(413, "Framework files must be 10 MB or smaller")
    try:
        return await run_in_threadpool(
            preview_data_import,
            db,
            dataset_type=dataset_type,
            filename=file.filename or "upload.csv",
            raw_bytes=file.file if (file.filename or "").lower().endswith(".xlsx") else await file.read(),
            overwrite_existing=overwrite_existing,
            user=current_user,
            company_id=company_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.get("/batches/{batch_uid}/errors.csv")
def api_download_error_report(
    batch_uid: str,
    current_user: User = Depends(require_permission("data_mgmt:read")),
    db: Session = Depends(get_db),
):
    _owned_batch(db,batch_uid,current_user)
    try:
        csv_bytes = export_batch_errors_csv(db, batch_uid)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(
        content=csv_bytes,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{batch_uid}_errors.csv"'},
    )


@router.post("/confirm/{batch_uid}")
def api_confirm_import(
    batch_uid: str,
    current_user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    batch = _owned_batch(db,batch_uid,current_user)
    if batch.dataset_type == "skill_library":
        from app.services.skill_import import confirm
        result=confirm(db,current_user,batch_uid)
        from app.services.market_analytics import get_market_dataset_summary
        from app.services.data_management import _batch_to_dict
        return {**result,"batch":_batch_to_dict(batch,include_preview=False),"market_summary":get_market_dataset_summary(db)}
    if not _platform(current_user): raise HTTPException(403,"Global imports require a platform administrator")
    try:
        return confirm_data_import(db, batch_uid)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except IntegrityError as exc:
        if not batch.company_id:
            raise
        raise HTTPException(409, "Mapping data changed concurrently. Upload the file again to refresh validation.") from exc


@router.post("/rollback/{batch_uid}")
def api_rollback_import(
    batch_uid: str,
    current_user: User = Depends(require_permission("data_mgmt:delete")),
    db: Session = Depends(get_db),
):
    batch = _owned_batch(db,batch_uid,current_user)
    if batch.dataset_type == "skill_library":
        from app.services.skill_import import rollback
        return rollback(db,current_user,batch_uid)
    if not _platform(current_user): raise HTTPException(403,"Global imports require a platform administrator")
    try:
        return rollback_data_import(db, batch_uid)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/history")
def api_import_history(
    limit: int = Query(default=30, ge=1, le=100),
    company_id: str | None = Query(default=None, min_length=1, max_length=32),
    current_user: User = Depends(require_permission("data_mgmt:read")),
    db: Session = Depends(get_db),
):
    if company_id is not None and not _platform(current_user):
        raise HTTPException(403, "Organisation import history requires a platform administrator")
    batches=list_import_history(db, limit=limit, company_id=company_id) if _platform(current_user) else []
    if not _platform(current_user):
        from sqlalchemy import select
        from app.services.data_management import _batch_to_dict
        batches=[_batch_to_dict(b,include_preview=False) for b in db.scalars(select(DataImportBatch).where(DataImportBatch.uploaded_by_user_id==current_user.id).order_by(DataImportBatch.id.desc()).limit(limit))]
    return {"batches":batches}


_CONFIGURED_TREND_MAPPINGS: dict[str, str] = {
    "current": "Current",
    "emerging": "Emerging",
    "growing": "Emerging",
    "declining": "Declining",
    "archived": "Archived",
    "legacy": "Archived",
    "stable": "Current",
}


@router.get("/trend-mappings")
def get_trend_mappings(
    current_user: User = Depends(require_permission("data_mgmt:read")),
) -> dict[str, Any]:
    """SA-05: Configurable dictionary mapping sample workbook trend labels to Module 18 labels."""
    return {"mappings": _CONFIGURED_TREND_MAPPINGS}


@router.put("/trend-mappings")
def update_trend_mappings(
    payload: dict[str, str],
    current_user: User = Depends(require_permission("data_mgmt:write")),
) -> dict[str, Any]:
    """SA-05: Update configurable trend mappings for import normalization."""
    for k, v in payload.items():
        if v in ("Current", "Emerging", "Declining", "Archived"):
            _CONFIGURED_TREND_MAPPINGS[k.lower().strip()] = v
    return {"status": "success", "mappings": _CONFIGURED_TREND_MAPPINGS}


