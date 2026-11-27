"""Update ck_users_role to include all 9+ enterprise personas.

Revision ID: 0032_update_ck_users_role
Revises: 0031_skill_rel_and_evol_signals
"""

from alembic import op

revision = "0032_update_ck_users_role"
down_revision = "0031_skill_rel_and_evol_signals"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role",
        "users",
        "role IN ('platform_admin', 'super_admin', 'org_admin', 'hr_admin', 'dept_head', 'manager', 'employee', 'expert', 'executive', 'analyst')",
    )


def downgrade():
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role",
        "users",
        "role IN ('platform_admin', 'super_admin', 'org_admin', 'hr_admin', 'dept_head', 'manager', 'employee', 'expert')",
    )
