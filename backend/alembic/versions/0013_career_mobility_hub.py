"""career_mobility_hub_cm01_to_cm16

Revision ID: 0013_career_mobility_hub
Revises: 0012_role_abbreviations
Create Date: 2026-11-17 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '0013_career_mobility_hub'
down_revision: Union[str, None] = '0012_role_abbreviations'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    json_type = postgresql.JSONB(astext_type=sa.Text()).with_variant(sa.JSON(), "sqlite")

    # 1. Company Mobility Settings
    op.create_table(
        "company_mobility_settings",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("company_id", sa.String(length=32), sa.ForeignKey("companies.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("low_new_skills_max", sa.Integer(), nullable=False, server_default="2"),
        sa.Column("low_level_points_max", sa.Integer(), nullable=False, server_default="14"),
        sa.Column("medium_new_skills_max", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("medium_level_points_max", sa.Integer(), nullable=False, server_default="22"),
        sa.Column("count_self_assessed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("ready_now_percent", sa.Float(), nullable=False, server_default="90.0"),
        sa.Column("ready_6_12_months_percent", sa.Float(), nullable=False, server_default="70.0"),
        sa.Column("ready_12_24_months_percent", sa.Float(), nullable=False, server_default="50.0"),
        sa.Column("mandatory_skills_only", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )

    # 2. Career Paths
    op.create_table(
        "career_paths",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("company_id", sa.String(length=32), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("from_role_id", sa.String(length=32), sa.ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False, index=True),
        sa.Column("to_role_id", sa.String(length=32), sa.ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False, index=True),
        sa.Column("movement_type", sa.String(length=64), nullable=False),
        sa.Column("level_change", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("typical_months_in_role", sa.Integer(), nullable=True),
        sa.Column("extra_requirements", json_type, nullable=True),
        sa.Column("approval_required", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="Draft", index=True),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("created_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("archived_reason", sa.Text(), nullable=True),
        sa.Column("review_flag", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.UniqueConstraint("company_id", "from_role_id", "to_role_id", "version", name="uq_career_paths_company_roles_version"),
    )

    # 3. Career Path Suggestions
    op.create_table(
        "career_path_suggestions",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("company_id", sa.String(length=32), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("from_role_id", sa.String(length=32), sa.ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("to_role_id", sa.String(length=32), sa.ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("movement_type", sa.String(length=64), nullable=False),
        sa.Column("level_change", sa.Integer(), nullable=False),
        sa.Column("skill_overlap_percent", sa.Float(), nullable=False),
        sa.Column("level_points_to_close", sa.Integer(), nullable=False),
        sa.Column("move_difficulty", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="Suggested"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )

    # 4. Employee Career Aspirations
    op.create_table(
        "employee_career_aspirations",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("employee_id", sa.String(length=32), sa.ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("target_role_id", sa.String(length=32), sa.ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("aspiration_type", sa.String(length=32), nullable=False),
        sa.Column("shared_with_manager", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.UniqueConstraint("employee_id", "aspiration_type", name="uq_emp_aspiration_type"),
        sa.UniqueConstraint("employee_id", "target_role_id", name="uq_emp_target_role"),
    )

    # 5. Career Move Decisions
    op.create_table(
        "career_move_decisions",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("company_id", sa.String(length=32), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("employee_id", sa.String(length=32), sa.ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("from_role_id", sa.String(length=32), sa.ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("to_role_id", sa.String(length=32), sa.ForeignKey("job_roles.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("career_path_id", sa.String(length=32), sa.ForeignKey("career_paths.id", ondelete="SET NULL"), nullable=True),
        sa.Column("decision_status", sa.String(length=32), nullable=False, server_default="PROPOSED"),
        sa.Column("is_skip_level_or_track_change", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("proposed_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("manager_approver_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("hr_approver_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("executive_approver_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("readiness_percentage", sa.Float(), nullable=True),
        sa.Column("readiness_band", sa.String(length=64), nullable=True),
        sa.Column("effective_date", sa.Date(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("career_move_decisions")
    op.drop_table("employee_career_aspirations")
    op.drop_table("career_path_suggestions")
    op.drop_table("career_paths")
    op.drop_table("company_mobility_settings")
