"""Add employee resignations and confirmed exits to workforce planning.

Revision ID: 0034_employee_resignations
Revises: 0033_mapping_approval_status
Create Date: 2026-11-24
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '0034_employee_resignations'
down_revision: Union[str, None] = '0033_mapping_approval_status'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # 1. Add confirmed_exits column to workforce_plan_roles if not exists
    wfr_cols = {col["name"] for col in insp.get_columns("workforce_plan_roles")}
    if "confirmed_exits" not in wfr_cols:
        op.add_column(
            "workforce_plan_roles",
            sa.Column("confirmed_exits", sa.Integer(), nullable=False, server_default="0"),
        )

    # 2. Create employee_resignations table if not exists
    if not insp.has_table("employee_resignations"):
        op.create_table(
            "employee_resignations",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("resignation_uid", sa.String(length=64), unique=True, nullable=False, index=True),
            sa.Column("company_id", sa.String(length=32), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("employee_id", sa.String(length=32), sa.ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("role_id", sa.String(length=32), sa.ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("department_id", sa.String(length=32), sa.ForeignKey("departments.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("resignation_date", sa.Date(), nullable=False),
            sa.Column("last_working_date", sa.Date(), nullable=False),
            sa.Column("replacement_deadline", sa.Date(), nullable=False),
            sa.Column("status", sa.String(length=32), nullable=False, server_default="Confirmed"),
            sa.Column("reason", sa.String(length=255), nullable=True),
            sa.Column("created_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        )


def downgrade() -> None:
    op.drop_table("employee_resignations")
    op.drop_column("workforce_plan_roles", "confirmed_exits")
