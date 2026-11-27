"""Index case-insensitive organisation role titles."""

from alembic import op
import sqlalchemy as sa

revision = "0038_role_search_index"
down_revision = "0037_governed_role_aliases"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index(
        "ix_job_roles_lower_title_company",
        "job_roles",
        [sa.text("lower(job_title)"), "company_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_job_roles_lower_title_company", table_name="job_roles")
