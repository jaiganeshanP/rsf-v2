"""
Centralized AI Knowledge Persistence Service.

Provides a common, provider-independent persistence pipeline for Ollama, OpenRouter,
and other LLM providers into PostgreSQL relational tables:
- skills
- skill_library_metadata
- skill_level_competencies (L1-L5 descriptors and assessment criteria)
- learning_resources (learning roadmaps and courses)
- role_abbreviation_mappings (canonical role registry)
- role_seniority
- role_aliases
- role_responsibilities
- framework_drafts (governance drafts with status="DRAFT")
- generated_frameworks (framework snapshot with structured JSON and provenance)
- validated_role_skills (role-skill mappings with validation_status="Needs Review")
- data_change_history (sanitized platform audit history)
"""

from __future__ import annotations

import logging
import uuid
from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    DataChangeHistory,
    FrameworkDraft,
    GeneratedFramework,
    JobRole,
    LearningResource,
    RoleAbbreviationMapping,
    RoleAlias,
    RoleResponsibility,
    RoleSeniority,
    Skill,
    SkillLevelCompetency,
    SkillLibraryMetadata,
    ValidatedRoleSkill,
)

logger = logging.getLogger("app.services.ai_persistence")

_LEVEL_DESCRIPTIONS: dict[int, tuple[str, str]] = {
    1: ("Awareness", "Understands foundational concepts and terminology under guidance."),
    2: ("Foundational", "Performs standard routine tasks adhering to established SOPs."),
    3: ("Competent", "Autonomously executes end-to-end deliverables and solves regular problems."),
    4: ("Advanced", "Leads complex initiatives, resolves non-standard edge cases, and mentors others."),
    5: ("Expert", "Defines organizational standards, architectural patterns, and strategic direction."),
}

_SENIORITY_MAP: dict[str, str] = {
    "fresher": "FRESHER",
    "entry": "FRESHER",
    "junior": "JUNIOR",
    "mid": "MID",
    "senior": "SENIOR",
    "lead": "LEAD",
    "staff": "STAFF",
    "principal": "PRINCIPAL",
    "executive": "EXECUTIVE",
}


class AIPersistenceService:
    """Centralized, provider-independent persistence service for AI-generated knowledge."""

    @staticmethod
    def persist_framework_artifacts(
        db: Session,
        *,
        framework_pixel_id: str,
        canonical_role: str,
        resolved_canonical_id: str | None,
        cleaned_role: str,
        resolved_domain: str,
        resolved_industry: str,
        geo: str,
        resolved_experience: str,
        resolved_seniority: str,
        obs_start: date,
        obs_end: date,
        source_mode: str,
        created_by_user_id: int | None,
        company_scope: str | None,
        actor: Any,
        validated_rows: list[dict[str, Any]],
        response_payload: dict[str, Any],
        role_description: str = "",
        responsibilities: list[dict[str, Any]] | None = None,
        aliases: list[str] | None = None,
    ) -> str | None:
        """Atomically persist validated AI-generated knowledge into PostgreSQL.
        
        Guarantees that:
        1. OpenRouter, Ollama, and OpenAI results follow the exact same persistence pipeline.
        2. Relational tables (skills, competencies, resources, aliases, drafts, frameworks) are populated.
        3. Provider provenance ('openrouter', model name, generation timestamp, fallback reason, tenant scope)
           is recorded in generated_frameworks and audit history.
        4. No partial records remain on failure (automatic rollback).
        """
        try:
            # 1. Canonical role & abbreviation mapping
            if not resolved_canonical_id:
                existing_c = db.execute(
                    select(RoleAbbreviationMapping).where(
                        func.lower(RoleAbbreviationMapping.canonical_title) == canonical_role.lower()
                    )
                ).scalars().first()
                if existing_c:
                    resolved_canonical_id = existing_c.canonical_role_id
                else:
                    resolved_canonical_id = f"CAN-ROLE-{uuid.uuid4().hex[:8].upper()}"
                    db.add(
                        RoleAbbreviationMapping(
                            canonical_role_id=resolved_canonical_id,
                            canonical_title=canonical_role,
                            abbreviation=canonical_role[:10].upper(),
                            display_abbreviation=canonical_role[:10].upper(),
                            domain=resolved_domain,
                            industry=resolved_industry,
                            seniority=resolved_seniority or "Mid-level",
                            pathway_type="individual_contributor",
                            is_active=True,
                        )
                    )

            if resolved_canonical_id:
                # 1b. Seniority Level
                sen_code = "MID"
                for k, v in _SENIORITY_MAP.items():
                    if k in (resolved_seniority or "").lower():
                        sen_code = v
                        break
                if not db.get(RoleSeniority, resolved_canonical_id):
                    db.add(
                        RoleSeniority(
                            canonical_role_id=resolved_canonical_id,
                            seniority_code=sen_code,
                            role_family=resolved_domain,
                        )
                    )

                # 1c. Aliases
                alias_candidates = {cleaned_role.strip().lower(), canonical_role.strip().lower()}
                if aliases:
                    for a in aliases:
                        if a and str(a).strip():
                            alias_candidates.add(str(a).strip().lower())
                for a_norm in alias_candidates:
                    if not db.execute(
                        select(RoleAlias).where(
                            RoleAlias.normalized_alias == a_norm,
                            RoleAlias.canonical_role_id == resolved_canonical_id,
                        )
                    ).scalars().first():
                        db.add(
                            RoleAlias(
                                normalized_alias=a_norm,
                                canonical_role_id=resolved_canonical_id,
                                is_active=True,
                            )
                        )

            # 2. Reusing or creating Skills with name deduplication
            for row in validated_rows:
                s_name = row["skill_name"].strip()
                existing_s = db.execute(
                    select(Skill).where(func.lower(Skill.name) == s_name.lower())
                ).scalars().first()
                if existing_s:
                    s_id = existing_s.id
                    row["skill_id"] = s_id
                else:
                    s_id = f"SKL-{uuid.uuid4().hex[:8].upper()}"
                    row["skill_id"] = s_id
                    db.add(
                        Skill(
                            id=s_id,
                            name=s_name,
                            category=row.get("skill_category") or "Technical Methods",
                            definition=row.get("definition") or f"Core occupational competency in {s_name}.",
                            skill_type=row.get("skill_type") or "Technical Methods",
                            version_id=1,
                        )
                    )
                    db.flush()
                    if company_scope and company_scope not in ("__PUBLIC_CATALOG__", "__UNASSIGNED__"):
                        if not db.execute(select(SkillLibraryMetadata).where(SkillLibraryMetadata.skill_id == s_id)).scalars().first():
                            db.add(
                                SkillLibraryMetadata(
                                    skill_id=s_id,
                                    company_id=company_scope,
                                )
                            )

                # 3. L1-L5 Proficiency Requirements & Descriptors & Practical Assessment Criteria
                existing_comps = db.execute(
                    select(SkillLevelCompetency).where(SkillLevelCompetency.skill_id == s_id)
                ).scalars().all()
                if not existing_comps:
                    for lvl in range(1, 6):
                        lvl_title, lvl_desc = _LEVEL_DESCRIPTIONS[lvl]
                        db.add(
                            SkillLevelCompetency(
                                skill_id=s_id,
                                level=lvl,
                                learning_outcomes=[f"Demonstrate Level {lvl} ({lvl_title}) capability in {s_name}."],
                                concepts_and_subskills=[f"{s_name} foundational concepts", f"{s_name} applied methods"],
                                practical_exercises=[{"title": f"Level {lvl} practical exercise", "description": f"Applied assessment scenario for {s_name}."}],
                                expected_performance=lvl_desc,
                                assessment_criteria=[
                                    f"Demonstrates knowledge of {s_name} principles at Level {lvl}.",
                                    f"Executes deliverables at Level {lvl} autonomy with adherence to occupational standards.",
                                ],
                                evidence_of_proficiency=f"Documented portfolio evidence or assessment verification at Level {lvl}.",
                                estimated_learning_hours=10.0 * lvl,
                            )
                        )

                # 4. Learning Recommendations & Roadmaps
                existing_res = db.execute(
                    select(LearningResource).where(LearningResource.skill_id == s_id)
                ).scalars().first()
                if not existing_res:
                    db.add(
                        LearningResource(
                            resource_uid=f"RES-{uuid.uuid4().hex[:8].upper()}",
                            title=f"Practical Mastery: {s_name}",
                            resource_type="course",
                            url=f"https://learn.roleskillframework.internal/unverified/{s_id}",
                            provider="AI Suggested (Unverified)",
                            skill_id=s_id,
                            skill_name=s_name,
                            target_level=int(row["required_proficiency"]),
                            estimated_minutes=120,
                            difficulty="intermediate",
                            is_official=True,
                        )
                    )

            # 5. Role Responsibilities
            matching_job_role = db.execute(
                select(JobRole).where(func.lower(JobRole.job_title) == canonical_role.lower())
            ).scalars().first()
            if matching_job_role:
                resps_to_persist = responsibilities or [
                    {"task_statement": f"Lead and execute core {canonical_role} functions within {resolved_domain}.", "function_name": resolved_domain}
                ]
                for idx, r in enumerate(resps_to_persist):
                    r_uid = f"RESP-{matching_job_role.id}-{idx+1:03d}"
                    if not db.execute(select(RoleResponsibility).where(RoleResponsibility.responsibility_uid == r_uid)).scalars().first():
                        db.add(
                            RoleResponsibility(
                                responsibility_uid=r_uid,
                                role_id=matching_job_role.id,
                                company_id=matching_job_role.company_id,
                                function_name=r.get("function_name", resolved_domain),
                                task_statement=r.get("task_statement", f"Core responsibility for {canonical_role}."),
                                source="ai_generated",
                            )
                        )

            # 6. Governance Framework Draft (status="DRAFT" enforces maker-checker review)
            existing_draft = db.execute(
                select(FrameworkDraft).where(FrameworkDraft.pixel_id == framework_pixel_id)
            ).scalars().first()
            if not existing_draft:
                db.add(
                    FrameworkDraft(
                        pixel_id=framework_pixel_id,
                        role_id=resolved_canonical_id,
                        company_id=company_scope if company_scope not in ("__PUBLIC_CATALOG__", "__UNASSIGNED__") else None,
                        version=1,
                        author_id=created_by_user_id,
                        author_name=actor.full_name if actor else "AI Engine",
                        draft_payload=response_payload,
                        status="DRAFT",
                    )
                )

            # 7. GeneratedFramework Snapshot & ValidatedRoleSkills
            existing_gf = db.execute(
                select(GeneratedFramework).where(GeneratedFramework.pixel_id == framework_pixel_id)
            ).scalar_one_or_none()
            if existing_gf is None:
                # Ensure provenance contains complete required fields
                prov = dict(response_payload.get("provenance") or {})
                prov.setdefault("generation_timestamp", datetime.now(timezone.utc).isoformat())
                prov.setdefault("validation_status", "Needs Review")
                prov.setdefault("organization_scope", company_scope)
                response_payload["provenance"] = prov

                db.add(
                    GeneratedFramework(
                        pixel_id=framework_pixel_id,
                        canonical_role_id=resolved_canonical_id,
                        role_name=canonical_role,
                        domain=resolved_domain,
                        industry=resolved_industry,
                        geography=geo,
                        observation_start=obs_start,
                        observation_end=obs_end,
                        approval_id=None,
                        source_mode=source_mode,
                        created_by_user_id=created_by_user_id,
                        response_json=response_payload,
                    )
                )
                db.flush()

                provider_name = prov.get("provider", "ai").lower()
                source_label = "OpenRouter" if provider_name == "openrouter" else ("Ollama" if provider_name == "ollama" else "AI")

                for row in validated_rows:
                    db.add(
                        ValidatedRoleSkill(
                            framework_pixel_id=framework_pixel_id,
                            skill_id=row["skill_id"],
                            pixel_id=row["pixel_id"],
                            role_name=row["role_name"],
                            experience_level=resolved_experience,
                            skill_name=row["skill_name"],
                            skill_category=row["skill_category"],
                            skill_type=row.get("skill_type") or "Role-Specific",
                            skill_level=row.get("skill_level") or row["required_level"],
                            required_proficiency=int(row["required_proficiency"]),
                            source_type=row.get("source_type") or source_label,
                            market_frequency=row.get("market_frequency"),
                            confidence_score=row.get("confidence_score"),
                            market_evidence=row.get("market_evidence") or [],
                            validation_status="Needs Review",
                        )
                    )

            # 8. Platform Audit Activity Stream Entry (sanitized, PII-free)
            prov_data = response_payload.get("provenance") or {}
            prov_name = str(prov_data.get("provider", source_mode)).lower()
            model_name = str(prov_data.get("model", "unknown"))
            fb_used = bool(prov_data.get("fallback_used", False))
            fb_reason = prov_data.get("fallback_reason")

            db.add(
                DataChangeHistory(
                    entity_table="generated_frameworks",
                    entity_id=framework_pixel_id,
                    change_type=f"ai_generate_{prov_name}",
                    actor_user_id=created_by_user_id,
                    after_json={
                        "framework_pixel_id": framework_pixel_id,
                        "canonical_role": canonical_role,
                        "canonical_role_id": resolved_canonical_id,
                        "domain": resolved_domain,
                        "industry": resolved_industry,
                        "skills_count": len(validated_rows),
                        "provider": prov_name,
                        "model": model_name,
                        "fallback_used": fb_used,
                        "fallback_reason": fb_reason,
                        "company_scope": company_scope,
                        "persistence_status": "COMMITTED_POSTGRESQL",
                    },
                    reason=f"AI framework generated via {prov_name} ({model_name})"
                    + (f" [fallback from primary: {fb_reason}]" if fb_used and fb_reason else ""),
                )
            )

            # 9. Atomic Transaction Commit: committed before confirmation is returned
            db.commit()
            logger.info(
                "Successfully persisted AI framework artifacts for '%s' (pixel_id=%s, provider=%s, model=%s)",
                canonical_role,
                framework_pixel_id,
                prov_name,
                model_name,
            )
            return resolved_canonical_id
        except Exception as exc:
            db.rollback()
            logger.error("Failed to persist generated framework artifacts: %s", exc)
            raise
