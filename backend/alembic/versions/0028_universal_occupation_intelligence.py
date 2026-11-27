"""Add Universal Occupation and Designation Intelligence architecture.

Revision ID: 0028_universal_occ_intel
Revises: 0027_mapping_drafts
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0028_universal_occ_intel"
down_revision = "0027_mapping_drafts"
branch_labels = None
depends_on = None


def upgrade():
    # 1. Occupational Sectors
    op.create_table(
        "occupational_sectors",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(64), unique=True, nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_occupational_sectors_code", "occupational_sectors", ["code"])

    # 2. Occupational Industries
    op.create_table(
        "occupational_industries",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("occupational_sectors.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("code", sa.String(64), unique=True, nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("esco_sector_code", sa.String(64), nullable=True),
        sa.Column("naics_code", sa.String(64), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_occupational_industries_code", "occupational_industries", ["code"])
    op.create_index("ix_occupational_industries_sector", "occupational_industries", ["sector_id"])

    # 3. Business Functions
    op.create_table(
        "business_functions",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(64), unique=True, nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_business_functions_code", "business_functions", ["code"])

    # 4. Occupation Families
    op.create_table(
        "occupation_families",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("function_id", sa.Integer(), sa.ForeignKey("business_functions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("family_code", sa.String(64), unique=True, nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("onet_soc_major", sa.String(16), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_occupation_families_code", "occupation_families", ["family_code"])

    # 5. Canonical Occupations (ESCO & O*NET aligned)
    op.create_table(
        "canonical_occupations",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("family_id", sa.Integer(), sa.ForeignKey("occupation_families.id", ondelete="SET NULL"), nullable=True),
        sa.Column("standard_title", sa.String(255), nullable=False),
        sa.Column("display_title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("onet_soc_code", sa.String(16), nullable=True),
        sa.Column("esco_uri", sa.String(512), nullable=True),
        sa.Column("is_management", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("management_level", sa.String(64), server_default="None", nullable=False),
        sa.Column("typical_min_experience_years", sa.Integer(), server_default="0", nullable=False),
        sa.Column("typical_max_experience_years", sa.Integer(), server_default="30", nullable=False),
        sa.Column("provenance_source", sa.String(64), server_default="standard_catalog", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_canonical_occupations_title", "canonical_occupations", ["standard_title"])
    op.create_index("ix_canonical_occupations_onet", "canonical_occupations", ["onet_soc_code"])

    # 6. Occupation Industry Crosswalk (M:N Associative Matrix)
    op.create_table(
        "occupation_industry_crosswalk",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("occupation_id", sa.String(64), sa.ForeignKey("canonical_occupations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("industry_id", sa.Integer(), sa.ForeignKey("occupational_industries.id", ondelete="CASCADE"), nullable=False),
        sa.Column("is_primary", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("industry_specific_notes", sa.Text(), nullable=True),
        sa.UniqueConstraint("occupation_id", "industry_id", name="uq_occ_ind_crosswalk"),
    )
    op.create_index("ix_occ_ind_crosswalk_occ", "occupation_industry_crosswalk", ["occupation_id"])
    op.create_index("ix_occ_ind_crosswalk_ind", "occupation_industry_crosswalk", ["industry_id"])

    # 7. Universal Title & Designation Patterns
    op.create_table(
        "universal_title_patterns",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("raw_pattern", sa.String(255), nullable=False),
        sa.Column("normalized_title", sa.String(255), nullable=False),
        sa.Column("canonical_occupation_id", sa.String(64), sa.ForeignKey("canonical_occupations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("recognized_designation", sa.String(128), nullable=True),
        sa.Column("seniority_level", sa.String(64), nullable=False),
        sa.Column("organizational_grade", sa.String(64), nullable=True),
        sa.Column("management_scope", sa.String(64), nullable=True),
        sa.Column("disambiguation_context", sa.String(128), nullable=True),
        sa.Column("provenance_source", sa.String(64), server_default="standard_catalog", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_title_patterns_norm", "universal_title_patterns", ["normalized_title"])
    op.create_index("ix_title_patterns_occ", "universal_title_patterns", ["canonical_occupation_id"])

    # 8. Contextual Abbreviation Matrix
    op.create_table(
        "contextual_abbreviation_matrix",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("abbreviation", sa.String(32), nullable=False),
        sa.Column("canonical_occupation_id", sa.String(64), sa.ForeignKey("canonical_occupations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("qualifying_industry_id", sa.Integer(), sa.ForeignKey("occupational_industries.id", ondelete="SET NULL"), nullable=True),
        sa.Column("qualifying_function_id", sa.Integer(), sa.ForeignKey("business_functions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("disambiguation_hint", sa.Text(), nullable=False),
        sa.Column("confidence_weight", sa.Float(), server_default="1.0", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_abbreviation_matrix_abbr", "contextual_abbreviation_matrix", ["abbreviation"])

    # 9. Universal Progression Paths (Multi-Directional Pathways)
    op.create_table(
        "universal_progression_paths",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("source_occupation_id", sa.String(64), sa.ForeignKey("canonical_occupations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("target_occupation_id", sa.String(64), sa.ForeignKey("canonical_occupations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("pathway_category", sa.String(64), nullable=False),
        sa.Column("typical_years_to_transition", sa.Numeric(3, 1), nullable=True),
        sa.Column("critical_bridging_competencies", sa.JSON(), server_default="[]", nullable=False),
        sa.Column("industry_id", sa.Integer(), sa.ForeignKey("occupational_industries.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_progression_source", "universal_progression_paths", ["source_occupation_id"])
    op.create_index("ix_progression_target", "universal_progression_paths", ["target_occupation_id"])

    # 10. Taxonomy Review Queue (Unlisted & Ambiguous Occupations)
    op.create_table(
        "taxonomy_review_queue",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=True),
        sa.Column("submitted_title", sa.String(512), nullable=False),
        sa.Column("submitted_context_json", sa.JSON(), nullable=True),
        sa.Column("inferred_occupation_id", sa.String(64), sa.ForeignKey("canonical_occupations.id", ondelete="SET NULL"), nullable=True),
        sa.Column("inferred_seniority", sa.String(64), nullable=True),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("status", sa.String(32), server_default="Pending Review", nullable=False),
        sa.Column("reviewed_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("review_notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_taxonomy_review_status", "taxonomy_review_queue", ["status"])
    op.create_index("ix_taxonomy_review_tenant", "taxonomy_review_queue", ["tenant_id"])


def downgrade():
    op.drop_table("taxonomy_review_queue")
    op.drop_table("universal_progression_paths")
    op.drop_table("contextual_abbreviation_matrix")
    op.drop_table("universal_title_patterns")
    op.drop_table("occupation_industry_crosswalk")
    op.drop_table("canonical_occupations")
    op.drop_table("occupation_families")
    op.drop_table("business_functions")
    op.drop_table("occupational_industries")
    op.drop_table("occupational_sectors")
