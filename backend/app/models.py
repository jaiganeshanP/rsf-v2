from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

JSONType = JSON().with_variant(JSONB, "postgresql")


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    industry: Mapped[str] = mapped_column(String(255), nullable=False)
    industry_domain: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    departments: Mapped[list["Department"]] = relationship(back_populates="company")
    roles: Mapped[list["JobRole"]] = relationship(back_populates="company")


class Department(Base):
    __tablename__ = "departments"
    __table_args__ = (UniqueConstraint("company_id", "name", name="uq_departments_company_name"),)

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    company: Mapped["Company"] = relationship(back_populates="departments")
    roles: Mapped[list["JobRole"]] = relationship(back_populates="department")


class JobRole(Base):
    __tablename__ = "job_roles"
    __table_args__ = (
        Index("ix_job_roles_company_title", "company_id", "job_title"),
        Index("ix_job_roles_lower_title_company", func.lower(text("job_title")), "company_id"),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    department_id: Mapped[str] = mapped_column(
        ForeignKey("departments.id"), nullable=False, index=True
    )
    job_title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    job_family: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    career_level: Mapped[str] = mapped_column(String(64), nullable=False)
    industry: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    version_id: Mapped[int] = mapped_column(
        Integer, default=1, server_default="1", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    company: Mapped["Company"] = relationship(back_populates="roles")
    department: Mapped["Department"] = relationship(back_populates="roles")
    mappings: Mapped[list["RoleSkillMapping"]] = relationship(back_populates="role")


class Skill(Base):
    __tablename__ = "skills"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    category_slug: Mapped[str | None] = mapped_column(
        ForeignKey("categories.slug", ondelete="RESTRICT"), nullable=True, index=True
    )
    definition: Mapped[str] = mapped_column(Text, nullable=False)
    skill_type: Mapped[str] = mapped_column(String(255), nullable=False)
    version_id: Mapped[int] = mapped_column(
        Integer, default=1, server_default="1", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    mappings: Mapped[list["RoleSkillMapping"]] = relationship(back_populates="skill")


class VFramework(Base):
    __tablename__ = "v_framework"
    __table_args__ = {"extend_existing": True}

    pixel_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    company_id: Mapped[str] = mapped_column(String(32), nullable=False)
    department_id: Mapped[str] = mapped_column(String(32), nullable=False)
    role_id: Mapped[str] = mapped_column(String(32), nullable=False)
    skill_id: Mapped[str] = mapped_column(String(32), nullable=False)
    industry: Mapped[str] = mapped_column(String(255), nullable=False)
    required_level: Mapped[int] = mapped_column(Integer, nullable=False)
    requirement_type: Mapped[str] = mapped_column(String(64), nullable=False)
    importance: Mapped[str] = mapped_column(String(32), nullable=False)
    lifecycle_status: Mapped[str] = mapped_column(String(32), nullable=False)
    skill_trend: Mapped[str] = mapped_column(String(32), nullable=False)
    demand_direction: Mapped[str] = mapped_column(String(32), nullable=False)
    observation_period: Mapped[str] = mapped_column(String(64), nullable=False)
    trend_rationale: Mapped[str] = mapped_column(Text, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    evidence_status: Mapped[str] = mapped_column(String(32), nullable=False)
    approval_status: Mapped[str] = mapped_column(String(32), nullable=False)
    archived_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    archive_reason_category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    archive_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    review_flag: Mapped[bool] = mapped_column(Boolean, nullable=False)
    version_id: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ProficiencyLevel(Base):
    __tablename__ = "proficiency_levels"

    level: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    descriptor: Mapped[str] = mapped_column(Text, nullable=False)
    source_level_id: Mapped[str | None] = mapped_column(String(32), nullable=True)


class RoleSkillMapping(Base):
    __tablename__ = "role_skill_mappings"
    __table_args__ = (
        UniqueConstraint("company_id", "role_id", "skill_id", name="uq_mapping_company_role_skill"),
        CheckConstraint("required_level BETWEEN 1 AND 5", name="ck_mapping_required_level"),
        CheckConstraint(
            "lifecycle_status IN ('Active', 'Archived')",
            name="ck_mapping_lifecycle_status",
        ),
        CheckConstraint(
            "(lifecycle_status = 'Archived' AND skill_trend = 'Archived') "
            "OR (lifecycle_status = 'Active' AND skill_trend IN ('Current', 'Emerging', 'Declining'))",
            name="ck_mapping_lifecycle_trend_sync",
        ),
        Index("ix_rsm_company_role_status", "company_id", "role_id", "lifecycle_status"),
    )

    pixel_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    department_id: Mapped[str] = mapped_column(
        ForeignKey("departments.id"), nullable=False, index=True
    )
    role_id: Mapped[str] = mapped_column(ForeignKey("job_roles.id"), nullable=False, index=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id"), nullable=False, index=True)
    industry: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    required_level: Mapped[int] = mapped_column(
        ForeignKey("proficiency_levels.level"), nullable=False
    )
    requirement_type: Mapped[str] = mapped_column(String(64), nullable=False)
    importance: Mapped[str] = mapped_column(String(32), nullable=False)
    lifecycle_status: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    skill_trend: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    demand_direction: Mapped[str] = mapped_column(String(32), nullable=False)
    observation_period: Mapped[str] = mapped_column(String(64), nullable=False)
    trend_rationale: Mapped[str] = mapped_column(Text, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    evidence_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="Unverified", server_default="Unverified"
    )
    approval_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="Published", server_default="Published"
    )
    archived_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    archive_reason_category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    archive_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    review_flag: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    version_id: Mapped[int] = mapped_column(
        Integer, default=1, server_default="1", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    role: Mapped["JobRole"] = relationship(back_populates="mappings")
    skill: Mapped["Skill"] = relationship(back_populates="mappings")
    level_info: Mapped["ProficiencyLevel"] = relationship()


class PixelIdCrosswalk(Base):
    __tablename__ = "pixel_id_crosswalk"
    __table_args__ = (
        UniqueConstraint("old_role_skill_id", "pixel_id", name="uq_crosswalk_old_rs_pixel"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    old_role_skill_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    old_framework_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    pixel_id: Mapped[str] = mapped_column(
        ForeignKey("role_skill_mappings.pixel_id"), nullable=False, index=True
    )
    role_id: Mapped[str] = mapped_column(ForeignKey("job_roles.id"), nullable=False)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id"), nullable=False)
    lifecycle_status: Mapped[str] = mapped_column(String(32), nullable=False)
    where_it_appears: Mapped[str] = mapped_column(String(255), nullable=False)


class MappingLifecycleEvent(Base):
    __tablename__ = "mapping_lifecycle_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pixel_id: Mapped[str] = mapped_column(
        ForeignKey("role_skill_mappings.pixel_id"), nullable=False, index=True
    )
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(32), nullable=False)
    actor_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    reason_category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    previous_trend: Mapped[str] = mapped_column(String(32), nullable=False)
    previous_requirement_type: Mapped[str] = mapped_column(String(64), nullable=False)
    previous_level: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class FCPRProvisional(Base):
    __tablename__ = "fcpr_provisional"
    __table_args__ = (
        UniqueConstraint("role_id", "function_id", "task_id", name="uq_fcpr_role_func_task"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_id: Mapped[str] = mapped_column(ForeignKey("job_roles.id"), nullable=False, index=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    function_id: Mapped[str] = mapped_column(String(64), nullable=False)
    function_text: Mapped[str] = mapped_column(Text, nullable=False)
    task_id: Mapped[str] = mapped_column(String(64), nullable=False)
    task_text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(255), nullable=False)


class RoleResponsibility(Base):
    __tablename__ = "role_responsibilities"
    __table_args__ = (
        UniqueConstraint("responsibility_uid", name="uq_role_responsibilities_uid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    responsibility_uid: Mapped[str] = mapped_column(String(64), nullable=False)
    role_id: Mapped[str] = mapped_column(ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False, index=True)
    company_id: Mapped[str | None] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=True, index=True)
    function_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    task_statement: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(64), nullable=False, default="fcpr_provisional", server_default="fcpr_provisional")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class TrendTaxonomy(Base):
    __tablename__ = "trend_taxonomy"

    trend: Mapped[str] = mapped_column(String(32), primary_key=True)
    meaning: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_needed: Mapped[str] = mapped_column(Text, nullable=False)
    displayed_in_framework: Mapped[bool] = mapped_column(Boolean, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class TrendChange(Base):
    __tablename__ = "trend_changes"
    __table_args__ = (UniqueConstraint("pixel_id", name="uq_trend_changes_pixel_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pixel_id: Mapped[str] = mapped_column(
        ForeignKey("role_skill_mappings.pixel_id"), nullable=False, index=True
    )
    role_name: Mapped[str] = mapped_column(String(255), nullable=False)
    skill_name: Mapped[str] = mapped_column(String(255), nullable=False)
    industry: Mapped[str] = mapped_column(String(255), nullable=False)
    trend_previous: Mapped[str] = mapped_column(String(32), nullable=False)
    trend_current: Mapped[str] = mapped_column(String(32), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)


class TrendExample(Base):
    __tablename__ = "trend_examples"
    __table_args__ = (
        UniqueConstraint(
            "trend", "industry", "role_name", "skill_name", name="uq_trend_example_key"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    trend: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    industry: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    role_name: Mapped[str] = mapped_column(String(255), nullable=False)
    skill_name: Mapped[str] = mapped_column(String(255), nullable=False)
    required_level_label: Mapped[str] = mapped_column(String(64), nullable=False)
    requirement_type: Mapped[str] = mapped_column(String(64), nullable=False)
    why: Mapped[str] = mapped_column(Text, nullable=False)


class ImportRun(Base):
    __tablename__ = "import_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    source_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    reconciliation_json: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    imported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class MarketSource(Base):
    __tablename__ = "market_sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    source_type: Mapped[str] = mapped_column(String(64), nullable=False)
    license_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    postings: Mapped[list["MarketJobPosting"]] = relationship(back_populates="source")


class MarketJobPosting(Base):
    __tablename__ = "market_job_postings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("market_sources.id"), nullable=False, index=True
    )
    external_posting_id: Mapped[str] = mapped_column(String(255), nullable=False)
    dedup_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    canonical_role: Mapped[str] = mapped_column(String(512), nullable=False, index=True)
    domain: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    industry: Mapped[str] = mapped_column(String(512), nullable=False, index=True)
    geography: Mapped[str] = mapped_column(String(1024), nullable=False, index=True)
    posted_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    raw_title: Mapped[str] = mapped_column(String(1024), nullable=False)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    jd_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    quality_confidence_avg: Mapped[float | None] = mapped_column(Float, nullable=True)
    quality_breakdown_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    source: Mapped["MarketSource"] = relationship(back_populates="postings")
    skills: Mapped[list["MarketPostingSkill"]] = relationship(
        back_populates="posting", cascade="all, delete-orphan"
    )


class MarketPostingSkill(Base):
    __tablename__ = "market_posting_skills"
    __table_args__ = (
        UniqueConstraint("posting_id", "skill_name_normalized", name="uq_posting_skill_norm"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    posting_id: Mapped[int] = mapped_column(
        ForeignKey("market_job_postings.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_name_normalized: Mapped[str] = mapped_column(String(255), nullable=False, index=True)

    posting: Mapped["MarketJobPosting"] = relationship(back_populates="skills")


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "role IN ('platform_admin', 'super_admin', 'org_admin', 'hr_admin', 'dept_head', 'manager', 'employee', 'expert', 'executive', 'analyst')",
            name="ck_users_role",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    company_id: Mapped[str | None] = mapped_column(
        ForeignKey("companies.id"), nullable=True, index=True
    )
    employee_id: Mapped[str | None] = mapped_column(
        ForeignKey("employees.id", ondelete="SET NULL"), nullable=True, index=True
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
    email_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    password_changed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    token_version: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1, server_default="1"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class SecurityToken(Base):
    __tablename__ = "security_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    token_type: Mapped[str] = mapped_column(
        String(32), nullable=False, default="password_reset", server_default="password_reset", index=True
    )
    target_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_invalidated: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default="false", nullable=False
    )
    ip_address: Mapped[str | None] = mapped_column(String(64), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(255), nullable=True)

    user: Mapped["User"] = relationship()


class IdempotencyRecord(Base):
    __tablename__ = "idempotency_records"

    idempotency_key: Mapped[str] = mapped_column(String(64), primary_key=True)
    tenant_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    endpoint: Mapped[str] = mapped_column(String(255), nullable=False)
    request_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    response_status: Mapped[int | None] = mapped_column(Integer, nullable=True)
    response_body: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(32), default="PROCESSING", server_default="PROCESSING", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )


class EmailNotification(Base):
    __tablename__ = "email_notifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    recipient_email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    recipient_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    email_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    template_name: Mapped[str] = mapped_column(String(64), nullable=False)
    delivery_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="queued", server_default="queued", index=True
    )
    provider_name: Mapped[str] = mapped_column(
        String(32), nullable=False, default="smtp", server_default="smtp"
    )
    provider_message_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)
    max_attempts: Mapped[int] = mapped_column(Integer, default=3, server_default="3", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    attempted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    failure_category: Mapped[str | None] = mapped_column(String(64), nullable=True)
    error_detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_testing_mode: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default="false", nullable=False
    )
    dedup_key: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    retention_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AuthRateLimit(Base):
    __tablename__ = "auth_rate_limits"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scope_key: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    window_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    attempt_count: Mapped[int] = mapped_column(Integer, default=1, server_default="1", nullable=False)
    blocked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class GeneratedFramework(Base):
    __tablename__ = "generated_frameworks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pixel_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    role_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    domain: Mapped[str] = mapped_column(String(255), nullable=False)
    industry: Mapped[str] = mapped_column(String(255), nullable=False)
    geography: Mapped[str] = mapped_column(String(255), nullable=False)
    observation_start: Mapped[date] = mapped_column(Date, nullable=False)
    observation_end: Mapped[date] = mapped_column(Date, nullable=False)
    approval_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source_mode: Mapped[str] = mapped_column(String(32), nullable=False)
    created_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )
    canonical_role_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    response_json: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ValidatedRoleSkill(Base):
    __tablename__ = "validated_role_skills"
    __table_args__ = (
        CheckConstraint("required_proficiency BETWEEN 1 AND 5", name="ck_vrs_proficiency"),
        UniqueConstraint("framework_pixel_id", "pixel_id", name="uq_vrs_fw_pixel"),
        Index("ix_vrs_fw_pixel_id", "framework_pixel_id"),
        Index("ix_vrs_skill_id", "skill_id"),
        Index("ix_vrs_pixel_id", "pixel_id"),
        Index("ix_vrs_role_name", "role_name"),
        Index("ix_vrs_skill_name", "skill_name"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    framework_pixel_id: Mapped[str] = mapped_column(
        ForeignKey("generated_frameworks.pixel_id", ondelete="CASCADE"),
        nullable=False,
    )
    skill_id: Mapped[str] = mapped_column(String(64), nullable=False)
    pixel_id: Mapped[str] = mapped_column(String(64), nullable=False)
    role_name: Mapped[str] = mapped_column(String(255), nullable=False)
    experience_level: Mapped[str] = mapped_column(
        String(32), nullable=False, default="Experienced", server_default="Experienced"
    )
    skill_name: Mapped[str] = mapped_column(String(255), nullable=False)
    skill_category: Mapped[str] = mapped_column(String(255), nullable=False)
    skill_type: Mapped[str] = mapped_column(
        String(64), nullable=False, default="Role-Specific", server_default="Role-Specific"
    )
    skill_level: Mapped[str] = mapped_column(String(64), nullable=False)
    required_proficiency: Mapped[int] = mapped_column(Integer, nullable=False)
    source_type: Mapped[str] = mapped_column(String(64), nullable=False)
    market_frequency: Mapped[float | None] = mapped_column(Float, nullable=True)
    confidence_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    market_evidence: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    validation_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="Validated", server_default="Validated"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class Employee(Base):
    __tablename__ = "employees"
    __table_args__ = (
        Index("ix_employees_company_dept_mgr", "company_id", "department_id", "manager_id"),
        UniqueConstraint("company_id", "email", name="uq_employees_company_email"),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    department_id: Mapped[str] = mapped_column(
        ForeignKey("departments.id"), nullable=False, index=True
    )
    role_id: Mapped[str] = mapped_column(ForeignKey("job_roles.id"), nullable=False, index=True)
    manager_id: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    is_synthetic_demo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
    availability_status: Mapped[str] = mapped_column(
        String(64), nullable=False, default="Available", server_default="Available"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class EmployeeSkillAssessment(Base):
    __tablename__ = "employee_skill_assessments"
    __table_args__ = (
        CheckConstraint("assessed_level BETWEEN 1 AND 5", name="ck_assessment_level"),
        CheckConstraint(
            "provenance IN ('Validated', 'Manager assessed', 'Self-assessed', 'Unknown')",
            name="ck_assessment_provenance",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    assessment_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id"), nullable=False, index=True
    )
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id"), nullable=False, index=True)
    assessed_level: Mapped[int] = mapped_column(Integer, nullable=False)
    provenance: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    assessed_on: Mapped[date] = mapped_column(Date, nullable=False)
    assessor_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    assessor_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    evidence: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_system: Mapped[str] = mapped_column(String(64), nullable=False)
    source_key: Mapped[str | None] = mapped_column(String(128), unique=True, nullable=True)
    is_synthetic_demo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )


class EmployeeSkillHistory(Base):
    __tablename__ = "employee_skill_history"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    previous_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    new_level: Mapped[int] = mapped_column(Integer, nullable=False)
    change_source: Mapped[str] = mapped_column(String(64), nullable=False)
    evidence_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    evidence_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    effective_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    employee: Mapped["Employee"] = relationship()
    skill: Mapped["Skill"] = relationship()


class FrameworkApproval(Base):
    __tablename__ = "framework_approvals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    approval_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    framework_pixel_id: Mapped[str] = mapped_column(
        ForeignKey("generated_frameworks.pixel_id"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    reviewed_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )
    decision_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    decided_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


# ---------------------------------------------------------------------------
# Global Intelligence & Automated Web Data Collection Engine (17 Models)
# ---------------------------------------------------------------------------


class Country(Base):
    __tablename__ = "countries"

    code: Mapped[str] = mapped_column(String(8), primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    region: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    default_language: Mapped[str] = mapped_column(String(16), nullable=False, default="en")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Language(Base):
    __tablename__ = "languages"

    code: Mapped[str] = mapped_column(String(16), primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    native_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Category(Base):
    __tablename__ = "categories"

    slug: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class DataSource(Base):
    __tablename__ = "data_sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    domain: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    base_url: Mapped[str] = mapped_column(String(512), nullable=False)
    country_code: Mapped[str] = mapped_column(
        ForeignKey("countries.code"), nullable=False, index=True
    )
    language_code: Mapped[str] = mapped_column(
        ForeignKey("languages.code"), nullable=False, index=True
    )
    category_slug: Mapped[str] = mapped_column(
        ForeignKey("categories.slug"), nullable=False, index=True
    )
    website_type: Mapped[str] = mapped_column(String(64), nullable=False, default="public_web")
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="MANUAL_REVIEW", server_default="MANUAL_REVIEW", index=True
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false", index=True
    )
    collection_method: Mapped[str] = mapped_column(
        String(32), nullable=False, default="html_parser", index=True
    )
    data_type: Mapped[str] = mapped_column(
        String(64), nullable=False, default="job_postings", index=True
    )
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=5, server_default="5")
    crawl_frequency: Mapped[str] = mapped_column(
        String(32), nullable=False, default="weekly", server_default="weekly"
    )
    custom_interval_hours: Mapped[int | None] = mapped_column(Integer, nullable=True)
    next_scheduled_crawl: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, index=True
    )
    last_successful_crawl: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, index=True
    )
    reliability_tier: Mapped[str] = mapped_column(
        String(32), nullable=False, default="standard", server_default="standard"
    )
    retention_days: Mapped[int] = mapped_column(
        Integer, nullable=False, default=180, server_default="180"
    )
    pii_minimization_enabled: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
    connector_type: Mapped[str | None] = mapped_column(
        String(64), nullable=True, default="html_selector", server_default="html_selector"
    )
    feed_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    api_endpoint: Mapped[str | None] = mapped_column(String(512), nullable=True)
    api_headers_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True, default=dict)
    api_query_params_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True, default=dict)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False, index=True
    )

    permission: Mapped["SourcePermission | None"] = relationship(
        back_populates="source", uselist=False, cascade="all, delete-orphan"
    )
    crawler_config: Mapped["CrawlerConfiguration | None"] = relationship(
        back_populates="source", uselist=False, cascade="all, delete-orphan"
    )
    health: Mapped["SourceHealth | None"] = relationship(
        back_populates="source", uselist=False, cascade="all, delete-orphan"
    )
    extraction_rules: Mapped[list["ExtractionRule"]] = relationship(
        back_populates="source", cascade="all, delete-orphan"
    )
    crawl_jobs: Mapped[list["CrawlJob"]] = relationship(
        back_populates="source", cascade="all, delete-orphan"
    )


class SourcePermission(Base):
    __tablename__ = "source_permissions"
    __table_args__ = (
        CheckConstraint(
            "permission_status IN ('APPROVED_PUBLIC', 'APPROVED_WITH_RESTRICTIONS', 'AUTHORIZATION_REQUIRED', 'MANUAL_REVIEW', 'BLOCKED', 'REJECTED', 'DISABLED')",
            name="ck_source_permission_status",
        ),
        Index("ix_source_permissions_status", "permission_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    permission_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="MANUAL_REVIEW", server_default="MANUAL_REVIEW"
    )
    robots_txt_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    robots_txt_status: Mapped[str] = mapped_column(String(32), nullable=False, default="not_checked")
    robots_allowed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    crawl_delay_seconds: Mapped[float] = mapped_column(Float, nullable=False, default=5.0)
    requests_per_minute: Mapped[int] = mapped_column(Integer, nullable=False, default=12)
    tos_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    privacy_requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
    data_licensing: Mapped[str | None] = mapped_column(String(128), nullable=True)
    requires_login: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    has_paywall: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    has_captcha: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    has_anti_bot: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    public_access_available: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    domain_allowlist_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by: Mapped[str | None] = mapped_column(String(128), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    review_decision: Mapped[str | None] = mapped_column(String(64), nullable=True)
    evaluated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    source: Mapped["DataSource"] = relationship(back_populates="permission")


class CrawlerConfiguration(Base):
    __tablename__ = "crawler_configurations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    crawler_engine: Mapped[str] = mapped_column(String(32), nullable=False, default="html_parser")
    user_agent: Mapped[str] = mapped_column(
        String(255), nullable=False, default="RoleSkillFrameworkBot/1.0"
    )
    respect_robots_txt: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    max_pages_per_run: Mapped[int] = mapped_column(Integer, nullable=False, default=10)
    max_depth: Mapped[int] = mapped_column(Integer, nullable=False, default=2)
    timeout_seconds: Mapped[float] = mapped_column(Float, nullable=False, default=15.0)
    request_delay_seconds: Mapped[float] = mapped_column(Float, nullable=False, default=2.0)
    pagination_selector: Mapped[str | None] = mapped_column(String(255), nullable=True)
    next_page_pattern: Mapped[str | None] = mapped_column(String(255), nullable=True)
    sitemap_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    use_sitemap: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    stay_within_domain: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    encrypted_credentials: Mapped[str | None] = mapped_column(Text, nullable=True)
    credential_hint: Mapped[str | None] = mapped_column(String(64), nullable=True)
    custom_headers_masked: Mapped[dict[str, str]] = mapped_column(
        JSONType, nullable=False, default=dict
    )
    is_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    source: Mapped["DataSource"] = relationship(back_populates="crawler_config")


class ExtractionRule(Base):
    __tablename__ = "extraction_rules"
    __table_args__ = (
        UniqueConstraint("source_id", "version", name="uq_extraction_rule_source_version"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    rule_name: Mapped[str] = mapped_column(String(128), nullable=False)
    target_type: Mapped[str] = mapped_column(String(64), nullable=False, default="job_posting")
    item_selector: Mapped[str] = mapped_column(String(255), nullable=False)
    field_selectors_json: Mapped[dict[str, str]] = mapped_column(
        JSONType, nullable=False, default=dict
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, index=True)
    success_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failure_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_by_system: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    approved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    source: Mapped["DataSource"] = relationship(back_populates="extraction_rules")


class CrawlJob(Base):
    __tablename__ = "crawl_jobs"
    __table_args__ = (
        CheckConstraint(
            "status IN ('QUEUED', 'RUNNING', 'SUCCEEDED', 'COMPLETED', 'COMPLETED_WITH_WARNINGS', 'NEEDS_REVIEW', 'BLOCKED_BY_POLICY', 'HTTP_403_ACCESS_DENIED', 'HTTP_429_RATE_LIMITED', 'SOURCE_INACTIVE', 'MANUAL_REVIEW', 'NETWORK_ERROR', 'EXTRACTION_FAILED', 'FAILED', 'CANCELLED')",
            name="ck_crawl_job_status",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    job_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    trigger_type: Mapped[str] = mapped_column(String(32), nullable=False, default="manual")
    celery_task_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    crawler_used: Mapped[str] = mapped_column(String(32), nullable=False, default="html_parser")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="QUEUED", index=True)
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    scheduled_for: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    pages_discovered: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    pages_fetched: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    records_extracted: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    records_validated: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    duplicates_found: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    max_retries: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    error_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    failure_stage: Mapped[str | None] = mapped_column(String(32), nullable=True)
    extraction_strategy_used: Mapped[str | None] = mapped_column(String(64), nullable=True)
    http_status: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_status_at_start: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source_active_at_start: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    policy_decision: Mapped[str | None] = mapped_column(String(64), nullable=True)
    policy_evidence: Mapped[str | None] = mapped_column(Text, nullable=True)
    retry_eligible: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    retry_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    diagnostics_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True, default=dict)
    cancelled_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    source: Mapped["DataSource"] = relationship(back_populates="crawl_jobs")


class CrawlPage(Base):
    __tablename__ = "crawl_pages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    crawl_job_id: Mapped[int] = mapped_column(
        ForeignKey("crawl_jobs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    url: Mapped[str] = mapped_column(String(1024), nullable=False)
    canonical_url: Mapped[str] = mapped_column(String(1024), nullable=False, index=True)
    http_status: Mapped[int] = mapped_column(Integer, nullable=False, default=200)
    content_type: Mapped[str] = mapped_column(String(128), nullable=False, default="text/html")
    language_detected: Mapped[str | None] = mapped_column(String(16), nullable=True)
    title: Mapped[str | None] = mapped_column(String(512), nullable=True)
    raw_html_excerpt: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    dom_signature_json: Mapped[dict[str, Any]] = mapped_column(
        JSONType, nullable=False, default=dict
    )
    dom_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False, default=dict)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )


class ExtractedRecord(Base):
    __tablename__ = "extracted_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    record_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    crawl_job_id: Mapped[int] = mapped_column(
        ForeignKey("crawl_jobs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    crawl_page_id: Mapped[int] = mapped_column(
        ForeignKey("crawl_pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    canonical_url: Mapped[str] = mapped_column(String(1024), nullable=False, index=True)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    dedup_signature: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    extraction_method: Mapped[str] = mapped_column(String(64), nullable=False)
    ai_provider_used: Mapped[str | None] = mapped_column(String(64), nullable=True)
    raw_payload_json: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False, default=dict)
    raw_text_excerpt: Mapped[str] = mapped_column(Text, nullable=False)
    missing_fields_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    is_duplicate: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false", index=True
    )
    duplicate_of_record_id: Mapped[int | None] = mapped_column(
        ForeignKey("extracted_records.id"), nullable=True
    )
    is_potentially_outdated: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    collected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )
    last_verified_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ExtractedEntity(Base):
    __tablename__ = "extracted_entities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    record_id: Mapped[int] = mapped_column(
        ForeignKey("extracted_records.id", ondelete="CASCADE"), nullable=False, index=True
    )
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    raw_value: Mapped[str] = mapped_column(String(512), nullable=False)
    normalized_value: Mapped[str | None] = mapped_column(String(512), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    evidence_span: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_inferred: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class NormalizedData(Base):
    __tablename__ = "normalized_data"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    record_id: Mapped[int] = mapped_column(
        ForeignKey("extracted_records.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    canonical_role: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    raw_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    normalized_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    raw_company: Mapped[str | None] = mapped_column(String(255), nullable=True)
    normalized_company: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    raw_country: Mapped[str | None] = mapped_column(String(128), nullable=True)
    normalized_country: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    raw_location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    normalized_location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    posted_date: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    date_is_valid: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    normalized_skills_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    keywords_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    categories_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    pii_redacted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    validation_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="Validated", index=True
    )
    validation_errors_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    remote_status: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    employment_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    salary_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True, default=dict)
    industry: Mapped[str | None] = mapped_column(String(128), nullable=True)
    domain: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    specialization: Mapped[str | None] = mapped_column(String(255), nullable=True)
    role_family: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    job_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    required_skills_json: Mapped[list[str] | None] = mapped_column(JSONType, nullable=True, default=list)
    preferred_skills_json: Mapped[list[str] | None] = mapped_column(JSONType, nullable=True, default=list)
    technologies_json: Mapped[list[str] | None] = mapped_column(JSONType, nullable=True, default=list)
    experience_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    experience_max: Mapped[float | None] = mapped_column(Float, nullable=True)
    education: Mapped[str | None] = mapped_column(String(255), nullable=True)
    salary_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    salary_max: Mapped[float | None] = mapped_column(Float, nullable=True)
    currency: Mapped[str | None] = mapped_column(String(16), nullable=True)
    application_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    source_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    extraction_method: Mapped[str | None] = mapped_column(String(64), nullable=True)
    responsibilities_json: Mapped[list[str] | None] = mapped_column(JSONType, nullable=True, default=list)
    external_posting_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    promoted_posting_id: Mapped[int | None] = mapped_column(
        ForeignKey("market_job_postings.id", ondelete="SET NULL"), nullable=True
    )
    normalized_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class DataQuality(Base):
    __tablename__ = "data_quality"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    record_id: Mapped[int] = mapped_column(
        ForeignKey("extracted_records.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    completeness_score: Mapped[float] = mapped_column(Float, nullable=False)
    validity_score: Mapped[float] = mapped_column(Float, nullable=False)
    reliability_score: Mapped[float] = mapped_column(Float, nullable=False)
    freshness_score: Mapped[float] = mapped_column(Float, nullable=False)
    verification_score: Mapped[float] = mapped_column(Float, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    is_factual_accuracy_claim: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    confidence_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    provenance_json: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False, default=dict)
    scored_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class SourceHealth(Base):
    __tablename__ = "source_health"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    health_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="UNKNOWN", index=True
    )
    consecutive_failures: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_http_status: Mapped[int | None] = mapped_column(Integer, nullable=True)
    last_dom_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    last_dom_signature_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    avg_completeness: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    validation_rate: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    error_rate: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    connectivity_health: Mapped[str | None] = mapped_column(
        String(32), nullable=True, default="HEALTHY", server_default="HEALTHY"
    )
    http_health: Mapped[str | None] = mapped_column(
        String(32), nullable=True, default="HEALTHY", server_default="HEALTHY"
    )
    content_health: Mapped[str | None] = mapped_column(
        String(32), nullable=True, default="HEALTHY", server_default="HEALTHY"
    )
    extraction_health: Mapped[str | None] = mapped_column(
        String(32), nullable=True, default="HEALTHY", server_default="HEALTHY"
    )
    validation_health: Mapped[str | None] = mapped_column(
        String(32), nullable=True, default="HEALTHY", server_default="HEALTHY"
    )
    persistence_health: Mapped[str | None] = mapped_column(
        String(32), nullable=True, default="HEALTHY", server_default="HEALTHY"
    )
    failure_stage: Mapped[str | None] = mapped_column(String(32), nullable=True)
    health_breakdown_json: Mapped[dict[str, Any] | None] = mapped_column(
        JSONType, nullable=True, default=dict, server_default=func.text("'{}'::jsonb")
    )
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_success_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_failure_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    corrective_action: Mapped[str | None] = mapped_column(Text, nullable=True)

    source: Mapped["DataSource"] = relationship(back_populates="health")


class CrawlLog(Base):
    __tablename__ = "crawl_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[int | None] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=True, index=True
    )
    crawl_job_id: Mapped[int | None] = mapped_column(
        ForeignKey("crawl_jobs.id", ondelete="CASCADE"), nullable=True, index=True
    )
    level: Mapped[str] = mapped_column(String(16), nullable=False, default="INFO", index=True)
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    suggested_action: Mapped[str | None] = mapped_column(Text, nullable=True)
    context_json: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )


class ReviewQueue(Base):
    __tablename__ = "review_queue"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    review_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    crawl_job_id: Mapped[int | None] = mapped_column(
        ForeignKey("crawl_jobs.id", ondelete="SET NULL"), nullable=True
    )
    review_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="PENDING", index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    previous_structure_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    current_structure_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    changed_elements_json: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    suggested_rule_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    sample_test_result_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )
    reviewed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolution_note: Mapped[str | None] = mapped_column(Text, nullable=True)


class DataChangeHistory(Base):
    __tablename__ = "data_change_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[int | None] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=True, index=True
    )
    entity_table: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    change_type: Mapped[str] = mapped_column(String(32), nullable=False)
    actor_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    before_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    after_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )


class TaxonomyDomain(Base):
    __tablename__ = "taxonomy_domains"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_custom: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    roles: Mapped[list["TaxonomyRole"]] = relationship(
        back_populates="domain", cascade="all, delete-orphan"
    )


class TaxonomyRole(Base):
    __tablename__ = "taxonomy_roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    domain_id: Mapped[int] = mapped_column(
        ForeignKey("taxonomy_domains.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    default_industry: Mapped[str] = mapped_column(
        String(255), nullable=False, default="Information Technology Services"
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_custom: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    domain: Mapped["TaxonomyDomain"] = relationship(back_populates="roles")
    stacks: Mapped[list["TaxonomyTechStack"]] = relationship(
        back_populates="role", cascade="all, delete-orphan"
    )


class TaxonomyTechStack(Base):
    __tablename__ = "taxonomy_tech_stacks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(
        ForeignKey("taxonomy_roles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    skills_json: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    experience_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_custom: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    role: Mapped["TaxonomyRole"] = relationship(back_populates="stacks")


class MasterTermMapping(Base):
    __tablename__ = "master_term_mappings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mapping_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    source_term: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    target_term: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    updated_by_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class DataImportBatch(Base):
    __tablename__ = "data_import_batches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    batch_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    dataset_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    company_id: Mapped[str | None] = mapped_column(ForeignKey("companies.id"), nullable=True, index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_format: Mapped[str] = mapped_column(String(16), nullable=False)
    overwrite_existing: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    uploaded_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    uploaded_by_email: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="PREVIEW", index=True)
    total_rows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    valid_rows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    duplicate_rows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_rows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    inserted_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    updated_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    parsed_rows_json: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    errors_json: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    rollback_snapshot_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )
    committed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    rolled_back_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class UniversalIndustry(Base):
    __tablename__ = "universal_industries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    icon: Mapped[str | None] = mapped_column(String(64), nullable=True)
    is_custom: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    domains: Mapped[list["UniversalDomain"]] = relationship(
        back_populates="industry", cascade="all, delete-orphan"
    )


class UniversalDomain(Base):
    __tablename__ = "universal_domains"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    industry_id: Mapped[int] = mapped_column(
        ForeignKey("universal_industries.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    category: Mapped[str | None] = mapped_column(String(128), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_custom: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    industry: Mapped["UniversalIndustry"] = relationship(back_populates="domains")
    roles: Mapped[list["UniversalRole"]] = relationship(
        back_populates="domain", cascade="all, delete-orphan"
    )


class UniversalRole(Base):
    __tablename__ = "universal_roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    domain_id: Mapped[int] = mapped_column(
        ForeignKey("universal_domains.id", ondelete="CASCADE"), nullable=False, index=True
    )
    canonical_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    role_family: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    default_industry: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    pathway_type: Mapped[str] = mapped_column(
        String(64), nullable=False, default="individual_contributor"
    )
    aliases_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    responsibilities_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    key_tools_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    typical_experience_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    typical_experience_max: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_custom: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    domain: Mapped["UniversalDomain"] = relationship(back_populates="roles")
    specializations: Mapped[list["UniversalSpecialization"]] = relationship(
        back_populates="role", cascade="all, delete-orphan"
    )
    career_levels: Mapped[list["UniversalCareerLevel"]] = relationship(
        back_populates="role", cascade="all, delete-orphan"
    )
    skills: Mapped[list["UniversalSkill"]] = relationship(
        back_populates="role", cascade="all, delete-orphan"
    )
    learning_stages: Mapped[list["UniversalLearningStage"]] = relationship(
        back_populates="role", cascade="all, delete-orphan"
    )


class UniversalSpecialization(Base):
    __tablename__ = "universal_specializations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(
        ForeignKey("universal_roles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    badge: Mapped[str | None] = mapped_column(String(64), nullable=True)
    key_technologies_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    is_custom: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    role: Mapped["UniversalRole"] = relationship(back_populates="specializations")


class UniversalCareerLevel(Base):
    __tablename__ = "universal_career_levels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(
        ForeignKey("universal_roles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    level_number: Mapped[int] = mapped_column(Integer, nullable=False)
    level_name: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    typical_years_range: Mapped[str] = mapped_column(String(64), nullable=False)
    responsibilities_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    decision_making: Mapped[str | None] = mapped_column(Text, nullable=True)
    practical_examples_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    qualifications_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    certifications_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    tools_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    progression_requirements_json: Mapped[list[str]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    assessment_criteria_json: Mapped[list[str]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    role: Mapped["UniversalRole"] = relationship(back_populates="career_levels")


class UniversalSkill(Base):
    __tablename__ = "universal_skills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    skill_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    canonical_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    aliases_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    definition: Mapped[str] = mapped_column(Text, nullable=False)
    industry: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    domain: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    role_id: Mapped[int | None] = mapped_column(
        ForeignKey("universal_roles.id", ondelete="CASCADE"), nullable=True, index=True
    )
    role_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    specialization_id: Mapped[int | None] = mapped_column(
        ForeignKey("universal_specializations.id", ondelete="SET NULL"), nullable=True, index=True
    )
    specialization_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    career_level: Mapped[str | None] = mapped_column(String(64), nullable=True)
    skill_category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    is_mandatory: Mapped[str] = mapped_column(String(32), nullable=False, default="Mandatory")
    proficiency_level: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    proficiency_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    prerequisites_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    related_skills_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    practical_task: Mapped[str | None] = mapped_column(Text, nullable=True)
    assessment_method: Mapped[str | None] = mapped_column(String(255), nullable=True)
    project_or_work_evidence: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    role: Mapped["UniversalRole"] = relationship(back_populates="skills")


class UniversalLearningStage(Base):
    __tablename__ = "universal_learning_stages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(
        ForeignKey("universal_roles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    specialization_id: Mapped[int | None] = mapped_column(
        ForeignKey("universal_specializations.id", ondelete="SET NULL"), nullable=True, index=True
    )
    stage_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    why_needed: Mapped[str | None] = mapped_column(Text, nullable=True)
    estimated_hours: Mapped[int] = mapped_column(Integer, nullable=False, default=40)
    prerequisites_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    topics_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    learning_order_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    practical_exercises_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    real_world_assignments_json: Mapped[list[str]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    projects_or_simulations_json: Mapped[list[str]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    assessment_questions_json: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    completion_criteria_json: Mapped[list[str]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    skills_gained_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    evidence_required_json: Mapped[list[str]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    role: Mapped["UniversalRole"] = relationship(back_populates="learning_stages")


class UserSkillProfileAssessment(Base):
    __tablename__ = "user_skill_profile_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )
    target_role: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    specialization: Mapped[str | None] = mapped_column(String(255), nullable=True)
    current_level: Mapped[str] = mapped_column(String(64), nullable=False)
    target_level: Mapped[str] = mapped_column(String(64), nullable=False)
    demonstrated_skills_json: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    missing_mandatory_skills_json: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    missing_preferred_skills_json: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    elevation_skills_json: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    qualifications_needed_json: Mapped[list[str]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    experience_gaps_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    learning_sequence_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    readiness_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    evidence_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )


class OccupationalSector(Base):
    __tablename__ = "occupational_sectors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    industries: Mapped[list["OccupationalIndustry"]] = relationship(
        back_populates="sector", cascade="all, delete-orphan"
    )


class OccupationalIndustry(Base):
    __tablename__ = "occupational_industries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sector_id: Mapped[int | None] = mapped_column(
        ForeignKey("occupational_sectors.id", ondelete="RESTRICT"), nullable=True, index=True
    )
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    esco_sector_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    naics_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    sector: Mapped["OccupationalSector | None"] = relationship(back_populates="industries")


class BusinessFunction(Base):
    __tablename__ = "business_functions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    occupation_families: Mapped[list["OccupationFamily"]] = relationship(
        back_populates="business_function", cascade="all, delete-orphan"
    )


class OccupationFamily(Base):
    __tablename__ = "occupation_families"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    function_id: Mapped[int | None] = mapped_column(
        ForeignKey("business_functions.id", ondelete="SET NULL"), nullable=True, index=True
    )
    family_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    onet_soc_major: Mapped[str | None] = mapped_column(String(16), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    business_function: Mapped["BusinessFunction | None"] = relationship(back_populates="occupation_families")
    occupations: Mapped[list["CanonicalOccupation"]] = relationship(
        back_populates="family", cascade="all, delete-orphan"
    )


class CanonicalOccupation(Base):
    __tablename__ = "canonical_occupations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[int | None] = mapped_column(
        ForeignKey("occupation_families.id", ondelete="SET NULL"), nullable=True, index=True
    )
    standard_title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    display_title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    onet_soc_code: Mapped[str | None] = mapped_column(String(16), nullable=True, index=True)
    esco_uri: Mapped[str | None] = mapped_column(String(512), nullable=True)
    is_management: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    management_level: Mapped[str] = mapped_column(String(64), nullable=False, default="None")
    typical_min_experience_years: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    typical_max_experience_years: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    provenance_source: Mapped[str] = mapped_column(String(64), nullable=False, default="standard_catalog")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    family: Mapped["OccupationFamily | None"] = relationship(back_populates="occupations")


class OccupationIndustryCrosswalk(Base):
    __tablename__ = "occupation_industry_crosswalk"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    occupation_id: Mapped[str] = mapped_column(
        ForeignKey("canonical_occupations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    industry_id: Mapped[int] = mapped_column(
        ForeignKey("occupational_industries.id", ondelete="CASCADE"), nullable=False, index=True
    )
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    industry_specific_notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class UniversalTitlePattern(Base):
    __tablename__ = "universal_title_patterns"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    raw_pattern: Mapped[str] = mapped_column(String(255), nullable=False)
    normalized_title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    canonical_occupation_id: Mapped[str] = mapped_column(
        ForeignKey("canonical_occupations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    recognized_designation: Mapped[str | None] = mapped_column(String(128), nullable=True)
    seniority_level: Mapped[str] = mapped_column(String(64), nullable=False)
    organizational_grade: Mapped[str | None] = mapped_column(String(64), nullable=True)
    management_scope: Mapped[str | None] = mapped_column(String(64), nullable=True)
    disambiguation_context: Mapped[str | None] = mapped_column(String(128), nullable=True)
    provenance_source: Mapped[str] = mapped_column(String(64), nullable=False, default="standard_catalog")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ContextualAbbreviationMatrix(Base):
    __tablename__ = "contextual_abbreviation_matrix"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    abbreviation: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    canonical_occupation_id: Mapped[str] = mapped_column(
        ForeignKey("canonical_occupations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    qualifying_industry_id: Mapped[int | None] = mapped_column(
        ForeignKey("occupational_industries.id", ondelete="SET NULL"), nullable=True
    )
    qualifying_function_id: Mapped[int | None] = mapped_column(
        ForeignKey("business_functions.id", ondelete="SET NULL"), nullable=True
    )
    disambiguation_hint: Mapped[str] = mapped_column(Text, nullable=False)
    confidence_weight: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class UniversalProgressionPath(Base):
    __tablename__ = "universal_progression_paths"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_occupation_id: Mapped[str] = mapped_column(
        ForeignKey("canonical_occupations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_occupation_id: Mapped[str] = mapped_column(
        ForeignKey("canonical_occupations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    pathway_category: Mapped[str] = mapped_column(String(64), nullable=False)
    typical_years_to_transition: Mapped[float | None] = mapped_column(Numeric(3, 1), nullable=True)
    critical_bridging_competencies: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONType, nullable=False, default=list
    )
    industry_id: Mapped[int | None] = mapped_column(
        ForeignKey("occupational_industries.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class TaxonomyReviewQueue(Base):
    __tablename__ = "taxonomy_review_queue"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    tenant_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    submitted_title: Mapped[str] = mapped_column(String(512), nullable=False)
    submitted_context_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    inferred_occupation_id: Mapped[str | None] = mapped_column(
        ForeignKey("canonical_occupations.id", ondelete="SET NULL"), nullable=True
    )
    inferred_seniority: Mapped[str | None] = mapped_column(String(64), nullable=True)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="Pending Review", index=True)
    reviewed_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class LearningResource(Base):
    __tablename__ = "learning_resources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    resource_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    resource_type: Mapped[str] = mapped_column(
        String(64), nullable=False, default="course"
    )  # course, article, video, documentation, lab, book
    url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    provider: Mapped[str | None] = mapped_column(String(128), nullable=True)
    skill_id: Mapped[str | None] = mapped_column(
        ForeignKey("skills.id", ondelete="SET NULL"), nullable=True, index=True
    )
    skill_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    target_level: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=60)
    difficulty: Mapped[str] = mapped_column(String(32), nullable=False, default="intermediate")
    is_official: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class LearningPlan(Base):
    __tablename__ = "learning_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plan_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    plan_type: Mapped[str] = mapped_column(
        String(64), nullable=False, default="role_elevation"
    )  # current_role_mastery, role_elevation, lateral_transition, custom
    target_role_id: Mapped[str | None] = mapped_column(
        ForeignKey("job_roles.id", ondelete="SET NULL"), nullable=True, index=True
    )
    target_role_title: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="in_progress", index=True
    )  # draft, in_progress, completed, archived
    total_estimated_hours: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    daily_commitment_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    progress_percent: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    generation_source: Mapped[str] = mapped_column(
        String(64), nullable=False, default="rules_based"
    )  # rules_based, ai_generated, hybrid
    ai_model_used: Mapped[str | None] = mapped_column(String(64), nullable=True)
    prompt_version: Mapped[str | None] = mapped_column(String(32), nullable=True)
    target_completion_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    activated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    items: Mapped[list["LearningPlanItem"]] = relationship(
        back_populates="plan", cascade="all, delete-orphan", order_by="LearningPlanItem.priority_order"
    )
    tasks: Mapped[list["LearningTask"]] = relationship(
        back_populates="plan", cascade="all, delete-orphan"
    )


class LearningPlanItem(Base):
    __tablename__ = "learning_plan_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plan_id: Mapped[int] = mapped_column(
        ForeignKey("learning_plans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_id: Mapped[str] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_name: Mapped[str] = mapped_column(String(255), nullable=False)
    stage: Mapped[str] = mapped_column(
        String(64), nullable=False, default="Core Role Skills"
    )  # Immediate / Prerequisites, Core Role Skills, Advanced / Specialised Skills
    priority_order: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    current_level: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    target_level: Mapped[int] = mapped_column(Integer, nullable=False)
    gap: Mapped[int] = mapped_column(Integer, nullable=False)
    estimated_hours: Mapped[float] = mapped_column(Float, nullable=False, default=10.0)
    completed_hours: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="not_started", index=True
    )  # not_started, in_progress, completed, skipped
    skip_justification: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_hidden: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    resource_id: Mapped[int | None] = mapped_column(
        ForeignKey("learning_resources.id", ondelete="SET NULL"), nullable=True
    )
    resource_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    resource_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    plan: Mapped["LearningPlan"] = relationship(back_populates="items")
    tasks: Mapped[list["LearningTask"]] = relationship(
        back_populates="plan_item", cascade="all, delete-orphan"
    )


class LearningTask(Base):
    __tablename__ = "learning_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    plan_id: Mapped[int] = mapped_column(
        ForeignKey("learning_plans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    plan_item_id: Mapped[int] = mapped_column(
        ForeignKey("learning_plan_items.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_id: Mapped[str] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    task_type: Mapped[str] = mapped_column(
        String(32), nullable=False, default="reading"
    )  # reading, practice, project, quiz, review
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    actual_minutes_spent: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    scheduled_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="pending", index=True
    )  # pending, in_progress, completed, skipped
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    skip_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_in_day: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    assigned_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    priority: Mapped[str] = mapped_column(String(16), nullable=False, default="medium", server_default="medium")
    progress_percent: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    evidence: Mapped[str | None] = mapped_column(Text, nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    review_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    plan: Mapped["LearningPlan"] = relationship(back_populates="tasks")
    plan_item: Mapped["LearningPlanItem"] = relationship(back_populates="tasks")


class LearningActivity(Base):
    __tablename__ = "learning_activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    activity_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    activity_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    activity_type: Mapped[str] = mapped_column(
        String(64), nullable=False
    )  # task_completed, study_session, resource_accessed, assessment_completed
    minutes_spent: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    task_id: Mapped[int | None] = mapped_column(
        ForeignKey("learning_tasks.id", ondelete="SET NULL"), nullable=True
    )
    plan_id: Mapped[int | None] = mapped_column(
        ForeignKey("learning_plans.id", ondelete="SET NULL"), nullable=True
    )
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class EmployeeStreak(Base):
    __tablename__ = "employee_streaks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    current_streak: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    longest_streak: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_activity_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    streak_freeze_available: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    total_active_days: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_minutes_learned: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


# ---------------------------------------------------------------------------
# Assessment Management Models (v0.5.0)
# ---------------------------------------------------------------------------


class Assessment(Base):
    __tablename__ = "assessments"
    __table_args__ = (
        CheckConstraint("status IN ('draft', 'active', 'archived')", name="ck_assessment_status"),
        CheckConstraint(
            "target_proficiency_level IS NULL OR (target_proficiency_level BETWEEN 1 AND 5)",
            name="ck_assessment_target_level",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    assessment_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    company_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    assessment_type: Mapped[str] = mapped_column(String(32), nullable=False, default="quiz")
    target_role_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("job_roles.id", ondelete="SET NULL"), nullable=True
    )
    target_proficiency_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    time_limit_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    passing_score_percent: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=70.00)
    max_attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    is_auto_graded: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    requires_manager_review: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="active", index=True)
    created_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    skills: Mapped[list["AssessmentSkill"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )
    questions: Mapped[list["AssessmentQuestion"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan", order_by="AssessmentQuestion.sequence_order"
    )
    schedules: Mapped[list["AssessmentSchedule"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )
    assignments: Mapped[list["AssessmentAssignment"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )
    attempts: Mapped[list["AssessmentAttempt"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )


class AssessmentSkill(Base):
    __tablename__ = "assessment_skills"
    __table_args__ = (
        UniqueConstraint("assessment_id", "skill_id", name="uq_assessment_skill"),
        CheckConstraint("target_level BETWEEN 1 AND 5", name="ck_assessment_skill_level"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_level: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    weight: Mapped[float] = mapped_column(Numeric(4, 2), nullable=False, default=1.00)

    assessment: Mapped["Assessment"] = relationship(back_populates="skills")
    skill: Mapped["Skill"] = relationship()


class AssessmentQuestion(Base):
    __tablename__ = "assessment_questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    question_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("skills.id", ondelete="SET NULL"), nullable=True, index=True
    )
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    question_type: Mapped[str] = mapped_column(
        String(32), nullable=False, default="multiple_choice"
    )  # multiple_choice, single_choice, true_false, open_ended, coding
    options_json: Mapped[list[dict[str, Any]] | None] = mapped_column(JSON, nullable=True)
    correct_answers_json: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    rubric_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    points: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=10.00)
    sequence_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    assessment: Mapped["Assessment"] = relationship(back_populates="questions")
    skill: Mapped["Skill | None"] = relationship()


class AssessmentSchedule(Base):
    __tablename__ = "assessment_schedules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    schedule_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    company_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), nullable=False, default="UTC")
    is_proctored: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    assessment: Mapped["Assessment"] = relationship(back_populates="schedules")
    assignments: Mapped[list["AssessmentAssignment"]] = relationship(back_populates="schedule")


class AssessmentAssignment(Base):
    __tablename__ = "assessment_assignments"
    __table_args__ = (
        UniqueConstraint("assessment_id", "employee_id", "schedule_id", name="uq_assessment_employee_schedule"),
        CheckConstraint("status IN ('assigned', 'in_progress', 'completed', 'expired')", name="ck_assignment_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    assignment_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    company_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    schedule_id: Mapped[int | None] = mapped_column(
        ForeignKey("assessment_schedules.id", ondelete="SET NULL"), nullable=True
    )
    employee_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    assigned_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="assigned")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    assessment: Mapped["Assessment"] = relationship(back_populates="assignments")
    schedule: Mapped["AssessmentSchedule | None"] = relationship(back_populates="assignments")
    employee: Mapped["Employee"] = relationship()
    attempts: Mapped[list["AssessmentAttempt"]] = relationship(back_populates="assignment")


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"
    __table_args__ = (
        CheckConstraint(
            "status IN ('NOT_STARTED', 'IN_PROGRESS', 'SUBMITTED', 'EXPIRED', 'UNDER_REVIEW', 'PASSED', 'FAILED')",
            name="ck_attempt_status",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    attempt_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    company_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    assignment_id: Mapped[int | None] = mapped_column(
        ForeignKey("assessment_assignments.id", ondelete="SET NULL"), nullable=True
    )
    employee_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="NOT_STARTED", index=True
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    score_percent: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    points_earned: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    points_possible: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    passed: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    answers_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    evaluator_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    evaluator_feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    evaluated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    verified_assessment_id: Mapped[int | None] = mapped_column(
        ForeignKey("employee_skill_assessments.id", ondelete="SET NULL"), nullable=True
    )
    snapshot_id: Mapped[int | None] = mapped_column(
        ForeignKey("assessment_snapshots.id", ondelete="SET NULL"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    assessment: Mapped["Assessment"] = relationship(back_populates="attempts")
    assignment: Mapped["AssessmentAssignment | None"] = relationship(back_populates="attempts")
    employee: Mapped["Employee"] = relationship()
    verified_assessment: Mapped["EmployeeSkillAssessment | None"] = relationship()
    snapshot: Mapped["AssessmentSnapshot | None"] = relationship()


class AssessmentAuditLog(Base):
    __tablename__ = "assessment_audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    actor_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    actor_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    actor_role: Mapped[str] = mapped_column(String(64), nullable=False)
    action: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(64), nullable=False)
    resource_uid: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    details_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class SkillLevelCompetency(Base):
    __tablename__ = "skill_level_competencies"
    __table_args__ = (
        CheckConstraint("level BETWEEN 1 AND 5", name="ck_competency_level"),
        UniqueConstraint("skill_id", "level", name="uq_skill_level_competency"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    skill_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True
    )
    level: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    learning_outcomes: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    concepts_and_subskills: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    practical_exercises: Mapped[list[dict[str, Any]]] = mapped_column(JSONType, nullable=False, default=list)
    expected_performance: Mapped[str] = mapped_column(Text, nullable=False)
    assessment_criteria: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    evidence_of_proficiency: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_learning_hours: Mapped[float] = mapped_column(
        Numeric(6, 2), nullable=False, default=10.0, server_default="10.00"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    skill: Mapped["Skill"] = relationship()


class EmployeeEvidenceSubmission(Base):
    __tablename__ = "employee_evidence_submissions"
    __table_args__ = (
        Index("ix_evidence_submissions_company_id", "company_id"),
        Index("ix_evidence_submissions_employee_id", "employee_id"),
        Index("ix_evidence_submissions_uid", "submission_uid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    submission_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False
    )
    submission_type: Mapped[str] = mapped_column(String(32), nullable=False, default="combined")
    cv_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    cv_raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    portfolio_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    github_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    ai_consent_granted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    company: Mapped["Company"] = relationship()
    employee: Mapped["Employee"] = relationship()
    employment_records: Mapped[list["EmployeeEmploymentRecord"]] = relationship(
        back_populates="submission", cascade="all, delete-orphan"
    )
    skill_claims: Mapped[list["EmployeeSkillClaim"]] = relationship(
        back_populates="submission", cascade="all, delete-orphan"
    )


class EmployeeEmploymentRecord(Base):
    __tablename__ = "employee_employment_records"
    __table_args__ = (
        Index("ix_employment_records_company_id", "company_id"),
        Index("ix_employment_records_employee_id", "employee_id"),
        Index("ix_employment_records_uid", "record_uid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    record_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    submission_id: Mapped[int | None] = mapped_column(
        ForeignKey("employee_evidence_submissions.id", ondelete="CASCADE"), nullable=True, index=True
    )
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False
    )
    company_name: Mapped[str] = mapped_column(String(255), nullable=False)
    job_title: Mapped[str] = mapped_column(String(255), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_current: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    duration_months: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    responsibilities_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    technologies_used: Mapped[list[str] | None] = mapped_column(JSONType, nullable=True)
    hr_verification_status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    hr_verified_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    hr_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    hr_verification_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    submission: Mapped["EmployeeEvidenceSubmission | None"] = relationship(back_populates="employment_records")
    company: Mapped["Company"] = relationship()
    employee: Mapped["Employee"] = relationship()


class EmployeeSkillClaim(Base):
    __tablename__ = "employee_skill_claims"
    __table_args__ = (
        CheckConstraint("claimed_level BETWEEN 1 AND 5", name="ck_claim_level"),
        Index("ix_skill_claims_company_id", "company_id"),
        Index("ix_skill_claims_employee_id", "employee_id"),
        Index("ix_skill_claims_skill_id", "skill_id"),
        Index("ix_skill_claims_uid", "claim_uid"),
        Index("ix_skill_claims_company_status", "company_id", "validation_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    claim_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    submission_id: Mapped[int | None] = mapped_column(
        ForeignKey("employee_evidence_submissions.id", ondelete="CASCADE"), nullable=True, index=True
    )
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False
    )
    skill_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False
    )
    claimed_level: Mapped[int] = mapped_column(Integer, nullable=False)
    evidence_source: Mapped[str] = mapped_column(String(32), nullable=False, default="self_declaration")
    evidence_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    extraction_confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    raw_extracted_term: Mapped[str | None] = mapped_column(String(255), nullable=True)
    validation_status: Mapped[str] = mapped_column(String(32), nullable=False, default="unverified")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    submission: Mapped["EmployeeEvidenceSubmission | None"] = relationship(back_populates="skill_claims")
    skill: Mapped["Skill"] = relationship()
    employee: Mapped["Employee"] = relationship()


class ProficiencyChangeRequest(Base):
    __tablename__ = "proficiency_change_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    request_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    current_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    requested_level: Mapped[int] = mapped_column(Integer, nullable=False)
    project_name: Mapped[str] = mapped_column(String(255), nullable=False)
    project_description: Mapped[str] = mapped_column(Text, nullable=False)
    repository_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    supporting_documents: Mapped[str | None] = mapped_column(Text, nullable=True)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="submitted", index=True)
    assigned_reviewer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    reviewer_feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    decision_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    employee: Mapped["Employee"] = relationship()
    skill: Mapped["Skill"] = relationship()
    reviewer: Mapped["User | None"] = relationship()


class DiagnosticAssessment(Base):
    __tablename__ = "diagnostic_assessments"
    __table_args__ = (
        Index("ix_diagnostic_assessments_company_id", "company_id"),
        Index("ix_diagnostic_assessments_employee_id", "employee_id"),
        Index("ix_diagnostic_assessments_uid", "diagnostic_uid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    diagnostic_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False
    )
    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    attempt_id: Mapped[int | None] = mapped_column(
        ForeignKey("assessment_attempts.id", ondelete="SET NULL"), nullable=True
    )
    target_role_id: Mapped[str | None] = mapped_column(
        ForeignKey("job_roles.id", ondelete="SET NULL"), nullable=True
    )
    passing_threshold_percent: Mapped[float] = mapped_column(Float, nullable=False, default=80.0)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="assigned")
    overall_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    overall_passed: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    assessment: Mapped["Assessment"] = relationship()
    attempt: Mapped["AssessmentAttempt | None"] = relationship()
    employee: Mapped["Employee"] = relationship()
    skill_results: Mapped[list["DiagnosticSkillResult"]] = relationship(
        back_populates="diagnostic", cascade="all, delete-orphan"
    )


class DiagnosticSkillResult(Base):
    __tablename__ = "diagnostic_skill_results"
    __table_args__ = (
        CheckConstraint("tested_level BETWEEN 1 AND 5", name="ck_diag_skill_level"),
        Index("ix_diagnostic_skill_results_diagnostic_id", "diagnostic_id"),
        Index("ix_diagnostic_skill_results_skill_id", "skill_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    diagnostic_id: Mapped[int] = mapped_column(
        ForeignKey("diagnostic_assessments.id", ondelete="CASCADE"), nullable=False
    )
    skill_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False
    )
    tested_level: Mapped[int] = mapped_column(Integer, nullable=False)
    questions_count: Mapped[int] = mapped_column(Integer, nullable=False, default=10)
    correct_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    score_percent: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    prerequisites_satisfied: Mapped[list[int] | None] = mapped_column(JSONType, nullable=True)
    failed_competency_areas: Mapped[list[str] | None] = mapped_column(JSONType, nullable=True)
    recommended_action: Mapped[str] = mapped_column(String(64), nullable=False, default="recognize_level")
    lower_diagnostic_offered_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    diagnostic: Mapped["DiagnosticAssessment"] = relationship(back_populates="skill_results")
    skill: Mapped["Skill"] = relationship()


class CompetencyRecognitionAudit(Base):
    __tablename__ = "competency_recognition_audits"
    __table_args__ = (
        Index("ix_recognition_audits_company_id", "company_id"),
        Index("ix_recognition_audits_employee_id", "employee_id"),
        Index("ix_recognition_audits_skill_id", "skill_id"),
        Index("ix_recognition_audits_uid", "audit_uid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    audit_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False
    )
    skill_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False
    )
    action_type: Mapped[str] = mapped_column(String(64), nullable=False)
    prior_verified_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    new_verified_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    recognized_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    was_downgrade_prevented: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    decided_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    justification: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_snapshot_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    skill: Mapped["Skill"] = relationship()
    decided_by_user: Mapped["User | None"] = relationship()


class RoleAbbreviationMapping(Base):
    __tablename__ = "role_abbreviation_mappings"
    __table_args__ = (
        Index("ix_role_abbrev_abbr", "abbreviation"),
        Index("ix_role_abbrev_canonical_title", "canonical_title"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    abbreviation: Mapped[str] = mapped_column(String(64), nullable=False)
    canonical_role_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    canonical_title: Mapped[str] = mapped_column(String(255), nullable=False)
    display_abbreviation: Mapped[str | None] = mapped_column(String(64), nullable=True)
    domain: Mapped[str] = mapped_column(String(255), nullable=False)
    industry: Mapped[str] = mapped_column(String(255), nullable=False)
    seniority: Mapped[str] = mapped_column(String(64), nullable=False)
    pathway_type: Mapped[str] = mapped_column(
        String(64), nullable=False, default="individual_contributor", server_default="individual_contributor"
    )
    disambiguation_hint: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_ambiguous: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=func.false())
    aliases_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=func.true())
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class CompanyMobilitySettings(Base):
    __tablename__ = "company_mobility_settings"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    low_new_skills_max: Mapped[int] = mapped_column(Integer, nullable=False, default=2)
    low_level_points_max: Mapped[int] = mapped_column(Integer, nullable=False, default=14)
    medium_new_skills_max: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    medium_level_points_max: Mapped[int] = mapped_column(Integer, nullable=False, default=22)
    count_self_assessed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    ready_now_percent: Mapped[float] = mapped_column(Float, nullable=False, default=90.0)
    ready_6_12_months_percent: Mapped[float] = mapped_column(Float, nullable=False, default=70.0)
    ready_12_24_months_percent: Mapped[float] = mapped_column(Float, nullable=False, default=50.0)
    mandatory_skills_only: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    company: Mapped["Company"] = relationship()


class CareerPath(Base):
    __tablename__ = "career_paths"
    __table_args__ = (
        UniqueConstraint(
            "company_id", "from_role_id", "to_role_id", "version",
            name="uq_career_paths_company_roles_version",
        ),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    from_role_id: Mapped[str] = mapped_column(
        ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    to_role_id: Mapped[str] = mapped_column(
        ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    movement_type: Mapped[str] = mapped_column(String(64), nullable=False)
    level_change: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    typical_months_in_role: Mapped[int | None] = mapped_column(Integer, nullable=True)
    extra_requirements: Mapped[list[Any] | None] = mapped_column(JSONType, nullable=True)
    approval_required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="Draft", index=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    archived_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    review_flag: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    from_role: Mapped["JobRole"] = relationship(foreign_keys=[from_role_id])
    to_role: Mapped["JobRole"] = relationship(foreign_keys=[to_role_id])
    company: Mapped["Company"] = relationship()
    created_by_user: Mapped["User | None"] = relationship(foreign_keys=[created_by_user_id])


class CareerPathSuggestion(Base):
    __tablename__ = "career_path_suggestions"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    from_role_id: Mapped[str] = mapped_column(
        ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False
    )
    to_role_id: Mapped[str] = mapped_column(
        ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False
    )
    movement_type: Mapped[str] = mapped_column(String(64), nullable=False)
    level_change: Mapped[int] = mapped_column(Integer, nullable=False)
    skill_overlap_percent: Mapped[float] = mapped_column(Float, nullable=False)
    level_points_to_close: Mapped[int] = mapped_column(Integer, nullable=False)
    move_difficulty: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="Suggested")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    from_role: Mapped["JobRole"] = relationship(foreign_keys=[from_role_id])
    to_role: Mapped["JobRole"] = relationship(foreign_keys=[to_role_id])
    company: Mapped["Company"] = relationship()


class EmployeeCareerAspiration(Base):
    __tablename__ = "employee_career_aspirations"
    __table_args__ = (
        UniqueConstraint("employee_id", "aspiration_type", name="uq_emp_aspiration_type"),
        UniqueConstraint("employee_id", "target_role_id", name="uq_emp_target_role"),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_role_id: Mapped[str] = mapped_column(
        ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    aspiration_type: Mapped[str] = mapped_column(String(32), nullable=False)  # PRIMARY / SECONDARY
    shared_with_manager: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    employee: Mapped["Employee"] = relationship()
    target_role: Mapped["JobRole"] = relationship()


class CareerMoveDecision(Base):
    __tablename__ = "career_move_decisions"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    from_role_id: Mapped[str] = mapped_column(
        ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False
    )
    to_role_id: Mapped[str] = mapped_column(
        ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False
    )
    career_path_id: Mapped[str | None] = mapped_column(
        ForeignKey("career_paths.id", ondelete="SET NULL"), nullable=True
    )
    decision_status: Mapped[str] = mapped_column(String(32), nullable=False, default="PROPOSED")
    is_skip_level_or_track_change: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    proposed_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    manager_approver_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    hr_approver_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    executive_approver_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    readiness_percentage: Mapped[float | None] = mapped_column(Float, nullable=True)
    readiness_band: Mapped[str | None] = mapped_column(String(64), nullable=True)
    effective_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    employee: Mapped["Employee"] = relationship()
    from_role: Mapped["JobRole"] = relationship(foreign_keys=[from_role_id])
    to_role: Mapped["JobRole"] = relationship(foreign_keys=[to_role_id])
    career_path: Mapped["CareerPath | None"] = relationship()


# ============================================================================
# Module 17: Workforce Planning (Sections 21.1 - 21.9)
# ============================================================================


from sqlalchemy import JSON
from sqlalchemy.dialects.postgresql import JSONB

JSONBVariant = JSON().with_variant(JSONB(), "postgresql")


class WorkforcePlan(Base):
    """
    Workforce planning record covering a planning horizon (Sections 21.1 - 21.9).
    Holds role-level and skill-level supply/demand assumptions and projections.
    """
    __tablename__ = "workforce_plans"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    company_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    planning_horizon_months: Mapped[int] = mapped_column(Integer, nullable=False, default=12)
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="Draft", index=True
    )  # 'Draft', 'Approved', 'Archived'
    owner_id: Mapped[str | None] = mapped_column(
        String(32), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    competent_level_threshold: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    readiness_threshold: Mapped[float] = mapped_column(Float, nullable=False, default=90.0)
    snapshot_data: Mapped[dict | None] = mapped_column(JSONBVariant, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    company: Mapped["Company"] = relationship()
    owner: Mapped["Employee | None"] = relationship()
    roles: Mapped[list["WorkforcePlanRole"]] = relationship(
        back_populates="plan", cascade="all, delete-orphan"
    )
    skills: Mapped[list["WorkforcePlanSkill"]] = relationship(
        back_populates="plan", cascade="all, delete-orphan"
    )


class WorkforcePlanRole(Base):
    """
    Role-level supply, demand, exits, and pipeline for a workforce plan (Section 21.3).
    """
    __tablename__ = "workforce_plan_roles"
    __table_args__ = (
        UniqueConstraint("plan_id", "role_id", name="uq_plan_role"),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    plan_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("workforce_plans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    role_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    current_headcount: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    annual_attrition_rate: Mapped[float] = mapped_column(Float, nullable=False, default=0.10)
    planned_headcount: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    confirmed_exits: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    expected_exits: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    net_positions_to_fill: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    internal_pipeline_ready_now: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    internal_pipeline_ready_future: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    filled_from_internal: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    external_hires_needed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    plan: Mapped["WorkforcePlan"] = relationship(back_populates="roles")
    role: Mapped["JobRole"] = relationship()


class WorkforcePlanSkill(Base):
    """
    Skill demand outlook, supply, shortfall, and risk rating for a workforce plan (Section 21.4).
    """
    __tablename__ = "workforce_plan_skills"
    __table_args__ = (
        UniqueConstraint("plan_id", "skill_id", name="uq_plan_skill"),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    plan_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("workforce_plans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("skills.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    growth_adjustment: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    growth_adjustment_source: Mapped[str] = mapped_column(String(64), nullable=False, default="Manual")
    demand_today: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    demand_planned: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    adjusted_planned_demand: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    supply: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    shortfall: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    coverage_pct: Mapped[float] = mapped_column(Float, nullable=False, default=100.0)
    risk_rating: Mapped[str] = mapped_column(String(32), nullable=False, default="Low")  # 'High', 'Medium', 'Low', 'Not applicable'
    trend: Mapped[str] = mapped_column(String(32), nullable=False, default="Stable")  # 'Growing', 'Stable', 'Declining'
    validated_assessment_share: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    confidence: Mapped[str] = mapped_column(String(32), nullable=False, default="Medium")  # 'High', 'Medium', 'Low', 'No assessment data'
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    plan: Mapped["WorkforcePlan"] = relationship(back_populates="skills")
    skill: Mapped["Skill"] = relationship()








class SkillLibraryMetadata(Base):
    __tablename__ = "skill_library_metadata"
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id"), primary_key=True)
    company_id: Mapped[str | None] = mapped_column(ForeignKey("companies.id"), nullable=True, index=True)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)


class DepartmentProfile(Base):
    __tablename__ = "department_profiles"
    department_id: Mapped[str] = mapped_column(ForeignKey("departments.id"), primary_key=True)
    parent_department_id: Mapped[str | None] = mapped_column(ForeignKey("departments.id"), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class MappingChangeProposal(Base):
    __tablename__ = "mapping_change_proposals"
    __table_args__ = (CheckConstraint(
        "(CASE WHEN pixel_id IS NULL THEN 0 ELSE 1 END + "
        "CASE WHEN draft_id IS NULL THEN 0 ELSE 1 END + "
        "CASE WHEN import_batch_id IS NULL THEN 0 ELSE 1 END) = 1",
        name="ck_mapping_proposal_target",
    ),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    pixel_id: Mapped[str | None] = mapped_column(ForeignKey("role_skill_mappings.pixel_id"), nullable=True, index=True)
    draft_id: Mapped[str | None] = mapped_column(ForeignKey("mapping_drafts.id"), unique=True)
    draft: Mapped["MappingDraft | None"] = relationship()
    import_batch_id: Mapped[int | None] = mapped_column(ForeignKey("data_import_batches.id"), unique=True)
    import_batch: Mapped["DataImportBatch | None"] = relationship()
    requested_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    reviewed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="In Review")
    before_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    proposed_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    review_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)


class MappingDraft(Base):
    __tablename__ = "mapping_drafts"
    __table_args__ = (
        CheckConstraint("status IN ('Draft', 'Withdrawn', 'Published', 'Changes Requested')", name="ck_mapping_draft_status"),
        CheckConstraint("required_level BETWEEN 1 AND 5", name="ck_mapping_draft_level"),
        Index("ix_mapping_drafts_company", "company_id"),
        Index("uq_mapping_drafts_live_pixel", "pixel_id", unique=True,
              postgresql_where=text("status = 'Draft'"), sqlite_where=text("status = 'Draft'")),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    pixel_id: Mapped[str] = mapped_column(String(64), nullable=False)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), nullable=False)
    role_id: Mapped[str] = mapped_column(ForeignKey("job_roles.id"), nullable=False)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id"), nullable=False)
    required_level: Mapped[int] = mapped_column(ForeignKey("proficiency_levels.level"), nullable=False)
    requirement_type: Mapped[str] = mapped_column(String(64), nullable=False)
    importance: Mapped[str] = mapped_column(String(32), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), server_default="Draft", nullable=False)
    authored_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    withdrawn_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    withdrawn_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SkillCanonicalIdentity(Base):
    __tablename__ = "skill_canonical_identities"
    __table_args__ = (UniqueConstraint("scope_key","normalized_name",name="uq_skill_identity_scope_name"),)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id",ondelete="CASCADE"),primary_key=True)
    scope_key: Mapped[str] = mapped_column(String(64),nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(255),nullable=False)


class SeniorityLevel(Base):
    """Role seniority is independent of skill proficiency."""
    __tablename__ = "seniority_levels"
    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    pathway: Mapped[str] = mapped_column(String(64), nullable=False)
    aliases_json: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)


class RoleAlias(Base):
    __tablename__ = "role_aliases"
    __table_args__ = (UniqueConstraint("normalized_alias", "canonical_role_id", name="uq_role_alias_target"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    normalized_alias: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    canonical_role_id: Mapped[str] = mapped_column(ForeignKey("role_abbreviation_mappings.canonical_role_id", ondelete="CASCADE"), nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class RoleSeniority(Base):
    __tablename__ = "role_seniority"
    canonical_role_id: Mapped[str] = mapped_column(ForeignKey("role_abbreviation_mappings.canonical_role_id", ondelete="CASCADE"), primary_key=True)
    seniority_code: Mapped[str] = mapped_column(ForeignKey("seniority_levels.code"), nullable=False, index=True)
    role_family: Mapped[str] = mapped_column(String(255), nullable=False)


class RoleResolutionAudit(Base):
    __tablename__ = "role_resolution_audit"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    query: Mapped[str] = mapped_column(String(255), nullable=False)
    company_id: Mapped[str | None] = mapped_column(ForeignKey("companies.id"), nullable=True)
    actor_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    canonical_role_id: Mapped[str | None] = mapped_column(ForeignKey("role_abbreviation_mappings.canonical_role_id"), nullable=True)
    resolution_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class CanonicalRoleReference(Base):
    """Persist legacy API identifiers and their actual source-row foreign keys."""
    __tablename__ = "canonical_role_references"
    __table_args__ = (CheckConstraint("(CASE WHEN job_role_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN universal_role_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN taxonomy_role_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN mapping_id IS NOT NULL THEN 1 ELSE 0 END) = 1",name="ck_canonical_exactly_one_source"),)
    canonical_role_id: Mapped[str] = mapped_column(String(64),primary_key=True)
    job_role_id: Mapped[str | None] = mapped_column(ForeignKey("job_roles.id",ondelete="CASCADE"),unique=True,nullable=True)
    universal_role_id: Mapped[int | None] = mapped_column(ForeignKey("universal_roles.id",ondelete="CASCADE"),unique=True,nullable=True)
    taxonomy_role_id: Mapped[int | None] = mapped_column(ForeignKey("taxonomy_roles.id",ondelete="CASCADE"),unique=True,nullable=True)
    mapping_id: Mapped[int | None] = mapped_column(ForeignKey("role_abbreviation_mappings.id",ondelete="CASCADE"),unique=True,nullable=True)


class IndustryCompetencyVariation(Base):
    __tablename__ = "industry_competency_variations"
    __table_args__ = (
        CheckConstraint("level BETWEEN 1 AND 5", name="ck_variation_level"),
        Index("ix_ind_comp_var_domain", "domain"),
        Index("ix_ind_comp_var_industry", "industry"),
        Index("ix_ind_comp_var_level", "level"),
        Index("ix_ind_comp_var_skill_id", "skill_id"),
        Index("ix_ind_comp_var_skill_name", "skill_name"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    skill_id: Mapped[str | None] = mapped_column(
        ForeignKey("skills.id", ondelete="SET NULL"), nullable=True
    )
    skill_name: Mapped[str] = mapped_column(String(255), nullable=False)
    industry: Mapped[str] = mapped_column(String(255), nullable=False)
    domain: Mapped[str] = mapped_column(String(255), nullable=False)
    level: Mapped[int] = mapped_column(Integer, nullable=False)
    role_context: Mapped[str | None] = mapped_column(String(255), nullable=True)
    variation_descriptor: Mapped[str] = mapped_column(Text, nullable=False)
    observable_criteria_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    source_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class TaxonomyRoleRequest(Base):
    __tablename__ = "taxonomy_role_requests"
    __table_args__ = (
        CheckConstraint("status IN ('PENDING_REVIEW', 'APPROVED', 'REJECTED')", name="ck_role_request_status"),
        Index("ix_tax_role_req_domain", "domain"),
        Index("ix_tax_role_req_industry", "industry"),
        Index("ix_tax_role_req_query", "query"),
        Index("ix_tax_role_req_status", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    query: Mapped[str] = mapped_column(String(255), nullable=False)
    suggested_title: Mapped[str] = mapped_column(String(255), nullable=False)
    domain: Mapped[str] = mapped_column(String(255), nullable=False)
    industry: Mapped[str] = mapped_column(String(255), nullable=False)
    specialization: Mapped[str | None] = mapped_column(String(255), nullable=True)
    seniority: Mapped[str | None] = mapped_column(String(64), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    requested_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    company_id: Mapped[str | None] = mapped_column(ForeignKey("companies.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="PENDING_REVIEW")
    admin_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )



class SkillIdentityTerm(Base):
    __tablename__ = "skill_identity_terms"
    __table_args__ = (UniqueConstraint("scope_key", "normalized_term", name="uq_skill_term_scope_key"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id", ondelete="CASCADE"), index=True)
    scope_key: Mapped[str] = mapped_column(String(64), nullable=False)
    normalized_term: Mapped[str] = mapped_column(String(255), nullable=False)


class AssessmentSnapshot(Base):
    __tablename__ = "assessment_snapshots"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    assessment_id: Mapped[int] = mapped_column(ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    passing_score_percent: Mapped[float] = mapped_column(Float, nullable=False, default=70.0)
    rubric_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    questions_json: Mapped[list[dict[str, Any]] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class FrameworkVersionSnapshot(Base):
    __tablename__ = "framework_version_snapshots"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    pixel_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    role_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    company_id: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    mappings_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    author_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class FrameworkDraft(Base):
    __tablename__ = "framework_drafts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pixel_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    role_id: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    company_id: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=2)
    author_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    author_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    draft_payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="DRAFT", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class BackgroundJob(Base):
    __tablename__ = "background_jobs"
    job_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    tenant_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    job_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="QUEUED", index=True)
    progress_percent: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    result_payload: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    error_details: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class UserNotification(Base):
    __tablename__ = "user_notifications"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    category: Mapped[str] = mapped_column(String(64), nullable=False, default="SYSTEM")
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    action_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    is_read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class EmployeeSkillProgress(Base):
    __tablename__ = "employee_skill_progress"
    __table_args__ = (
        UniqueConstraint("employee_id", "skill_id", name="uq_emp_skill_progress"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    base_level: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    progress_points: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    employee: Mapped["Employee"] = relationship()
    skill: Mapped["Skill"] = relationship()


class OrganisationIssue(Base):
    __tablename__ = "organisation_issues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    issue_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    pixel_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(32), nullable=False, default="Medium")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="Open")
    resolution_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reported_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    company: Mapped["Company"] = relationship()


class EmployeeMeetingRequest(Base):
    __tablename__ = "employee_meeting_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    request_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    meeting_with: Mapped[str] = mapped_column(String(32), nullable=False)
    agenda: Mapped[str] = mapped_column(String(255), nullable=False)
    proposed_date: Mapped[str | None] = mapped_column(String(64), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="Requested")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class SkillRelationship(Base):
    __tablename__ = "skill_relationships"
    __table_args__ = (
        CheckConstraint("source_skill_id <> target_skill_id", name="ck_skill_rel_no_self_loop"),
        CheckConstraint(
            "relationship_type IN ('prerequisite', 'part_of', 'related_to', 'used_with', 'alternative_to', 'builds_on', 'supersedes')",
            name="ck_skill_rel_type",
        ),
        UniqueConstraint("source_skill_id", "target_skill_id", "relationship_type", name="uq_skill_rel_source_target_type"),
    )

    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)
    source_skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id", ondelete="RESTRICT"), nullable=False, index=True)
    target_skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id", ondelete="RESTRICT"), nullable=False, index=True)
    relationship_type: Mapped[str] = mapped_column(String(32), nullable=False)
    is_directed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    source: Mapped[str] = mapped_column(String(64), nullable=False, default="curated")
    evidence: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    approval_status: Mapped[str] = mapped_column(String(32), nullable=False, default="approved")
    approved_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    source_skill: Mapped["Skill"] = relationship(foreign_keys=[source_skill_id])
    target_skill: Mapped["Skill"] = relationship(foreign_keys=[target_skill_id])


class EvolutionSignal(Base):
    __tablename__ = "evolution_signals"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    company_id: Mapped[str | None] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    signal_type: Mapped[str] = mapped_column(String(64), nullable=False, default="Emerging Skill Demand")
    direction: Mapped[float] = mapped_column(Float, nullable=False, default=0.25)
    reliability: Mapped[float] = mapped_column(Float, nullable=False, default=0.85)
    evidence_date: Mapped[date] = mapped_column(Date, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    license_note: Mapped[str] = mapped_column(String(512), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="Under Expert Review")
    decision: Mapped[str | None] = mapped_column(String(64), nullable=True)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class InternalJobPosting(Base):
    __tablename__ = "internal_job_postings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    posting_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    role_id: Mapped[str | None] = mapped_column(ForeignKey("job_roles.id", ondelete="SET NULL"), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    department: Mapped[str] = mapped_column(String(128), nullable=False)
    location: Mapped[str] = mapped_column(String(128), nullable=False, default="Hybrid")
    employment_type: Mapped[str] = mapped_column(String(64), nullable=False, default="Full-time")
    experience_required: Mapped[str | None] = mapped_column(String(64), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    source_type: Mapped[str] = mapped_column(String(64), nullable=False, default="HR_EXCEL")
    external_system_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="Published")
    workforce_plan_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    headcount: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")
    responsibilities: Mapped[str | None] = mapped_column(Text, nullable=True)
    hiring_justification: Mapped[str | None] = mapped_column(Text, nullable=True)
    approval_status: Mapped[str] = mapped_column(String(32), nullable=False, default="Published", server_default="Published")
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    admin_comments: Mapped[str | None] = mapped_column(Text, nullable=True)
    approved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    company: Mapped["Company"] = relationship()
    role: Mapped["JobRole | None"] = relationship()
    created_by: Mapped["User | None"] = relationship(foreign_keys=[created_by_user_id])
    approved_by: Mapped["User | None"] = relationship(foreign_keys=[approved_by_user_id])


class InternalJobApplication(Base):
    __tablename__ = "internal_job_applications"
    __table_args__ = (
        UniqueConstraint("posting_id", "employee_id", name="uq_posting_employee_application"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    application_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    posting_id: Mapped[int] = mapped_column(ForeignKey("internal_job_postings.id", ondelete="CASCADE"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="Submitted")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    hr_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    match_readiness_percent: Mapped[float | None] = mapped_column(Float, nullable=True)
    reviewed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    transfer_decision_id: Mapped[str | None] = mapped_column(ForeignKey("career_move_decisions.id", ondelete="RESTRICT"), unique=True, nullable=True)
    applied_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    posting: Mapped["InternalJobPosting"] = relationship()
    employee: Mapped["Employee"] = relationship()
    transfer_decision: Mapped["CareerMoveDecision | None"] = relationship()


class RecruitmentIntegrationSync(Base):
    __tablename__ = "recruitment_integration_syncs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    system_name: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="SUCCESS")
    records_synced: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    records_failed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    details_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    synced_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    company: Mapped["Company"] = relationship()
    synced_by: Mapped["User | None"] = relationship(foreign_keys=[synced_by_id])


class EmployeeResignation(Base):
    __tablename__ = "employee_resignations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    resignation_uid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    role_id: Mapped[str] = mapped_column(ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False, index=True)
    department_id: Mapped[str] = mapped_column(ForeignKey("departments.id", ondelete="CASCADE"), nullable=False, index=True)
    resignation_date: Mapped[date] = mapped_column(Date, nullable=False)
    last_working_date: Mapped[date] = mapped_column(Date, nullable=False)
    replacement_deadline: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="Confirmed")
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    company: Mapped["Company"] = relationship()
    employee: Mapped["Employee"] = relationship()
    role: Mapped["JobRole"] = relationship()
    department: Mapped["Department"] = relationship()
    created_by: Mapped["User | None"] = relationship(foreign_keys=[created_by_user_id])


class SkillCandidateTerm(Base):
    __tablename__ = "skill_candidate_terms"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    company_id: Mapped[str | None] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=True, index=True)
    term: Mapped[str] = mapped_column(String(255), nullable=False)
    normalized_term: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    detected_category: Mapped[str] = mapped_column(String(128), nullable=False, default="Technical Methods")
    proposed_definition: Mapped[str | None] = mapped_column(Text, nullable=True)
    proposed_skill_type: Mapped[str] = mapped_column(String(128), nullable=False, default="Technical / functional / industry")
    parent_skill_id: Mapped[str | None] = mapped_column(ForeignKey("skills.id", ondelete="SET NULL"), nullable=True)
    related_skill_ids: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    postings_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    employers_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    sample_roles_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    sample_employers_json: Mapped[list[str]] = mapped_column(JSONType, nullable=False, default=list)
    source_batch_uid: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    match_classification: Mapped[str] = mapped_column(String(32), nullable=False, default="new_candidate")
    matched_skill_id: Mapped[str | None] = mapped_column(ForeignKey("skills.id", ondelete="SET NULL"), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="Pending", index=True)
    proposed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    proposed_by_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    proposed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reviewed_by_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_skill_id: Mapped[str | None] = mapped_column(ForeignKey("skills.id", ondelete="SET NULL"), nullable=True)
    growth_run_uid: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class PixelCourseMapping(Base):
    __tablename__ = "pixel_course_mappings"
    __table_args__ = (
        UniqueConstraint("skill_id", "external_course_id", name="uq_pixel_course_skill_course"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    external_course_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    course_title: Mapped[str] = mapped_column(String(512), nullable=False)
    course_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    course_source: Mapped[str] = mapped_column(String(64), nullable=False, default="Pixel Courses")
    course_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    difficulty_level: Mapped[str | None] = mapped_column(String(64), nullable=True)
    average_rating: Mapped[float | None] = mapped_column(Float, nullable=True)
    duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    view_count: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    cached_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    skill: Mapped["Skill"] = relationship()


class PixelEducationalReel(Base):
    __tablename__ = "pixel_educational_reels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    reel_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    reel_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    view_count: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    base_language: Mapped[str | None] = mapped_column(String(64), nullable=True, default="English")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    cached_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class PixelCoursesSyncHistory(Base):
    __tablename__ = "pixel_courses_sync_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[str | None] = mapped_column(ForeignKey("companies.id", ondelete="SET NULL"), nullable=True, index=True)
    triggered_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    sync_type: Mapped[str] = mapped_column(String(64), nullable=False)  # skills_import, reels_import, reels_sync, courses_sync
    total_records: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    skipped_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failed_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="SUCCESS")  # SUCCESS, PARTIAL_SUCCESS, FAILED
    error_details: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    company: Mapped["Company | None"] = relationship()
    triggered_by: Mapped["User | None"] = relationship(foreign_keys=[triggered_by_user_id])


