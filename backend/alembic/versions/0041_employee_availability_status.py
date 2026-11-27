"""Add availability_status to employees table.

Revision ID: 0041_employee_availability_status
Revises: 0040_internal_app_review_fields
Create Date: 2026-11-27
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0041_employee_availability_status"
down_revision: Union[str, None] = "0040_internal_app_review_fields"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if insp.has_table("alembic_version"):
        op.alter_column("alembic_version", "version_num", type_=sa.String(128))
    emp_cols = {col["name"] for col in insp.get_columns("employees")}
    if "availability_status" not in emp_cols:
        op.add_column(
            "employees",
            sa.Column(
                "availability_status",
                sa.String(length=64),
                nullable=False,
                server_default="Available",
            ),
        )


def downgrade() -> None:
    op.drop_column("employees", "availability_status")
