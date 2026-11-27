"""Skill library ownership and versioned metadata."""
from alembic import op
import sqlalchemy as sa
revision = "0015_skill_library"
down_revision = "0014_workforce_planning"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("skill_library_metadata",
        sa.Column("skill_id", sa.String(32), sa.ForeignKey("skills.id"), primary_key=True),
        sa.Column("company_id", sa.String(32), sa.ForeignKey("companies.id"), nullable=True),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False))
    op.create_index("ix_skill_library_metadata_company_id", "skill_library_metadata", ["company_id"])

def downgrade():
    op.drop_table("skill_library_metadata")
