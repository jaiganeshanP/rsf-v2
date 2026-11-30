from __future__ import annotations

from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_scoped_company_id
from app.config import get_settings
from app.database import get_db
from app.models import PixelCourseMapping, PixelCoursesSyncHistory, PixelEducationalReel, User
from app.services.pixel_courses_service import PixelCoursesService

router = APIRouter(prefix="/api/v1/pixel-courses", tags=["Pixel Courses Integration"])


class ReelOut(BaseModel):
    id: int
    reel_id: str
    reel_url: str
    category: str
    description: str | None = None
    view_count: int | None = None
    base_language: str | None = "English"

    model_config = {"from_attributes": True}


class CourseMappingOut(BaseModel):
    id: int
    skill_id: str
    skill_name: str
    external_course_id: str
    course_title: str
    course_url: str
    course_source: str
    course_description: str | None = None
    difficulty_level: str | None = None
    average_rating: float | None = None
    duration_minutes: int | None = None
    view_count: int | None = None

    model_config = {"from_attributes": True}


class SyncHistoryOut(BaseModel):
    id: int
    company_id: str | None = None
    triggered_by_user_id: int | None = None
    sync_type: str
    total_records: int
    created_count: int
    skipped_count: int
    failed_count: int
    status: str
    error_details: str | None = None
    started_at: str
    completed_at: str | None = None


class PixelCoursesStatusOut(BaseModel):
    is_configured: bool
    base_url: str
    client_id_masked: str
    origin: str
    total_cached_courses: int
    total_cached_reels: int
    last_sync_at: str | None = None
    last_sync_status: str | None = None
    supported_reel_categories: list[str]


class ReelsImportRequest(BaseModel):
    reels: list[dict[str, Any]] = Field(..., description="List of reel objects with 'reel_id'")


def _require_admin(user: User) -> None:
    if user.role not in ("platform_admin", "org_admin", "hr_admin", "super_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required for Pixel Courses management operations.",
        )


@router.get("/status", response_model=PixelCoursesStatusOut)
def get_pixel_courses_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get Pixel Courses API configuration and synchronization status."""
    _require_admin(current_user)
    settings = get_settings()

    cid = settings.courses_client_id or ""
    cid_masked = f"{cid[:4]}...{cid[-4:]}" if len(cid) > 8 else ("Configured" if cid else "Not Configured")

    last_sync = db.query(PixelCoursesSyncHistory).order_by(PixelCoursesSyncHistory.started_at.desc()).first()
    total_courses = db.query(PixelCourseMapping).filter(PixelCourseMapping.is_active == True).count()
    total_reels = db.query(PixelEducationalReel).filter(PixelEducationalReel.is_active == True).count()

    return PixelCoursesStatusOut(
        is_configured=bool(settings.courses_client_id and settings.courses_api_key),
        base_url=settings.courses_api_base,
        client_id_masked=cid_masked,
        origin=settings.courses_origin,
        total_cached_courses=total_courses,
        total_cached_reels=total_reels,
        last_sync_at=last_sync.started_at.isoformat() if last_sync else None,
        last_sync_status=last_sync.status if last_sync else None,
        supported_reel_categories=PixelCoursesService().client.SUPPORTED_REEL_CATEGORIES,
    )


@router.post("/skills/sync", response_model=SyncHistoryOut)
def trigger_skills_sync(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Export canonical RSF skills catalog to Pixel Courses API (POST /skills/import).
    Batches in blocks up to 500 skills. Idempotently skips existing skills.
    """
    _require_admin(current_user)
    service = PixelCoursesService()
    history = service.sync_canonical_skills_to_pixel(
        db,
        company_id=current_user.company_id,
        user_id=current_user.id,
    )
    return SyncHistoryOut(
        id=history.id,
        company_id=history.company_id,
        triggered_by_user_id=history.triggered_by_user_id,
        sync_type=history.sync_type,
        total_records=history.total_records,
        created_count=history.created_count,
        skipped_count=history.skipped_count,
        failed_count=history.failed_count,
        status=history.status,
        error_details=history.error_details,
        started_at=history.started_at.isoformat(),
        completed_at=history.completed_at.isoformat() if history.completed_at else None,
    )


@router.post("/reels/sync", response_model=SyncHistoryOut)
def trigger_reels_sync(
    categories: list[str] | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Fetch and refresh educational reels cache from Pixel Courses API (POST /reels).
    """
    _require_admin(current_user)
    service = PixelCoursesService()
    history = service.sync_reels_from_pixel(
        db,
        company_id=current_user.company_id,
        user_id=current_user.id,
        categories=categories,
    )
    return SyncHistoryOut(
        id=history.id,
        company_id=history.company_id,
        triggered_by_user_id=history.triggered_by_user_id,
        sync_type=history.sync_type,
        total_records=history.total_records,
        created_count=history.created_count,
        skipped_count=history.skipped_count,
        failed_count=history.failed_count,
        status=history.status,
        error_details=history.error_details,
        started_at=history.started_at.isoformat(),
        completed_at=history.completed_at.isoformat() if history.completed_at else None,
    )


@router.post("/reels/import", response_model=SyncHistoryOut)
def trigger_reels_import(
    req: ReelsImportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Import custom reels to Pixel Courses API (POST /reels/import).
    """
    _require_admin(current_user)
    service = PixelCoursesService()
    history = service.import_reels_to_pixel(
        db,
        company_id=current_user.company_id,
        user_id=current_user.id,
        reels_data=req.reels,
    )
    return SyncHistoryOut(
        id=history.id,
        company_id=history.company_id,
        triggered_by_user_id=history.triggered_by_user_id,
        sync_type=history.sync_type,
        total_records=history.total_records,
        created_count=history.created_count,
        skipped_count=history.skipped_count,
        failed_count=history.failed_count,
        status=history.status,
        error_details=history.error_details,
        started_at=history.started_at.isoformat(),
        completed_at=history.completed_at.isoformat() if history.completed_at else None,
    )


@router.get("/reels", response_model=list[ReelOut])
def get_educational_reels(
    category: str | None = Query(default=None, description="Category filter (Interview, Communication, etc.)"),
    limit: int = Query(default=30, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Retrieve cached educational reels by category.
    Available to all authenticated learners and admins.
    """
    service = PixelCoursesService()
    reels = service.get_cached_reels(db, category=category, limit=limit)
    return reels


@router.get("/courses/by-skill/{skill_id}", response_model=list[CourseMappingOut])
def get_courses_by_skill(
    skill_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Retrieve external Pixel courses mapped to a skill. Queries live API on-demand if not cached.
    """
    service = PixelCoursesService()
    courses = service.get_courses_for_skill(db, skill_id=skill_id)
    return courses


@router.get("/sync-history", response_model=list[SyncHistoryOut])
def get_pixel_courses_sync_history(
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Audit log of Pixel Courses API import and sync executions.
    """
    _require_admin(current_user)
    service = PixelCoursesService()
    records = service.get_sync_history(db, company_id=current_user.company_id, limit=limit)
    return [
        SyncHistoryOut(
            id=r.id,
            company_id=r.company_id,
            triggered_by_user_id=r.triggered_by_user_id,
            sync_type=r.sync_type,
            total_records=r.total_records,
            created_count=r.created_count,
            skipped_count=r.skipped_count,
            failed_count=r.failed_count,
            status=r.status,
            error_details=r.error_details,
            started_at=r.started_at.isoformat(),
            completed_at=r.completed_at.isoformat() if r.completed_at else None,
        )
        for r in records
    ]
