"""Add Skill Relationships and Evolution Signals tables.

Revision ID: 0031_skill_rel_and_evol_signals
Revises: 0030_emp_progress_org_issues
"""

import sqlalchemy as sa
from alembic import op

revision = "0031_skill_rel_and_evol_signals"
down_revision = "0030_emp_progress_org_issues"
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    existing_tables = set(inspector.get_table_names())

    # 1. Skill Relationships Table (M03 / Dedicated Graph)
    if "skill_relationships" not in existing_tables:
        op.create_table(
            "skill_relationships",
            sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
            sa.Column("source_skill_id", sa.String(32), sa.ForeignKey("skills.id", ondelete="RESTRICT"), nullable=False, index=True),
            sa.Column("target_skill_id", sa.String(32), sa.ForeignKey("skills.id", ondelete="RESTRICT"), nullable=False, index=True),
            sa.Column("relationship_type", sa.String(32), nullable=False),
            sa.Column("is_directed", sa.Boolean(), nullable=False, server_default=sa.text("true")),
            sa.Column("confidence_score", sa.Float(), nullable=False, server_default=sa.text("1.0")),
            sa.Column("source", sa.String(64), nullable=False, server_default=sa.text("'curated'")),
            sa.Column("evidence", sa.JSON(), nullable=True),
            sa.Column("approval_status", sa.String(32), nullable=False, server_default=sa.text("'approved'")),
            sa.Column("approved_by_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
            sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.CheckConstraint("source_skill_id <> target_skill_id", name="ck_skill_rel_no_self_loop"),
            sa.CheckConstraint(
                "relationship_type IN ('prerequisite', 'part_of', 'related_to', 'used_with', 'alternative_to', 'builds_on', 'supersedes')",
                name="ck_skill_rel_type",
            ),
            sa.UniqueConstraint("source_skill_id", "target_skill_id", "relationship_type", name="uq_skill_rel_source_target_type"),
        )
        op.create_index("idx_skill_rel_outgoing", "skill_relationships", ["source_skill_id", "relationship_type", "approval_status"])
        op.create_index("idx_skill_rel_incoming", "skill_relationships", ["target_skill_id", "relationship_type", "approval_status"])

    # 2. Evolution Signals Table (M18 / RE-01 to RE-14)
    if "evolution_signals" not in existing_tables:
        op.create_table(
            "evolution_signals",
            sa.Column("id", sa.String(64), primary_key=True),
            sa.Column("company_id", sa.String(32), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=True, index=True),
            sa.Column("name", sa.String(255), nullable=False),
            sa.Column("source", sa.String(255), nullable=False),
            sa.Column("signal_type", sa.String(64), nullable=False, server_default=sa.text("'Emerging Skill Demand'")),
            sa.Column("direction", sa.Float(), nullable=False, server_default=sa.text("0.25")),
            sa.Column("reliability", sa.Float(), nullable=False, server_default=sa.text("0.85")),
            sa.Column("evidence_date", sa.Date(), nullable=False),
            sa.Column("summary", sa.Text(), nullable=False),
            sa.Column("license_note", sa.String(512), nullable=False),
            sa.Column("status", sa.String(64), nullable=False, server_default=sa.text("'Under Expert Review'")),
            sa.Column("decision", sa.String(64), nullable=True),
            sa.Column("comment", sa.Text(), nullable=True),
            sa.Column("reviewed_by_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        )


def downgrade():
    op.drop_table("evolution_signals")
    op.drop_table("skill_relationships")

