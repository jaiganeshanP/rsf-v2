"""Persist source-backed canonical IDs without changing existing exports.

Revision ID: 0021_canonical_role_references
Revises: 0020_auth_email_tokens
"""
from alembic import op
import sqlalchemy as sa
revision="0021_canonical_role_references"
down_revision="0020_auth_email_tokens"
branch_labels=None
depends_on=None


def upgrade():
    op.create_table("canonical_role_references",sa.Column("canonical_role_id",sa.String(64),primary_key=True),sa.Column("job_role_id",sa.String(32),sa.ForeignKey("job_roles.id",ondelete="CASCADE"),unique=True),sa.Column("universal_role_id",sa.Integer,sa.ForeignKey("universal_roles.id",ondelete="CASCADE"),unique=True),sa.Column("taxonomy_role_id",sa.Integer,sa.ForeignKey("taxonomy_roles.id",ondelete="CASCADE"),unique=True),sa.Column("mapping_id",sa.Integer,sa.ForeignKey("role_abbreviation_mappings.id",ondelete="CASCADE"),unique=True),sa.CheckConstraint("(CASE WHEN job_role_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN universal_role_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN taxonomy_role_id IS NOT NULL THEN 1 ELSE 0 END + CASE WHEN mapping_id IS NOT NULL THEN 1 ELSE 0 END) = 1",name="ck_canonical_exactly_one_source"))
    from sqlalchemy.orm import Session
    from app.services.role_taxonomy_store import register_source_identities
    with Session(bind=op.get_bind()) as db:
        register_source_identities(db)
        db.commit()


def downgrade():
    op.drop_table("canonical_role_references")
