"""Update ck_users_role to include org_admin and super_admin.

Revision ID: 0019_update_ck_users_role
Revises: 0018_role_identity_taxonomy
"""
from alembic import op

revision = "0019_update_ck_users_role"
down_revision = "0018_role_identity_taxonomy"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role",
        "users",
        "role IN ('platform_admin', 'super_admin', 'org_admin', 'hr_admin', 'manager', 'employee')",
    )


def downgrade():
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role",
        "users",
        "role IN ('platform_admin', 'hr_admin', 'manager', 'employee')",
    )
