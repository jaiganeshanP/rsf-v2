"""Automated Data-Quality Engine for RSF skills, roles, and mappings."""
from __future__ import annotations

import re
from typing import Any
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Category, JobRole, ProficiencyLevel, RoleSkillMapping, Skill


class QualityIssue(BaseModel):
    severity: str = Field(..., pattern="^(BLOCKER|WARNING|INFO)$")
    field: str
    code: str
    message: str
    details: dict[str, Any] | None = None


class QualityValidationResult(BaseModel):
    is_valid: bool
    quality_score: float = Field(..., ge=0.0, le=100.0)
    summary: str
    blocker_count: int
    warning_count: int
    info_count: int
    issues: list[QualityIssue]


class DataQualityValidator:
    """Performs real-time and batch validation on competencies, mappings, and taxonomies."""

    # Rule 1: Name normalization regex
    CONSECUTIVE_PUNCT_REGEX = re.compile(r"[-_/\\,;:]{2,}")
    NON_PRINTABLE_REGEX = re.compile(r"[^\x20-\x7E\u00A0-\uFFFF]")

    @classmethod
    def validate_name(cls, name: str | None, field_name: str = "name") -> list[QualityIssue]:
        issues: list[QualityIssue] = []
        if not name:
            issues.append(QualityIssue(
                severity="BLOCKER",
                field=field_name,
                code="EMPTY_NAME",
                message=f"{field_name.capitalize()} cannot be empty or whitespace.",
            ))
            return issues

        if name != name.strip():
            issues.append(QualityIssue(
                severity="BLOCKER",
                field=field_name,
                code="UNTRIMMED_WHITESPACE",
                message=f"{field_name.capitalize()} contains leading or trailing whitespace.",
            ))

        if cls.NON_PRINTABLE_REGEX.search(name):
            issues.append(QualityIssue(
                severity="BLOCKER",
                field=field_name,
                code="NON_PRINTABLE_CHARACTERS",
                message=f"{field_name.capitalize()} contains invalid non-printable characters.",
            ))

        if cls.CONSECUTIVE_PUNCT_REGEX.search(name):
            issues.append(QualityIssue(
                severity="WARNING",
                field=field_name,
                code="CONSECUTIVE_DELIMITERS",
                message=f"{field_name.capitalize()} contains consecutive delimiters which may impact search resolution.",
            ))

        if len(name) < 2:
            issues.append(QualityIssue(
                severity="BLOCKER",
                field=field_name,
                code="NAME_TOO_SHORT",
                message=f"{field_name.capitalize()} must be at least 2 characters long.",
            ))

        return issues

    @classmethod
    def validate_taxonomy(
        cls,
        db: Session,
        category: str | None,
        required_level: int | None = None,
        requirement_type: str | None = None,
        importance: str | None = None,
    ) -> list[QualityIssue]:
        issues: list[QualityIssue] = []

        if category:
            valid_cats = set(db.scalars(select(Category.name)).all()) | {
                "Technical", "Functional", "Behavioral", "Core", "Domain", "Professional"
            }
            if valid_cats and category not in valid_cats and category.lower() not in {c.lower() for c in valid_cats}:
                issues.append(QualityIssue(
                    severity="WARNING",
                    field="category",
                    code="NON_STANDARD_CATEGORY",
                    message=f"Category '{category}' is not in the approved standard categories taxonomy.",
                ))

        if required_level is not None:
            if not isinstance(required_level, int) or required_level < 1 or required_level > 5:
                issues.append(QualityIssue(
                    severity="BLOCKER",
                    field="required_level",
                    code="INVALID_PROFICIENCY_LEVEL",
                    message=f"Proficiency level {required_level} must be an integer between 1 and 5.",
                ))

        valid_types = {"Mandatory", "Preferred", "Optional", "Developmental", "Legacy only"}
        if requirement_type and requirement_type not in valid_types:
            issues.append(QualityIssue(
                severity="BLOCKER",
                field="requirement_type",
                code="INVALID_REQUIREMENT_TYPE",
                message=f"Requirement type '{requirement_type}' must be one of {sorted(valid_types)}.",
            ))

        valid_importance = {"Critical", "High", "Medium", "Low"}
        if importance and importance not in valid_importance:
            issues.append(QualityIssue(
                severity="WARNING",
                field="importance",
                code="INVALID_IMPORTANCE",
                message=f"Importance '{importance}' should be one of {sorted(valid_importance)}.",
            ))

        return issues

    @classmethod
    def validate_circular_prerequisites(
        cls,
        skill_id: str,
        related_skill_ids: list[str],
        parent_skill_id: str | None = None,
    ) -> list[QualityIssue]:
        issues: list[QualityIssue] = []
        if parent_skill_id:
            if parent_skill_id == skill_id:
                issues.append(QualityIssue(
                    severity="BLOCKER",
                    field="parent_skill_id",
                    code="CIRCULAR_SELF_PARENT",
                    message="Skill cannot designate itself as its parent.",
                ))
            if parent_skill_id in related_skill_ids:
                issues.append(QualityIssue(
                    severity="BLOCKER",
                    field="parent_skill_id",
                    code="PARENT_IN_RELATED",
                    message="Parent skill cannot simultaneously appear in related skills.",
                ))

        if skill_id in related_skill_ids:
            issues.append(QualityIssue(
                severity="BLOCKER",
                field="related_skills",
                code="CIRCULAR_SELF_RELATION",
                message="Skill cannot designate itself as a related prerequisite.",
            ))

        return issues

    @classmethod
    def validate_orphans(
        cls,
        db: Session,
        role_id: str | None,
        skill_id: str | None,
    ) -> list[QualityIssue]:
        issues: list[QualityIssue] = []
        if role_id and not db.get(JobRole, role_id):
            issues.append(QualityIssue(
                severity="BLOCKER",
                field="role_id",
                code="ORPHAN_ROLE_REFERENCE",
                message=f"Referenced role '{role_id}' does not exist in the active roles registry.",
            ))
        if skill_id and not db.get(Skill, skill_id):
            issues.append(QualityIssue(
                severity="BLOCKER",
                field="skill_id",
                code="ORPHAN_SKILL_REFERENCE",
                message=f"Referenced skill '{skill_id}' does not exist in the active skill library.",
            ))
        return issues

    @classmethod
    def calculate_score(cls, issues: list[QualityIssue]) -> float:
        """Calculates a normalized quality score between 0.0 and 100.0."""
        score = 100.0
        for issue in issues:
            if issue.severity == "BLOCKER":
                score -= 30.0
            elif issue.severity == "WARNING":
                score -= 10.0
            elif issue.severity == "INFO":
                score -= 2.0
        return max(0.0, min(100.0, round(score, 1)))

    @classmethod
    def validate_entity(
        cls,
        db: Session,
        entity_type: str,
        data: dict[str, Any],
    ) -> QualityValidationResult:
        issues: list[QualityIssue] = []

        if entity_type in ("skill", "competency"):
            issues.extend(cls.validate_name(data.get("name"), "name"))
            issues.extend(cls.validate_taxonomy(
                db,
                category=data.get("category"),
                required_level=data.get("required_level"),
            ))
            issues.extend(cls.validate_circular_prerequisites(
                skill_id=data.get("id") or "",
                related_skill_ids=data.get("related_skills") or [],
                parent_skill_id=data.get("parent_skill_id"),
            ))
        elif entity_type in ("role", "job_role"):
            issues.extend(cls.validate_name(data.get("job_title"), "job_title"))
            issues.extend(cls.validate_taxonomy(db, category=data.get("industry")))
        elif entity_type in ("mapping", "role_skill_mapping"):
            issues.extend(cls.validate_orphans(db, role_id=data.get("role_id"), skill_id=data.get("skill_id")))
            issues.extend(cls.validate_taxonomy(
                db,
                category=data.get("category"),
                required_level=data.get("required_level"),
                requirement_type=data.get("requirement_type"),
                importance=data.get("importance"),
            ))
        else:
            issues.extend(cls.validate_name(data.get("name") or data.get("title"), "name"))

        blockers = sum(1 for i in issues if i.severity == "BLOCKER")
        warnings = sum(1 for i in issues if i.severity == "WARNING")
        infos = sum(1 for i in issues if i.severity == "INFO")
        score = cls.calculate_score(issues)
        is_valid = blockers == 0

        summary = (
            f"Validation passed with quality score {score}/100."
            if is_valid
            else f"Validation failed with {blockers} blocking issues (score: {score}/100)."
        )

        return QualityValidationResult(
            is_valid=is_valid,
            quality_score=score,
            summary=summary,
            blocker_count=blockers,
            warning_count=warnings,
            info_count=infos,
            issues=issues,
        )
