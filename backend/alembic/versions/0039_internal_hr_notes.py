"""Repair the internal application review-note schema drift.

This is additive only: existing application records and review history remain
untouched.  The migration is safe to apply to the dedicated test database and
to future environments that are missing the ORM-backed column.
"""

import sqlalchemy as sa
from alembic import op


revision = "0039_internal_hr_notes"
down_revision = "0038_role_search_index"
branch_labels = None
depends_on = None


def upgrade() -> None:
    table = "internal_job_applications"
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if not insp.has_table(table):
        from app.models import InternalJobApplication
        InternalJobApplication.__table__.create(bind)
        return
    present = {column["name"] for column in insp.get_columns(table)}
    if "hr_notes" not in present:
        op.add_column(table, sa.Column("hr_notes", sa.Text(), nullable=True))


def downgrade() -> None:
    # This repair may contain business review notes after deployment.
    raise RuntimeError("Downgrading this additive repair could remove HR review notes")
