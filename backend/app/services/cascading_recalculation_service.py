"""Cascading Recalculation Engine & Framework Publication (Capability 6)

Controls recalculation of dependent employee skill gaps and learning plans
upon framework publication, with chunked batch processing and audit tracking.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any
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
    User,
)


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

    resolved_pixel, role_id, published_rows, current_version = _resolve_framework_context(db, pixel_id)
    new_version = current_version + 1

    # Apply any pending draft if exists
    draft = db.execute(
        select(FrameworkDraft).where(
            FrameworkDraft.pixel_id == pixel_id,
            FrameworkDraft.status == "DRAFT",
        )
    ).scalars().first()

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
                # Find or create skill
                s_obj = db.execute(select(Skill).where(Skill.name == skill_name)).scalars().first()
                if not s_obj:
                    skill_id = f"S{uuid.uuid4().hex[:6].upper()}"
                    s_obj = Skill(id=skill_id, name=skill_name, category="Technical", definition=f"Core {skill_name}")
                    db.add(s_obj)
                    db.flush()
                else:
                    skill_id = s_obj.id

            if skill_id:
                existing_map = db.execute(
                    select(RoleSkillMapping).where(
                        RoleSkillMapping.role_id == role_id,
                        RoleSkillMapping.skill_id == skill_id,
                    )
                ).scalars().first()
                role_obj = db.get(JobRole, role_id)
                if not existing_map and role_obj:
                    new_map = RoleSkillMapping(
                        pixel_id=f"PX-{role_id}-{skill_id}",
                        company_id=role_obj.company_id,
                        department_id=role_obj.department_id,
                        role_id=role_id,
                        skill_id=skill_id,
                        industry=role_obj.company.industry if role_obj.company else "Technology",
                        required_level=new_prof,
                        requirement_type="Mandatory",
                        importance="High",
                        lifecycle_status="Active",
                        skill_trend="Current",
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
                    )
                ).scalars().first()
                if mapping:
                    mapping.lifecycle_status = "Archived"
                    mapping.skill_trend = "Archived"
                    mapping.version_id = (mapping.version_id or 1) + 1

        draft.status = "PUBLISHED"
        draft.updated_at = datetime.now(timezone.utc)

    # Refresh active mappings to build immutable snapshot
    mappings_snapshot = []
    if role_id:
        active_maps = db.execute(
            select(RoleSkillMapping).where(
                RoleSkillMapping.role_id == role_id,
                RoleSkillMapping.lifecycle_status == "Active",
            )
        ).scalars().all()
        for m in active_maps:
            s = db.get(Skill, m.skill_id)
            mappings_snapshot.append({
                "pixel_id": m.pixel_id,
                "skill_id": m.skill_id,
                "skill_name": s.name if s else m.skill_id,
                "required_level": m.required_level,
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
    db.commit()

    # Cascade recalculation for affected employees
    recalc_results = recalculate_role_gaps_and_plans(
        db,
        role_id=role_id or pixel_id,
        new_version=new_version,
        batch_size=batch_size,
    )

    return {
        "status": "PUBLISHED",
        "pixel_id": pixel_id,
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
                )
            ).scalars().first()

            if not plan:
                continue

            # Check each required skill against validated assessments
            for skill_id, req in active_reqs.items():
                latest_validated = (
                    db.execute(
                        select(EmployeeSkillAssessment)
                        .where(
                            EmployeeSkillAssessment.employee_id == emp.id,
                            EmployeeSkillAssessment.skill_id == skill_id,
                            EmployeeSkillAssessment.provenance == "Validated",
                        )
                        .order_by(EmployeeSkillAssessment.assessed_level.desc())
                    )
                    .scalars()
                    .first()
                )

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

        db.commit()

    return {
        "role_id": role_id,
        "new_version": new_version,
        "employees_affected": recalculated_count,
        "learning_tasks_adjusted": tasks_created_or_updated,
        "batch_size": batch_size,
    }
