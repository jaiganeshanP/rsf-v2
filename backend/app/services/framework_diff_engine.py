"""Framework Diff Engine & Lifecycle Management

Supports published-versus-draft framework comparison (Capability 5)
and draft modification management.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    FrameworkDraft,
    FrameworkVersionSnapshot,
    GeneratedFramework,
    JobRole,
    PixelIdCrosswalk,
    RoleSkillMapping,
    Skill,
    User,
)
from app.services.framework_generator import get_generated_framework


def _resolve_framework_context(
    db: Session, pixel_id: str, user: User | None = None,
) -> tuple[str, str | None, list[dict[str, Any]], int]:
    """Resolve framework identifier to canonical pixel_id, role_id, published rows, and current version."""
    # 1. Check GeneratedFramework
    gf = db.execute(
        select(GeneratedFramework).where(
            (GeneratedFramework.pixel_id == pixel_id) | (GeneratedFramework.approval_id == pixel_id)
        )
    ).scalar_one_or_none()
    if gf:
        if user:
            get_generated_framework(db, gf.pixel_id, user=user)
        rows = gf.response_json.get("framework", [])
        role_id = None
        if rows and rows[0].get("pixel_id"):
            # Attempt to map to role_id if known
            m = db.get(RoleSkillMapping, rows[0]["pixel_id"])
            if m:
                role_id = m.role_id
        # Version from snapshot count + 1
        v_count = db.execute(
            select(FrameworkVersionSnapshot).where(FrameworkVersionSnapshot.pixel_id == gf.pixel_id)
        ).scalars().all()
        return gf.pixel_id, role_id, rows, len(v_count) + 1

    # 2. Check JobRole or PixelIdCrosswalk
    role = db.get(JobRole, pixel_id)
    if not role:
        mapping = db.get(RoleSkillMapping, pixel_id)
        role = db.get(JobRole, mapping.role_id) if mapping else None
    if not role:
        cw = db.execute(
            select(PixelIdCrosswalk).where(PixelIdCrosswalk.old_role_skill_id == pixel_id)
        ).scalars().first()
        if cw:
            m = db.get(RoleSkillMapping, cw.pixel_id)
            if m:
                role = db.get(JobRole, m.role_id)

    if role:
        if user and user.role not in ("platform_admin", "super_admin") and user.company_id != role.company_id:
            raise HTTPException(404, "Framework not found")
        mappings = db.execute(
            select(RoleSkillMapping).where(
                RoleSkillMapping.role_id == role.id,
                RoleSkillMapping.lifecycle_status == "Active",
                RoleSkillMapping.approval_status == "Published",
            )
        ).scalars().all()
        published_rows = []
        for m in mappings:
            s = db.get(Skill, m.skill_id)
            published_rows.append({
                "pixel_id": m.pixel_id,
                "skill_id": m.skill_id,
                "skill_name": s.name if s else m.skill_id,
                "required_proficiency": m.required_level,
                "requirement_type": m.requirement_type,
                "importance": m.importance,
                "skill_trend": m.skill_trend,
                "version_id": m.version_id,
            })
        v_count = db.execute(
            select(FrameworkVersionSnapshot).where(
                (FrameworkVersionSnapshot.pixel_id == pixel_id) | (FrameworkVersionSnapshot.role_id == role.id)
            )
        ).scalars().all()
        return pixel_id, role.id, published_rows, len(v_count) + 1

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Framework {pixel_id} not found")


def get_framework_diff(db: Session, pixel_id: str, user: User | None = None) -> dict[str, Any]:
    """Compute visual side-by-side comparison between published and draft framework."""
    resolved_pixel, role_id, published_rows, published_version = _resolve_framework_context(db, pixel_id, user)

    draft = db.execute(
        select(FrameworkDraft).where(
            FrameworkDraft.pixel_id == pixel_id,
            FrameworkDraft.status == "DRAFT",
        )
    ).scalars().first()

    if not draft and resolved_pixel != pixel_id:
        draft = db.execute(
            select(FrameworkDraft).where(
                FrameworkDraft.pixel_id == resolved_pixel,
                FrameworkDraft.status == "DRAFT",
            )
        ).scalars().first()

    if draft and user and user.role not in ("platform_admin", "super_admin"):
        if draft.company_id and draft.company_id != user.company_id:
            raise HTTPException(404, "Framework not found")
        if user.role not in ("org_admin", "hr_admin", "expert") and draft.author_id != user.id:
            draft = None

    if not draft:
        # Return clean diff with no pending changes
        return {
            "pixel_id": pixel_id,
            "resolved_pixel_id": resolved_pixel,
            "role_id": role_id,
            "published_version": published_version,
            "draft_version": published_version + 1,
            "skills_added": [],
            "skills_removed": [],
            "skills_modified": [],
            "author": None,
            "updated_at": None,
            "status": "NO_DRAFT",
        }

    draft_payload = draft.draft_payload or {}
    # Structure of draft_payload:
    # {
    #   "skills_added": [ { "skill_id": "...", "skill_name": "Docker", "required_proficiency": 3, ... } ],
    #   "skills_removed": [ { "skill_id": "...", "skill_name": "SVN" } ],
    #   "skills_modified": [ { "skill_id": "...", "skill_name": "Python", "field": "required_proficiency", "published_value": 3, "draft_value": 4 } ],
    #   "draft_items": [ ... full draft list if stored as entire array ... ]
    # }

    skills_added = list(draft_payload.get("skills_added", []))
    skills_removed = list(draft_payload.get("skills_removed", []))
    skills_modified = list(draft_payload.get("skills_modified", []))

    # If draft stored full item array instead of delta:
    if "draft_items" in draft_payload and not (skills_added or skills_removed or skills_modified):
        draft_items = {item["skill_name"].lower(): item for item in draft_payload["draft_items"]}
        pub_items = {item["skill_name"].lower(): item for item in published_rows}

        for name, item in draft_items.items():
            if name not in pub_items:
                skills_added.append({
                    "skill_id": item.get("skill_id", name),
                    "skill_name": item.get("skill_name"),
                    "required_proficiency": item.get("required_proficiency", 3),
                    "badge": "Added",
                })
            else:
                pub = pub_items[name]
                if item.get("required_proficiency") != pub.get("required_proficiency"):
                    skills_modified.append({
                        "skill_id": item.get("skill_id", pub.get("skill_id")),
                        "skill_name": item.get("skill_name"),
                        "field": "required_proficiency",
                        "published_value": pub.get("required_proficiency"),
                        "draft_value": item.get("required_proficiency"),
                        "badge": "Modified",
                    })

        for name, pub in pub_items.items():
            if name not in draft_items:
                skills_removed.append({
                    "skill_id": pub.get("skill_id", name),
                    "skill_name": pub.get("skill_name"),
                    "badge": "Removed",
                })

    return {
        "pixel_id": pixel_id,
        "resolved_pixel_id": resolved_pixel,
        "role_id": role_id,
        "published_version": published_version,
        "draft_version": draft.version or (published_version + 1),
        "skills_added": skills_added,
        "skills_removed": skills_removed,
        "skills_modified": skills_modified,
        "author": draft.author_name or "HR Admin",
        "updated_at": draft.updated_at.isoformat() if draft.updated_at else datetime.now(timezone.utc).isoformat(),
        "status": "DRAFT_PENDING",
    }


def save_framework_draft(
    db: Session,
    pixel_id: str,
    draft_data: dict[str, Any],
    user: User | None = None,
) -> dict[str, Any]:
    """Create or update pending draft modifications for a framework."""
    resolved_pixel, role_id, published_rows, published_version = _resolve_framework_context(db, pixel_id, user)

    draft = db.execute(
        select(FrameworkDraft).where(
            FrameworkDraft.pixel_id == pixel_id,
            FrameworkDraft.status == "DRAFT",
        )
    ).scalars().first()

    author_name = user.full_name if user and hasattr(user, "full_name") else (user.email if user else "HR Admin")
    author_id = user.id if user else None
    role = db.get(JobRole, role_id) if role_id else None
    company_id = role.company_id if role else (user.company_id if user else None)
    if draft and draft.company_id and user and user.role not in ("platform_admin", "super_admin"):
        if user.company_id != draft.company_id:
            raise HTTPException(404, "Framework not found")

    if not draft:
        draft = FrameworkDraft(
            pixel_id=pixel_id,
            role_id=role_id,
            company_id=company_id,
            version=published_version + 1,
            author_id=author_id,
            author_name=author_name,
            draft_payload=draft_data,
            status="DRAFT",
        )
        db.add(draft)
    else:
        # Merge or replace payload
        draft.draft_payload = draft_data
        draft.author_id = author_id or draft.author_id
        draft.author_name = author_name
        draft.version = published_version + 1
        draft.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(draft)
    return get_framework_diff(db, pixel_id, user)
