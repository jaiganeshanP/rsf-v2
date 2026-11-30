"""Create the recruitment integration audit table used by Internal Jobs."""

import sqlalchemy as sa
from alembic import op

revision = "0044_recruitment_sync_audit"
down_revision = "0043_company_framework_review"


def upgrade():
    # Some installations created this model via metadata before it had a migration.
    if sa.inspect(op.get_bind()).has_table("recruitment_integration_syncs"):
        return

    op.create_table(
        "recruitment_integration_syncs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company_id", sa.String(32), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False),
        sa.Column("system_name", sa.String(64), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("records_synced", sa.Integer(), nullable=False),
        sa.Column("records_failed", sa.Integer(), nullable=False),
        sa.Column("details_json", sa.Text()),
        sa.Column("synced_by_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index(
        "ix_recruitment_integration_syncs_company_id", "recruitment_integration_syncs", ["company_id"]
    )


def downgrade():
    # The earlier application already used this table. Retain its audit history.
    pass
