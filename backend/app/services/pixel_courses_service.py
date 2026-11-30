from __future__ import annotations

from datetime import datetime, timezone
import json
import logging
from typing import Any, List, Optional
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    LearningResource,
    PixelCourseMapping,
    PixelCoursesSyncHistory,
    PixelEducationalReel,
    Skill,
)
from app.services.pixel_courses_client import PixelCoursesAPIError, PixelCoursesClient

logger = logging.getLogger(__name__)


class PixelCoursesService:
    def __init__(self, client: PixelCoursesClient | None = None):
        self.client = client or PixelCoursesClient()

    def sync_canonical_skills_to_pixel(
        self,
        db: Session,
        company_id: str | None = None,
        user_id: int | None = None,
        max_batch_size: int = 500,
    ) -> PixelCoursesSyncHistory:
        """
        Batch export RSF canonical skills to Pixel Courses API (POST /skills/import).
        Strictly preserves canonical IDs, batches up to 500 items, and never sends personal data.
        """
        history = PixelCoursesSyncHistory(
            company_id=company_id,
            triggered_by_user_id=user_id,
            sync_type="skills_import",
            total_records=0,
            created_count=0,
            skipped_count=0,
            failed_count=0,
            status="IN_PROGRESS",
            started_at=datetime.now(timezone.utc),
        )
        db.add(history)
        db.commit()
        db.refresh(history)

        try:
            # Query active canonical skills from RSF
            skills_query = select(Skill).order_by(Skill.id)
            all_skills = db.execute(skills_query).scalars().all()

            if not all_skills:
                history.status = "SUCCESS"
                history.completed_at = datetime.now(timezone.utc)
                db.commit()
                return history

            history.total_records = len(all_skills)
            total_created = 0
            total_skipped = 0
            total_failed = 0
            errors_list = []

            # Chunk into batches of up to max_batch_size (<= 500)
            chunk_size = min(max_batch_size, self.client.max_batch_size)
            for i in range(0, len(all_skills), chunk_size):
                chunk = all_skills[i : i + chunk_size]
                payload = [
                    {
                        "name": s.name,
                        "course_id": s.id,
                        "course_url": f"https://roleskillframework.internal/skills/{s.id}",
                        "course_source": "RSF Official Taxonomy",
                    }
                    for s in chunk
                ]

                try:
                    res = self.client.import_skills(payload)
                    data = res.get("data") or {}
                    total_created += data.get("created", 0)
                    total_skipped += data.get("skipped", 0)
                    total_failed += data.get("failed", 0)
                    if data.get("errors"):
                        errors_list.extend(data["errors"])
                except Exception as batch_err:
                    logger.error("Failed importing batch of %d skills: %s", len(chunk), str(batch_err))
                    total_failed += len(chunk)
                    errors_list.append(str(batch_err))

            history.created_count = total_created
            history.skipped_count = total_skipped
            history.failed_count = total_failed
            history.status = "FAILED" if total_failed == len(all_skills) else ("PARTIAL_SUCCESS" if total_failed > 0 else "SUCCESS")
            if errors_list:
                history.error_details = json.dumps(errors_list[:20])
            history.completed_at = datetime.now(timezone.utc)
            db.commit()
            return history

        except Exception as exc:
            db.rollback()
            history.status = "FAILED"
            history.error_details = str(exc)
            history.completed_at = datetime.now(timezone.utc)
            db.commit()
            raise

    def sync_reels_from_pixel(
        self,
        db: Session,
        company_id: str | None = None,
        user_id: int | None = None,
        categories: list[str] | None = None,
    ) -> PixelCoursesSyncHistory:
        """
        Pull educational reels from Pixel Courses API (POST /reels) across categories
        and cache them in PostgreSQL table pixel_educational_reels.
        """
        target_categories = categories or self.client.SUPPORTED_REEL_CATEGORIES

        history = PixelCoursesSyncHistory(
            company_id=company_id,
            triggered_by_user_id=user_id,
            sync_type="reels_sync",
            total_records=0,
            created_count=0,
            skipped_count=0,
            failed_count=0,
            status="IN_PROGRESS",
            started_at=datetime.now(timezone.utc),
        )
        db.add(history)
        db.commit()
        db.refresh(history)

        total_pulled = 0
        total_created = 0
        total_updated = 0
        errors = []

        try:
            for cat in target_categories:
                try:
                    res = self.client.get_reels(cat)
                    reels_list = res.get("reels") or []
                    total_pulled += len(reels_list)

                    for item in reels_list:
                        reel_id = str(item.get("reel_id") or item.get("id"))
                        reel_url = item.get("reel_url") or f"https://youtube.com/shorts/{reel_id}"
                        cat_val = item.get("category") or cat
                        desc = item.get("description")
                        views = item.get("view_count")
                        lang = item.get("base_language") or "English"

                        # Check if reel already exists in DB
                        existing = db.execute(
                            select(PixelEducationalReel).where(PixelEducationalReel.reel_id == reel_id)
                        ).scalar_one_or_none()

                        if existing:
                            existing.reel_url = reel_url
                            existing.category = cat_val
                            existing.description = desc
                            existing.view_count = views
                            existing.base_language = lang
                            existing.cached_at = datetime.now(timezone.utc)
                            total_updated += 1
                        else:
                            new_reel = PixelEducationalReel(
                                reel_id=reel_id,
                                reel_url=reel_url,
                                category=cat_val,
                                description=desc,
                                view_count=views,
                                base_language=lang,
                                is_active=True,
                                cached_at=datetime.now(timezone.utc),
                            )
                            db.add(new_reel)
                            total_created += 1

                except Exception as cat_err:
                    logger.warning("Error syncing reels for category '%s': %s", cat, str(cat_err))
                    errors.append(f"{cat}: {str(cat_err)}")

            db.commit()
            history.total_records = total_pulled
            history.created_count = total_created
            history.skipped_count = total_updated
            history.status = "SUCCESS" if not errors else ("PARTIAL_SUCCESS" if total_pulled > 0 else "FAILED")
            if errors:
                history.error_details = json.dumps(errors)
            history.completed_at = datetime.now(timezone.utc)
            db.commit()
            return history

        except Exception as exc:
            db.rollback()
            history.status = "FAILED"
            history.error_details = str(exc)
            history.completed_at = datetime.now(timezone.utc)
            db.commit()
            raise

    def import_reels_to_pixel(
        self,
        db: Session,
        company_id: str | None = None,
        user_id: int | None = None,
        reels_data: list[dict[str, Any]] | None = None,
    ) -> PixelCoursesSyncHistory:
        """
        Push new reel records to Pixel Courses API (POST /reels/import).
        """
        reels = reels_data or []
        history = PixelCoursesSyncHistory(
            company_id=company_id,
            triggered_by_user_id=user_id,
            sync_type="reels_import",
            total_records=len(reels),
            created_count=0,
            skipped_count=0,
            failed_count=0,
            status="IN_PROGRESS",
            started_at=datetime.now(timezone.utc),
        )
        db.add(history)
        db.commit()
        db.refresh(history)

        try:
            res = self.client.import_reels(reels)
            data = res.get("data") or {}
            history.created_count = data.get("imported", 0)
            history.skipped_count = data.get("skipped", 0)
            history.failed_count = data.get("failed", 0)
            history.status = "SUCCESS" if res.get("success") else "FAILED"
            history.completed_at = datetime.now(timezone.utc)
            db.commit()
            return history
        except Exception as exc:
            db.rollback()
            history.status = "FAILED"
            history.error_details = str(exc)
            history.completed_at = datetime.now(timezone.utc)
            db.commit()
            raise

    def discover_and_cache_courses_for_skill(
        self,
        db: Session,
        skill_id: str,
        skill_name: str,
    ) -> list[PixelCourseMapping]:
        """
        Query verified POST /skills for a skill and persist results in pixel_course_mappings.
        Also syncs verified courses into learning_resources for seamless integration with RSF roadmaps.
        """
        try:
            res = self.client.get_courses_by_skill(skill_name)
            courses = res.get("courses") or []

            mappings: list[PixelCourseMapping] = []
            for item in courses:
                ext_id = str(item.get("course_id") or item.get("id"))
                title = item.get("course_title") or f"{skill_name} Course"
                url = item.get("course_url") or "https://roleskillframework.internal"
                source = item.get("source_name") or "Pixel Courses"
                desc = item.get("course_description")
                diff = item.get("level")
                rating = float(item["average_rating"]) if item.get("average_rating") else None
                views = int(item["view_count"]) if item.get("view_count") else None

                # Upsert into pixel_course_mappings
                mapping = db.execute(
                    select(PixelCourseMapping).where(
                        PixelCourseMapping.skill_id == skill_id,
                        PixelCourseMapping.external_course_id == ext_id,
                    )
                ).scalar_one_or_none()

                if mapping:
                    mapping.course_title = title
                    mapping.course_url = url
                    mapping.course_source = source
                    mapping.course_description = desc
                    mapping.difficulty_level = diff
                    mapping.average_rating = rating
                    mapping.view_count = views
                    mapping.is_active = True
                    mapping.cached_at = datetime.now(timezone.utc)
                else:
                    mapping = PixelCourseMapping(
                        skill_id=skill_id,
                        skill_name=skill_name,
                        external_course_id=ext_id,
                        course_title=title,
                        course_url=url,
                        course_source=source,
                        course_description=desc,
                        difficulty_level=diff,
                        average_rating=rating,
                        view_count=views,
                        is_active=True,
                        cached_at=datetime.now(timezone.utc),
                    )
                    db.add(mapping)

                mappings.append(mapping)

                # Ensure LearningResource has a matching record for RSF Roadmap Generator
                res_uid = f"pixel-{ext_id}"
                lr = db.execute(
                    select(LearningResource).where(LearningResource.resource_uid == res_uid)
                ).scalar_one_or_none()

                target_lvl = 3
                if diff and diff.lower() == "beginner":
                    target_lvl = 1
                elif diff and diff.lower() == "intermediate":
                    target_lvl = 3
                elif diff and diff.lower() in ("expert", "advanced"):
                    target_lvl = 4

                if not lr:
                    lr = LearningResource(
                        resource_uid=res_uid,
                        title=title[:255],
                        resource_type="course",
                        url=url,
                        provider=source,
                        skill_id=skill_id,
                        skill_name=skill_name,
                        target_level=target_lvl,
                        estimated_minutes=120,
                        difficulty=diff.lower() if diff else "intermediate",
                        is_official=True,
                    )
                    db.add(lr)

            db.commit()
            return mappings

        except Exception as exc:
            logger.warning("Error fetching courses for skill '%s': %s", skill_name, str(exc))
            db.rollback()
            # Return any existing cached mappings
            return db.execute(
                select(PixelCourseMapping).where(
                    PixelCourseMapping.skill_id == skill_id,
                    PixelCourseMapping.is_active == True,
                )
            ).scalars().all()

    def get_cached_reels(
        self,
        db: Session,
        category: str | None = None,
        limit: int = 50,
    ) -> list[PixelEducationalReel]:
        """
        Retrieve cached educational reels. If cache is empty, fetches live from API.
        """
        query = select(PixelEducationalReel).where(PixelEducationalReel.is_active == True)
        if category:
            cat_map = {c.lower(): c for c in self.client.SUPPORTED_REEL_CATEGORIES}
            norm_cat = cat_map.get(category.strip().lower(), category.strip())
            query = query.where(PixelEducationalReel.category.ilike(norm_cat))

        reels = db.execute(query.order_by(PixelEducationalReel.view_count.desc().nullslast()).limit(limit)).scalars().all()

        # If empty and specific category requested, fetch from API on the fly
        if not reels and category:
            try:
                self.sync_reels_from_pixel(db, categories=[category])
                reels = db.execute(query.order_by(PixelEducationalReel.view_count.desc().nullslast()).limit(limit)).scalars().all()
            except Exception:
                pass

        return reels

    def get_courses_for_skill(
        self,
        db: Session,
        skill_id: str,
    ) -> list[PixelCourseMapping]:
        """
        Get courses mapped to a skill. If none cached, queries API and caches.
        """
        courses = db.execute(
            select(PixelCourseMapping).where(
                PixelCourseMapping.skill_id == skill_id,
                PixelCourseMapping.is_active == True,
            ).order_by(PixelCourseMapping.average_rating.desc().nullslast())
        ).scalars().all()

        if not courses:
            skill = db.get(Skill, skill_id)
            if skill:
                courses = self.discover_and_cache_courses_for_skill(db, skill.id, skill.name)

        return courses

    def get_sync_history(
        self,
        db: Session,
        company_id: str | None = None,
        limit: int = 50,
    ) -> list[PixelCoursesSyncHistory]:
        """
        Retrieve audit trail of synchronization runs.
        """
        query = select(PixelCoursesSyncHistory).order_by(PixelCoursesSyncHistory.started_at.desc())
        if company_id:
            query = query.where(
                (PixelCoursesSyncHistory.company_id == company_id) | (PixelCoursesSyncHistory.company_id.is_(None))
            )
        return db.execute(query.limit(limit)).scalars().all()
