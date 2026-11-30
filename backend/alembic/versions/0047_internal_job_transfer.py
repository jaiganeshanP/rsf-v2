"""Link selected internal applications to governed career move decisions."""

import sqlalchemy as sa
from alembic import op

revision = "0047_internal_job_transfer"
down_revision = "0046_append_only_evidence"


def upgrade():
    if any(
        column["name"] == "transfer_decision_id"
        for column in sa.inspect(op.get_bind()).get_columns("internal_job_applications")
    ):
        # Earlier migrations can create the table from current ORM metadata.
        return
    op.add_column("internal_job_applications", sa.Column("transfer_decision_id", sa.String(32)))
    op.create_foreign_key(
        "fk_ijp_transfer_decision", "internal_job_applications", "career_move_decisions",
        ["transfer_decision_id"], ["id"], ondelete="RESTRICT",
    )
    op.create_unique_constraint("uq_ijp_transfer_decision", "internal_job_applications", ["transfer_decision_id"])


def downgrade():
    if op.get_bind().scalar(sa.text("SELECT EXISTS (SELECT 1 FROM internal_job_applications WHERE transfer_decision_id IS NOT NULL)")):
        raise RuntimeError("Linked internal transfer evidence requires this migration")
    op.drop_constraint("uq_ijp_transfer_decision", "internal_job_applications", type_="unique")
    op.drop_constraint("fk_ijp_transfer_decision", "internal_job_applications", type_="foreignkey")
    op.drop_column("internal_job_applications", "transfer_decision_id")
