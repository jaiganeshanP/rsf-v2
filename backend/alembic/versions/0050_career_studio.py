"""Add Career Intelligence CV extraction, Resume Studio, and Onboarding tables.

Revision ID: 0050_career_studio
Revises: 0049_pixel_courses_integration
Create Date: 2026-12-01 11:25:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0050_career_studio"
down_revision = "0049_pixel_courses_integration"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "candidate_cv_extractions",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("company_id", sa.String(length=32), nullable=True),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("file_hash", sa.String(length=64), nullable=False),
        sa.Column("raw_text", sa.Text(), nullable=False),
        sa.Column("extracted_json", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "file_hash", name="uq_cv_extraction_user_hash"),
    )
    op.create_index("ix_candidate_cv_extractions_user_id", "candidate_cv_extractions", ["user_id"])
    op.create_index("ix_candidate_cv_extractions_company_id", "candidate_cv_extractions", ["company_id"])
    op.create_index("ix_candidate_cv_extractions_file_hash", "candidate_cv_extractions", ["file_hash"])

    op.create_table(
        "resume_documents",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("company_id", sa.String(length=32), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("track", sa.String(length=32), nullable=False),
        sa.Column("creation_method", sa.String(length=32), nullable=False),
        sa.Column("target_role_id", sa.String(length=32), nullable=True),
        sa.Column("target_role_name", sa.String(length=255), nullable=True),
        sa.Column("template_id", sa.String(length=64), nullable=False),
        sa.Column("content_json", sa.JSON(), nullable=False),
        sa.Column("ats_score_json", sa.JSON(), nullable=True),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("parent_version_id", sa.String(length=36), nullable=True),
        sa.Column("is_finalized", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_resume_documents_user_id", "resume_documents", ["user_id"])
    op.create_index("ix_resume_documents_company_id", "resume_documents", ["company_id"])

    op.create_table(
        "user_onboarding_states",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("persona", sa.String(length=64), nullable=False),
        sa.Column("tour_version", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("completed_steps_json", sa.JSON(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", name="uq_user_onboarding_user"),
    )
    op.create_index("ix_user_onboarding_states_user_id", "user_onboarding_states", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_user_onboarding_states_user_id", table_name="user_onboarding_states")
    op.drop_table("user_onboarding_states")
    op.drop_index("ix_resume_documents_company_id", table_name="resume_documents")
    op.drop_index("ix_resume_documents_user_id", table_name="resume_documents")
    op.drop_table("resume_documents")
    op.drop_index("ix_candidate_cv_extractions_file_hash", table_name="candidate_cv_extractions")
    op.drop_index("ix_candidate_cv_extractions_company_id", table_name="candidate_cv_extractions")
    op.drop_index("ix_candidate_cv_extractions_user_id", table_name="candidate_cv_extractions")
    op.drop_table("candidate_cv_extractions")
