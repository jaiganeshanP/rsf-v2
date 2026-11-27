"""Persist role-skill mapping publication status.

Revision ID: 0033_mapping_approval_status
Revises: 0032_update_ck_users_role
"""

import sqlalchemy as sa
from alembic import op

revision = "0033_mapping_approval_status"
down_revision = "0032_update_ck_users_role"
branch_labels = None
depends_on = None


def upgrade():
    columns = sa.inspect(op.get_bind()).get_columns("role_skill_mappings")
    if "approval_status" not in {column["name"] for column in columns}:
        op.add_column(
            "role_skill_mappings",
            sa.Column("approval_status", sa.String(32), nullable=False, server_default="Published"),
        )


def downgrade():
    op.drop_column("role_skill_mappings", "approval_status")
