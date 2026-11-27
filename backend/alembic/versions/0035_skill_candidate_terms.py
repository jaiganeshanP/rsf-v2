"""add skill_candidate_terms table for posting skill extraction and admin review

Revision ID: 0035_skill_candidate_terms
Revises: 0034_employee_resignations
Create Date: 2026-11-25 13:30:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "0035_skill_candidate_terms"
down_revision = "0034_employee_resignations"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "skill_candidate_terms",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("company_id", sa.String(length=64), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=True),
        sa.Column("term", sa.String(length=255), nullable=False),
        sa.Column("normalized_term", sa.String(length=255), nullable=False),
        sa.Column("detected_category", sa.String(length=128), nullable=False, server_default="Technical Methods"),
        sa.Column("proposed_definition", sa.Text(), nullable=True),
        sa.Column("proposed_skill_type", sa.String(length=128), nullable=False, server_default="Technical / functional / industry"),
        sa.Column("parent_skill_id", sa.String(length=64), sa.ForeignKey("skills.id", ondelete="SET NULL"), nullable=True),
        sa.Column("related_skill_ids", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("postings_count", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("employers_count", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("sample_roles_json", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("sample_employers_json", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("source_batch_uid", sa.String(length=64), nullable=True),
        sa.Column("source_name", sa.String(length=255), nullable=True),
        sa.Column("match_classification", sa.String(length=32), nullable=False, server_default="new_candidate"),
        sa.Column("matched_skill_id", sa.String(length=64), sa.ForeignKey("skills.id", ondelete="SET NULL"), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="Pending"),
        sa.Column("proposed_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("proposed_by_name", sa.String(length=255), nullable=True),
        sa.Column("proposed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reviewed_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("reviewed_by_name", sa.String(length=255), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("review_notes", sa.Text(), nullable=True),
        sa.Column("created_skill_id", sa.String(length=64), sa.ForeignKey("skills.id", ondelete="SET NULL"), nullable=True),
        sa.Column("growth_run_uid", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_skill_candidate_terms_company", "skill_candidate_terms", ["company_id"])
    op.create_index("ix_skill_candidate_terms_norm", "skill_candidate_terms", ["normalized_term"])
    op.create_index("ix_skill_candidate_terms_status", "skill_candidate_terms", ["status"])
    op.create_index("ix_skill_candidate_terms_run", "skill_candidate_terms", ["growth_run_uid"])


def downgrade() -> None:
    op.drop_index("ix_skill_candidate_terms_run", table_name="skill_candidate_terms")
    op.drop_index("ix_skill_candidate_terms_status", table_name="skill_candidate_terms")
    op.drop_index("ix_skill_candidate_terms_norm", table_name="skill_candidate_terms")
    op.drop_index("ix_skill_candidate_terms_company", table_name="skill_candidate_terms")
    op.drop_table("skill_candidate_terms")

