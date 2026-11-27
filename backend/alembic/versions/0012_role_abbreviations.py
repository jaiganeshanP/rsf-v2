"""smart_role_abbreviation_and_canonical_title_resolution

Revision ID: 0012_role_abbreviations
Revises: 0011_prior_skill_recognition
Create Date: 2026-11-16 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '0012_role_abbreviations'
down_revision: Union[str, None] = '0011_prior_skill_recognition'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    json_type = postgresql.JSONB(astext_type=sa.Text()).with_variant(sa.JSON(), "sqlite")

    # 1. role_abbreviation_mappings Table
    op.create_table(
        "role_abbreviation_mappings",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("abbreviation", sa.String(length=64), nullable=False),
        sa.Column("canonical_role_id", sa.String(length=64), nullable=False),
        sa.Column("canonical_title", sa.String(length=255), nullable=False),
        sa.Column("display_abbreviation", sa.String(length=64), nullable=True),
        sa.Column("domain", sa.String(length=255), nullable=False),
        sa.Column("industry", sa.String(length=255), nullable=False),
        sa.Column("seniority", sa.String(length=64), nullable=False),
        sa.Column("pathway_type", sa.String(length=64), nullable=False, server_default="individual_contributor"),
        sa.Column("disambiguation_hint", sa.Text(), nullable=True),
        sa.Column("is_ambiguous", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("aliases_json", json_type, nullable=False, server_default="[]"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("canonical_role_id", name="uq_role_abbrev_canonical_id"),
    )
    op.create_index("ix_role_abbrev_abbr", "role_abbreviation_mappings", ["abbreviation"], unique=False)
    op.create_index("ix_role_abbrev_canonical_title", "role_abbreviation_mappings", ["canonical_title"], unique=False)

    # 2. Add canonical_role_id to generated_frameworks
    op.add_column("generated_frameworks", sa.Column("canonical_role_id", sa.String(length=64), nullable=True))
    op.create_index("ix_generated_frameworks_canonical_role_id", "generated_frameworks", ["canonical_role_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_generated_frameworks_canonical_role_id", table_name="generated_frameworks")
    op.drop_column("generated_frameworks", "canonical_role_id")
    op.drop_index("ix_role_abbrev_canonical_title", table_name="role_abbreviation_mappings")
    op.drop_index("ix_role_abbrev_abbr", table_name="role_abbreviation_mappings")
    op.drop_table("role_abbreviation_mappings")
