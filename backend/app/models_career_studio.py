"""Database models for RSF Career Intelligence, Resume Studio, and Onboarding."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _uuid() -> str:
    return str(uuid.uuid4())


class CandidateCVExtraction(Base):
    """Stores parsed, normalized, and user-reviewed CV extractions with evidence."""

    __tablename__ = "candidate_cv_extractions"
    __table_args__ = (
        UniqueConstraint("user_id", "file_hash", name="uq_cv_extraction_user_hash"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    company_id: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    filename: Mapped[str] = mapped_column(String(255))
    file_hash: Mapped[str] = mapped_column(String(64), index=True)
    raw_text: Mapped[str] = mapped_column(Text)
    extracted_json: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(32), default="pending_review")  # pending_review | confirmed | archived
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)


class ResumeDocument(Base):
    """Stores ATS-friendly resume versions created in Resume Studio."""

    __tablename__ = "resume_documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    company_id: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(255), default="Untitled Resume")
    track: Mapped[str] = mapped_column(String(32), default="fresher")  # fresher | experienced
    creation_method: Mapped[str] = mapped_column(String(32), default="scratch")  # cv_upload | profile_autofill | scratch
    target_role_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    target_role_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    template_id: Mapped[str] = mapped_column(String(64), default="ats_classic")
    content_json: Mapped[dict] = mapped_column(JSON, default=dict)
    ats_score_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    version_number: Mapped[int] = mapped_column(Integer, default=1)
    parent_version_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    is_finalized: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)


class UserOnboardingState(Base):
    """Persists first-login persona-specific onboarding tour state."""

    __tablename__ = "user_onboarding_states"
    __table_args__ = (
        UniqueConstraint("user_id", name="uq_user_onboarding_user"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    persona: Mapped[str] = mapped_column(String(64), default="employee")
    tour_version: Mapped[str] = mapped_column(String(32), default="3.0.0")
    status: Mapped[str] = mapped_column(String(32), default="not_started")  # not_started | in_progress | completed | skipped
    completed_steps_json: Mapped[list] = mapped_column(JSON, default=list)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)
