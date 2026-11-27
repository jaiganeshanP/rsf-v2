"""Scope framework import batches and allow review of new mapping drafts."""

import sqlalchemy as sa
from alembic import op

revision = "0042_framework_import_scope"
down_revision = "0041_employee_availability_status"


def upgrade():
    op.add_column("data_import_batches", sa.Column("company_id", sa.String(32), sa.ForeignKey("companies.id")))
    op.create_index("ix_data_import_batches_company_id", "data_import_batches", ["company_id"])
    op.add_column("mapping_change_proposals", sa.Column("draft_id", sa.String(32), sa.ForeignKey("mapping_drafts.id"), unique=True))
    op.alter_column("mapping_change_proposals", "pixel_id", nullable=True)
    op.create_check_constraint("ck_mapping_proposal_target", "mapping_change_proposals",
        "(pixel_id IS NOT NULL AND draft_id IS NULL) OR (pixel_id IS NULL AND draft_id IS NOT NULL)")
    op.drop_constraint("ck_mapping_draft_status", "mapping_drafts", type_="check")
    op.create_check_constraint("ck_mapping_draft_status", "mapping_drafts",
        "status IN ('Draft', 'Withdrawn', 'Published', 'Changes Requested')")


def downgrade():
    connection = op.get_bind()
    if connection.scalar(sa.text("SELECT EXISTS (SELECT 1 FROM mapping_change_proposals WHERE draft_id IS NOT NULL)")):
        raise RuntimeError("New mapping review records require this migration")
    op.drop_constraint("ck_mapping_draft_status", "mapping_drafts", type_="check")
    op.create_check_constraint("ck_mapping_draft_status", "mapping_drafts", "status IN ('Draft', 'Withdrawn')")
    op.drop_constraint("ck_mapping_proposal_target", "mapping_change_proposals", type_="check")
    op.alter_column("mapping_change_proposals", "pixel_id", nullable=False)
    op.drop_column("mapping_change_proposals", "draft_id")
    op.drop_index("ix_data_import_batches_company_id", table_name="data_import_batches")
    op.drop_column("data_import_batches", "company_id")
