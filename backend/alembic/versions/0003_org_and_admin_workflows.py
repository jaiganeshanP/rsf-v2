"""Add framework_approvals table for Admin Portal approval workflow.

Revision ID: 0003_org_and_admin_workflows
Revises: 0002_framework_generator_v1
Create Date: 2026-11-10 17:48:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_org_and_admin_workflows"
down_revision: Union[str, None] = "0002_framework_generator_v1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "framework_approvals",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("approval_uid", sa.String(length=64), nullable=False),
        sa.Column("framework_pixel_id", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("reviewed_by_user_id", sa.Integer(), nullable=True),
        sa.Column("decision_note", sa.Text(), nullable=True),
        sa.Column(
            "decided_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["framework_pixel_id"], ["generated_frameworks.pixel_id"]),
        sa.ForeignKeyConstraint(["reviewed_by_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("approval_uid"),
    )
    op.create_index("ix_framework_approvals_approval_uid", "framework_approvals", ["approval_uid"])
    op.create_index(
        "ix_framework_approvals_framework_pixel_id",
        "framework_approvals",
        ["framework_pixel_id"],
    )


def downgrade() -> None:
    op.drop_table("framework_approvals")

