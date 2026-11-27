"""Use the existing review queue for complete organisation framework imports."""

import sqlalchemy as sa
from alembic import op

revision = "0043_company_framework_review"
down_revision = "0042_framework_import_scope"


def upgrade():
    op.add_column("mapping_change_proposals", sa.Column(
        "import_batch_id", sa.Integer(), sa.ForeignKey("data_import_batches.id"), unique=True,
    ))
    op.drop_constraint("ck_mapping_proposal_target", "mapping_change_proposals", type_="check")
    op.create_check_constraint(
        "ck_mapping_proposal_target", "mapping_change_proposals",
        "(CASE WHEN pixel_id IS NULL THEN 0 ELSE 1 END + "
        "CASE WHEN draft_id IS NULL THEN 0 ELSE 1 END + "
        "CASE WHEN import_batch_id IS NULL THEN 0 ELSE 1 END) = 1",
    )


def downgrade():
    if op.get_bind().scalar(sa.text("SELECT EXISTS (SELECT 1 FROM mapping_change_proposals WHERE import_batch_id IS NOT NULL)")):
        raise RuntimeError("Company framework review records require this migration")
    op.drop_constraint("ck_mapping_proposal_target", "mapping_change_proposals", type_="check")
    op.drop_column("mapping_change_proposals", "import_batch_id")
    op.create_check_constraint(
        "ck_mapping_proposal_target", "mapping_change_proposals",
        "(pixel_id IS NOT NULL AND draft_id IS NULL) OR (pixel_id IS NULL AND draft_id IS NOT NULL)",
    )
