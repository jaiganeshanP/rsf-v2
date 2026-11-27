"""workforce_planning_module_17

Revision ID: 0014_workforce_planning
Revises: 0013_career_mobility_hub
Create Date: 2026-11-17 13:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '0014_workforce_planning'
down_revision: Union[str, None] = '0013_career_mobility_hub'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    json_type = postgresql.JSONB(astext_type=sa.Text()).with_variant(sa.JSON(), "sqlite")

    # 1. Workforce Plans
    op.create_table(
        "workforce_plans",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("company_id", sa.String(length=32), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("planning_horizon_months", sa.Integer(), nullable=False, server_default="12"),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="Draft", index=True),
        sa.Column("owner_id", sa.String(length=32), sa.ForeignKey("employees.id", ondelete="SET NULL"), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("competent_level_threshold", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("readiness_threshold", sa.Float(), nullable=False, server_default="90.0"),
        sa.Column("snapshot_data", json_type, nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )

    # 2. Workforce Plan Roles
    op.create_table(
        "workforce_plan_roles",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("plan_id", sa.String(length=32), sa.ForeignKey("workforce_plans.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("role_id", sa.String(length=32), sa.ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False, index=True),
        sa.Column("current_headcount", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("annual_attrition_rate", sa.Float(), nullable=False, server_default="0.10"),
        sa.Column("planned_headcount", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("expected_exits", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("net_positions_to_fill", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("internal_pipeline_ready_now", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("internal_pipeline_ready_future", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("filled_from_internal", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("external_hires_needed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.UniqueConstraint("plan_id", "role_id", name="uq_plan_role"),
    )

    # 3. Workforce Plan Skills
    op.create_table(
        "workforce_plan_skills",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("plan_id", sa.String(length=32), sa.ForeignKey("workforce_plans.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("skill_id", sa.String(length=32), sa.ForeignKey("skills.id", ondelete="RESTRICT"), nullable=False, index=True),
        sa.Column("growth_adjustment", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("growth_adjustment_source", sa.String(length=64), nullable=False, server_default="Manual"),
        sa.Column("demand_today", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("demand_planned", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("adjusted_planned_demand", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("supply", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("shortfall", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("coverage_pct", sa.Float(), nullable=False, server_default="100.0"),
        sa.Column("risk_rating", sa.String(length=32), nullable=False, server_default="Low"),
        sa.Column("trend", sa.String(length=32), nullable=False, server_default="Stable"),
        sa.Column("validated_assessment_share", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("confidence", sa.String(length=32), nullable=False, server_default="Medium"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.UniqueConstraint("plan_id", "skill_id", name="uq_plan_skill"),
    )


def downgrade() -> None:
    op.drop_table("workforce_plan_skills")
    op.drop_table("workforce_plan_roles")
    op.drop_table("workforce_plans")

