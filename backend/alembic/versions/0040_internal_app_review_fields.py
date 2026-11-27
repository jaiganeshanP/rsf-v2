"""Add ORM-backed internal application review fields without replacing data."""

import sqlalchemy as sa
from alembic import op


revision = "0040_internal_app_review_fields"
down_revision = "0039_internal_hr_notes"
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
    if "reviewed_by_user_id" not in present:
        op.add_column(table, sa.Column("reviewed_by_user_id", sa.Integer(), nullable=True))
        op.create_foreign_key(
            "fk_internal_job_applications_reviewed_by", table, "users",
            ["reviewed_by_user_id"], ["id"], ondelete="SET NULL",
        )
    if "reviewed_at" not in present:
        op.add_column(table, sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    raise RuntimeError("Downgrading this additive repair could remove HR review history")
