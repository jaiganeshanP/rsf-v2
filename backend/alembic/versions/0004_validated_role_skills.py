"""Add validated_role_skills table and job-description fields on market_job_postings.

Revision ID: 0004_validated_role_skills
Revises: 0003_org_and_admin_workflows
Create Date: 2026-11-11 11:45:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0004_validated_role_skills"
down_revision: Union[str, None] = "0003_org_and_admin_workflows"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "market_job_postings",
        sa.Column("source_url", sa.String(length=512), nullable=True),
    )
    op.add_column(
        "market_job_postings",
        sa.Column("jd_text", sa.Text(), nullable=True),
    )

    op.create_table(
        "validated_role_skills",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("framework_pixel_id", sa.String(length=64), nullable=False),
        sa.Column("skill_id", sa.String(length=64), nullable=False),
        sa.Column("pixel_id", sa.String(length=64), nullable=False),
        sa.Column("role_name", sa.String(length=255), nullable=False),
        sa.Column(
            "experience_level",
            sa.String(length=32),
            server_default="Experienced",
            nullable=False,
        ),
        sa.Column("skill_name", sa.String(length=255), nullable=False),
        sa.Column("skill_category", sa.String(length=128), nullable=False),
        sa.Column(
            "skill_type",
            sa.String(length=64),
            server_default="Role-Specific",
            nullable=False,
        ),
        sa.Column("skill_level", sa.String(length=64), nullable=False),
        sa.Column("required_proficiency", sa.Integer(), nullable=False),
        sa.Column("source_type", sa.String(length=64), nullable=False),
        sa.Column("market_frequency", sa.Float(), nullable=True),
        sa.Column("confidence_score", sa.Float(), nullable=True),
        sa.Column(
            "market_evidence",
            sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql"),
            nullable=False,
        ),
        sa.Column(
            "validation_status",
            sa.String(length=32),
            server_default="Validated",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("required_proficiency BETWEEN 1 AND 5", name="ck_vrs_proficiency"),
        sa.ForeignKeyConstraint(
            ["framework_pixel_id"], ["generated_frameworks.pixel_id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("framework_pixel_id", "pixel_id", name="uq_vrs_fw_pixel"),
    )
    op.create_index("ix_vrs_fw_pixel_id", "validated_role_skills", ["framework_pixel_id"])
    op.create_index("ix_vrs_skill_id", "validated_role_skills", ["skill_id"])
    op.create_index("ix_vrs_pixel_id", "validated_role_skills", ["pixel_id"])
    op.create_index("ix_vrs_role_name", "validated_role_skills", ["role_name"])
    op.create_index("ix_vrs_skill_name", "validated_role_skills", ["skill_name"])


def downgrade() -> None:
    op.drop_table("validated_role_skills")
    op.drop_column("market_job_postings", "jd_text")
    op.drop_column("market_job_postings", "source_url")

