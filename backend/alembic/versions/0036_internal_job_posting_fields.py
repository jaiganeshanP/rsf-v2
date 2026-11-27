"""Add the internal job posting fields already used by the ORM."""

import sqlalchemy as sa
from alembic import op

revision = "0036_internal_job_posting_fields"
down_revision = "0035_skill_candidate_terms"
branch_labels = None
depends_on = None


def upgrade() -> None:
    table = "internal_job_postings"
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if not insp.has_table(table):
        from app.models import InternalJobPosting
        InternalJobPosting.__table__.create(bind)
        return
    present = {column["name"] for column in insp.get_columns(table)}
    columns = (
        sa.Column("workforce_plan_id", sa.String(64)),
        sa.Column("headcount", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("responsibilities", sa.Text()),
        sa.Column("hiring_justification", sa.Text()),
        sa.Column("approval_status", sa.String(32), nullable=False, server_default="Published"),
        sa.Column("rejection_reason", sa.Text()),
        sa.Column("admin_comments", sa.Text()),
        sa.Column("approved_by_user_id", sa.Integer()),
        sa.Column("approved_at", sa.DateTime(timezone=True)),
    )
    for column in columns:
        if column.name not in present:
            op.add_column(table, column)
    if "approved_by_user_id" not in present:
        op.create_foreign_key(
            "fk_internal_job_postings_approved_by", table, "users",
            ["approved_by_user_id"], ["id"], ondelete="SET NULL",
        )


def downgrade() -> None:
    # Fields can predate this repair and may contain business records.
    raise RuntimeError("Downgrading this additive repair could remove posting data")
