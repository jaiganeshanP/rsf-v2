"""Cascading Recalculation Engine & Framework Publication (Capability 6)

Controls recalculation of dependent employee skill gaps and learning plans
upon framework publication, with chunked batch processing and audit tracking.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    BackgroundJob,
    Employee,
    EmployeeSkillAssessment,
    FrameworkDraft,
    FrameworkVersionSnapshot,
    JobRole,
    LearningPlan,
    LearningPlanItem,
    RoleSkillMapping,
    Skill,
    SkillLibraryMetadata,
    User,
    UserNotification,
)
from app.services.proficiency_records import latest_verified_by_skill


def publish_framework(
    db: Session,
    pixel_id: str,
    user: User | None = None,
    batch_size: int = 50,
) -> dict[str, Any]:
    """Publish pending draft or latest version of a framework, freeze snapshot,

    and cascade recalculations to assigned employees in controlled chunks.
    """
    from app.services.framework_diff_engine import _resolve_framework_context

    resolved_pixel, role_id, _, current_version = _resolve_framework_context(db, pixel_id, user)
    role = db.scalar(select(JobRole).where(JobRole.id == role_id).with_for_update()) if role_id else None
    if not role:
        raise HTTPException(409, "A governed organisation role is required for publication")
    snapshot_version = db.scalar(select(func.max(FrameworkVersionSnapshot.version)).where(
        FrameworkVersionSnapshot.role_id == role.id, FrameworkVersionSnapshot.company_id == role.company_id,
    ))
    new_version = max(current_version, snapshot_version or 1) + 1

    # Apply any pending draft if exists
    draft = db.execute(
        select(FrameworkDraft).where(
            FrameworkDraft.pixel_id.in_((pixel_id, resolved_pixel)),
            FrameworkDraft.status == "DRAFT",
        ).order_by(FrameworkDraft.updated_at.desc(), FrameworkDraft.id).with_for_update()
    ).scalars().first()
    if draft is None:
        raise HTTPException(409, "No pending draft is available to publish")
    if draft.company_id and draft.company_id != role.company_id:
        raise HTTPException(404, "Framework not found")
    if user and draft.author_id == user.id:
        raise HTTPException(403, "A different authorized reviewer must publish this draft")

    if draft and role_id:
        draft_payload = draft.draft_payload or {}
        # Apply modified skills
        for mod in draft_payload.get("skills_modified", []):
            skill_id = mod.get("skill_id")
            new_prof = mod.get("draft_value") or mod.get("required_proficiency")
            if skill_id and new_prof is not None:
                mapping = db.execute(
                    select(RoleSkillMapping).where(
                        RoleSkillMapping.role_id == role_id,
                        RoleSkillMapping.skill_id == skill_id,
                        RoleSkillMapping.lifecycle_status == "Active",
                        RoleSkillMapping.approval_status == "Published",
                    )
                ).scalars().first()
                if mapping:
                    mapping.required_level = int(new_prof)
                    mapping.version_id = (mapping.version_id or 1) + 1

        # Apply added skills
        for add_item in draft_payload.get("skills_added", []):
            skill_id = add_item.get("skill_id")
            skill_name = add_item.get("skill_name")
            new_prof = int(add_item.get("required_proficiency", 3))
            if skill_name and not skill_id:
                s_obj = db.execute(select(Skill).where(Skill.name == skill_name)).scalars().first()
                skill_id = s_obj.id if s_obj else None
            metadata = db.get(SkillLibraryMetadata, skill_id) if skill_id else None
            if not skill_id or not db.get(Skill, skill_id) or (metadata and metadata.company_id not in (None, role.company_id)):
                raise HTTPException(422, "Register and approve the canonical skill before publication")

            if skill_id:
                existing_map = db.execute(
                    select(RoleSkillMapping).where(
                        RoleSkillMapping.role_id == role_id,
                        RoleSkillMapping.skill_id == skill_id,
                    )
                ).scalars().first()
                if not existing_map:
                    new_map = RoleSkillMapping(
                        pixel_id=f"PX-{role_id}-{skill_id}",
                        company_id=role.company_id,
                        department_id=role.department_id,
                        role_id=role_id,
                        skill_id=skill_id,
                        industry=role.industry,
                        required_level=new_prof,
                        requirement_type="Mandatory",
                        importance="High",
                        lifecycle_status="Active",
                        approval_status="Published",
                        skill_trend="Current",
                        demand_direction="Stable",
                        observation_period="Framework publication",
                        trend_rationale="Published role requirement",
                        confidence_score=0,
                        version_id=1,
                    )
                    db.add(new_map)

        # Apply removed skills
        for rem_item in draft_payload.get("skills_removed", []):
            skill_id = rem_item.get("skill_id")
            skill_name = rem_item.get("skill_name")
            if not skill_id and skill_name:
                s_obj = db.execute(select(Skill).where(Skill.name == skill_name)).scalars().first()
                if s_obj:
                    skill_id = s_obj.id
            if skill_id:
                mapping = db.execute(
                    select(RoleSkillMapping).where(
                        RoleSkillMapping.role_id == role_id,
                        RoleSkillMapping.skill_id == skill_id,
                        RoleSkillMapping.lifecycle_status == "Active",
                        RoleSkillMapping.approval_status == "Published",
                    )
                ).scalars().first()
                if mapping:
                    mapping.lifecycle_status = "Archived"
                    mapping.skill_trend = "Archived"
                    mapping.version_id = (mapping.version_id or 1) + 1

        draft.status = "PUBLISHED"
        draft.updated_at = datetime.now(timezone.utc)

    db.flush()
    # Refresh active mappings to build immutable snapshot
    mappings_snapshot = []
    if role_id:
        active_maps = db.execute(
            select(RoleSkillMapping).where(
                RoleSkillMapping.role_id == role_id,
                RoleSkillMapping.lifecycle_status == "Active",
                RoleSkillMapping.approval_status == "Published",
            )
        ).scalars().all()
        for m in active_maps:
            s = db.get(Skill, m.skill_id)
            mappings_snapshot.append({
                "pixel_id": m.pixel_id,
                "skill_id": m.skill_id,
                "skill_name": s.name if s else m.skill_id,
                "required_level": m.required_level,
                "required_proficiency": m.required_level,
                "requirement_type": m.requirement_type,
                "importance": m.importance,
                "skill_trend": m.skill_trend,
                "version_id": m.version_id,
            })

    # Save frozen snapshot
    snapshot_uid = f"SNAP-FW-{uuid.uuid4().hex[:12].upper()}"
    role_obj = db.get(JobRole, role_id) if role_id else None
    fw_snapshot = FrameworkVersionSnapshot(
        snapshot_uid=snapshot_uid,
        pixel_id=pixel_id,
        role_id=role_id or pixel_id,
        company_id=role_obj.company_id if role_obj else None,
        version=new_version,
        mappings_json=mappings_snapshot,
        author_id=user.id if user else None,
    )
    db.add(fw_snapshot)

    # Cascade recalculation for affected employees
    recalc_results = recalculate_role_gaps_and_plans(
        db,
        role_id=role_id or pixel_id,
        new_version=new_version,
        batch_size=batch_size,
        commit=False,
    )
    recipients = db.scalars(select(User.id).join(Employee, Employee.id == User.employee_id).where(
        Employee.role_id == role.id, Employee.company_id == role.company_id,
        User.company_id == role.company_id, User.is_active.is_(True),
    )).all()
    for user_id in recipients:
        db.add(UserNotification(
            user_id=user_id, tenant_id=role.company_id, category="FRAMEWORK_PUBLISHED",
            title=f"Framework updated for {role.job_title}",
            message="Published requirements are available in your skill profile.",
            action_url="/me/skills/journey",
        ))
    db.commit()

    return {
        "status": "PUBLISHED",
        "pixel_id": pixel_id,
        "role_id": role.id,
        "version": new_version,
        "snapshot_uid": snapshot_uid,
        "published_mappings_count": len(mappings_snapshot),
        "recalculation": recalc_results,
    }


def recalculate_role_gaps_and_plans(
    db: Session,
    role_id: str,
    new_version: int,
    batch_size: int = 50,
    *,
    commit: bool = True,
) -> dict[str, Any]:
    """Identify active employees assigned to role_id and re-compute skill gaps and learning plan items."""
    # 1. Fetch active employees
    employees = db.execute(
        select(Employee).where(Employee.role_id == role_id)
    ).scalars().all()

    total_employees = len(employees)
    recalculated_count = 0
    tasks_created_or_updated = 0

    # 2. Fetch current active mappings for the role
    active_mappings = db.execute(
        select(RoleSkillMapping).where(
            RoleSkillMapping.role_id == role_id,
            RoleSkillMapping.lifecycle_status == "Active",
            RoleSkillMapping.approval_status == "Published",
        )
    ).scalars().all()

    active_reqs = {m.skill_id: m for m in active_mappings}

    # 3. Process in chunked transactions
    for i in range(0, total_employees, batch_size):
        chunk = employees[i : i + batch_size]
        for emp in chunk:
            recalculated_count += 1
            # Find primary active learning plan
            plan = db.execute(
                select(LearningPlan).where(
                    LearningPlan.employee_id == emp.id,
                    LearningPlan.status == "in_progress",
                    LearningPlan.company_id == emp.company_id,
                    LearningPlan.target_role_id == role_id,
                )
            ).scalars().first()

            if not plan:
                continue

            # Check each required skill against validated assessments
            verified_levels = latest_verified_by_skill(db.scalars(select(EmployeeSkillAssessment).where(
                EmployeeSkillAssessment.employee_id == emp.id,
                EmployeeSkillAssessment.company_id == emp.company_id,
            )), company_id=emp.company_id)
            for skill_id, req in active_reqs.items():
                latest_validated = verified_levels.get(skill_id)
                validated_level = latest_validated.assessed_level if latest_validated else 0
                gap = max(0, req.required_level - validated_level)

                # Find or update LearningPlanItem
                plan_item = db.execute(
                    select(LearningPlanItem).where(
                        LearningPlanItem.plan_id == plan.id,
                        LearningPlanItem.skill_id == skill_id,
                    )
                ).scalars().first()

                if gap > 0:
                    if plan_item:
                        plan_item.target_level = req.required_level
                        plan_item.current_level = validated_level
                        plan_item.gap = gap
                        if plan_item.status == "completed":
                            plan_item.status = "in_progress"
                        tasks_created_or_updated += 1
                    else:
                        s = db.get(Skill, skill_id)
                        new_item = LearningPlanItem(
                            plan_id=plan.id,
                            skill_id=skill_id,
                            skill_name=s.name if s else skill_id,
                            stage="Core Role Skills",
                            priority_order=1,
                            current_level=validated_level,
                            target_level=req.required_level,
                            gap=gap,
                            estimated_hours=10.0 * gap,
                            status="not_started",
                        )
                        db.add(new_item)
                        tasks_created_or_updated += 1
                else:
                    if plan_item and plan_item.status != "completed":
                        plan_item.current_level = validated_level
                        plan_item.gap = 0
                        plan_item.status = "completed"
                        tasks_created_or_updated += 1

        if commit:
            db.commit()
        else:
            db.flush()

    return {
        "role_id": role_id,
        "new_version": new_version,
        "employees_affected": recalculated_count,
        "learning_tasks_adjusted": tasks_created_or_updated,
        "batch_size": batch_size,
    }
