"""Add market postings and generated frameworks tables for v1.0 generator.

Revision ID: 0002_framework_generator_v1
Revises: 0001_initial_schema
Create Date: 2026-11-10 17:15:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0002_framework_generator_v1"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "market_sources",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("source_type", sa.String(length=64), nullable=False),
        sa.Column("license_note", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "market_job_postings",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("external_posting_id", sa.String(length=255), nullable=False),
        sa.Column("dedup_hash", sa.String(length=64), nullable=False),
        sa.Column("canonical_role", sa.String(length=255), nullable=False),
        sa.Column("domain", sa.String(length=255), nullable=True),
        sa.Column("industry", sa.String(length=255), nullable=False),
        sa.Column("geography", sa.String(length=128), nullable=False),
        sa.Column("posted_date", sa.Date(), nullable=False),
        sa.Column("raw_title", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["source_id"], ["market_sources.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("dedup_hash"),
    )
    op.create_index("ix_market_job_postings_canonical_role", "market_job_postings", ["canonical_role"])
    op.create_index("ix_market_job_postings_domain", "market_job_postings", ["domain"])
    op.create_index("ix_market_job_postings_geography", "market_job_postings", ["geography"])
    op.create_index("ix_market_job_postings_industry", "market_job_postings", ["industry"])
    op.create_index("ix_market_job_postings_posted_date", "market_job_postings", ["posted_date"])
    op.create_index("ix_market_job_postings_source_id", "market_job_postings", ["source_id"])

    op.create_table(
        "market_posting_skills",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("posting_id", sa.Integer(), nullable=False),
        sa.Column("skill_name_normalized", sa.String(length=255), nullable=False),
        sa.ForeignKeyConstraint(["posting_id"], ["market_job_postings.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("posting_id", "skill_name_normalized", name="uq_posting_skill_norm"),
    )
    op.create_index(
        "ix_market_posting_skills_posting_id", "market_posting_skills", ["posting_id"]
    )
    op.create_index(
        "ix_market_posting_skills_skill_name_normalized",
        "market_posting_skills",
        ["skill_name_normalized"],
    )

    op.create_table(
        "generated_frameworks",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("pixel_id", sa.String(length=64), nullable=False),
        sa.Column("role_name", sa.String(length=255), nullable=False),
        sa.Column("domain", sa.String(length=255), nullable=False),
        sa.Column("industry", sa.String(length=255), nullable=False),
        sa.Column("geography", sa.String(length=128), nullable=False),
        sa.Column("observation_start", sa.Date(), nullable=False),
        sa.Column("observation_end", sa.Date(), nullable=False),
        sa.Column("approval_id", sa.String(length=64), nullable=True),
        sa.Column("source_mode", sa.String(length=32), nullable=False),
        sa.Column("created_by_user_id", sa.Integer(), nullable=True),
        sa.Column(
            "response_json",
            sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["created_by_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("pixel_id"),
    )
    op.create_index("ix_generated_frameworks_pixel_id", "generated_frameworks", ["pixel_id"])
    op.create_index("ix_generated_frameworks_role_name", "generated_frameworks", ["role_name"])


def downgrade() -> None:
    op.drop_table("generated_frameworks")
    op.drop_table("market_posting_skills")
    op.drop_table("market_job_postings")
    op.drop_table("market_sources")
