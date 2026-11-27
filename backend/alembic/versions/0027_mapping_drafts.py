"""Add unpublished role-skill mapping drafts.

Revision ID: 0027_mapping_drafts
Revises: 724201152fe9
"""

import sqlalchemy as sa
from alembic import op


revision = "0027_mapping_drafts"
down_revision = "724201152fe9"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "mapping_drafts",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("pixel_id", sa.String(64), nullable=False),
        sa.Column("company_id", sa.String(32), sa.ForeignKey("companies.id"), nullable=False),
        sa.Column("role_id", sa.String(32), sa.ForeignKey("job_roles.id"), nullable=False),
        sa.Column("skill_id", sa.String(32), sa.ForeignKey("skills.id"), nullable=False),
        sa.Column("required_level", sa.Integer, sa.ForeignKey("proficiency_levels.level"), nullable=False),
        sa.Column("requirement_type", sa.String(64), nullable=False),
        sa.Column("importance", sa.String(32), nullable=False),
        sa.Column("reason", sa.Text, nullable=False),
        sa.Column("status", sa.String(32), server_default="Draft", nullable=False),
        sa.Column("authored_by", sa.Integer, sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("withdrawn_by", sa.Integer, sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("withdrawn_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("status IN ('Draft', 'Withdrawn')", name="ck_mapping_draft_status"),
        sa.CheckConstraint("required_level BETWEEN 1 AND 5", name="ck_mapping_draft_level"),
    )
    op.create_index("ix_mapping_drafts_company", "mapping_drafts", ["company_id"])
    op.create_index(
        "uq_mapping_drafts_live_pixel", "mapping_drafts", ["pixel_id"], unique=True,
        postgresql_where=sa.text("status = 'Draft'"), sqlite_where=sa.text("status = 'Draft'"),
    )


def downgrade():
    op.drop_table("mapping_drafts")
