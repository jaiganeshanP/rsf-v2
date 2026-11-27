"""Add industry competency variations and taxonomy role requests tables.

Revision ID: 0022_industry_taxonomy
Revises: 0021_canonical_role_references
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0022_industry_taxonomy"
down_revision = "0021_canonical_role_references"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)
    has_variations = insp.has_table("industry_competency_variations")
    has_requests = insp.has_table("taxonomy_role_requests")

    if not has_variations:
        op.create_table(
            "industry_competency_variations",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("skill_id", sa.String(length=32), nullable=True),
            sa.Column("skill_name", sa.String(length=255), nullable=False),
            sa.Column("industry", sa.String(length=255), nullable=False),
            sa.Column("domain", sa.String(length=255), nullable=False),
            sa.Column("level", sa.Integer(), nullable=False),
            sa.Column("role_context", sa.String(length=255), nullable=True),
            sa.Column("variation_descriptor", sa.Text(), nullable=False),
            sa.Column("observable_criteria_json", sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql"), nullable=False),
            sa.Column("source_reference", sa.String(length=255), nullable=True),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.CheckConstraint("level BETWEEN 1 AND 5", name="ck_variation_level"),
            sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="SET NULL"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_ind_comp_var_domain", "industry_competency_variations", ["domain"])
        op.create_index("ix_ind_comp_var_industry", "industry_competency_variations", ["industry"])
        op.create_index("ix_ind_comp_var_level", "industry_competency_variations", ["level"])
        op.create_index("ix_ind_comp_var_skill_id", "industry_competency_variations", ["skill_id"])
        op.create_index("ix_ind_comp_var_skill_name", "industry_competency_variations", ["skill_name"])

    if not has_requests:
        op.create_table(
            "taxonomy_role_requests",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("query", sa.String(length=255), nullable=False),
            sa.Column("suggested_title", sa.String(length=255), nullable=False),
            sa.Column("domain", sa.String(length=255), nullable=False),
            sa.Column("industry", sa.String(length=255), nullable=False),
            sa.Column("specialization", sa.String(length=255), nullable=True),
            sa.Column("seniority", sa.String(length=64), nullable=True),
            sa.Column("notes", sa.Text(), nullable=True),
            sa.Column("requested_by_user_id", sa.Integer(), nullable=True),
            sa.Column("company_id", sa.String(length=32), nullable=True),
            sa.Column("status", sa.String(length=32), nullable=False, server_default=sa.text("'PENDING_REVIEW'")),
            sa.Column("admin_notes", sa.Text(), nullable=True),
            sa.Column("reviewed_by_user_id", sa.Integer(), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
            sa.CheckConstraint("status IN ('PENDING_REVIEW', 'APPROVED', 'REJECTED')", name="ck_role_request_status"),
            sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
            sa.ForeignKeyConstraint(["requested_by_user_id"], ["users.id"]),
            sa.ForeignKeyConstraint(["reviewed_by_user_id"], ["users.id"]),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_tax_role_req_domain", "taxonomy_role_requests", ["domain"])
        op.create_index("ix_tax_role_req_industry", "taxonomy_role_requests", ["industry"])
        op.create_index("ix_tax_role_req_query", "taxonomy_role_requests", ["query"])
        op.create_index("ix_tax_role_req_status", "taxonomy_role_requests", ["status"])


def downgrade():
    op.drop_table("taxonomy_role_requests")
    op.drop_table("industry_competency_variations")
