"""Persist configured role identities, approved aliases and separate seniority.

Revision ID: 0018_role_identity_taxonomy
Revises: 0017_skill_identity_uniqueness
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB
JSONType = sa.JSON().with_variant(JSONB(), "postgresql")
revision = "0018_role_identity_taxonomy"
down_revision = "0017_skill_identity_uniqueness"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("seniority_levels",sa.Column("code",sa.String(32),primary_key=True),sa.Column("name",sa.String(64),unique=True,nullable=False),sa.Column("rank",sa.Integer,nullable=False),sa.Column("pathway",sa.String(64),nullable=False),sa.Column("aliases_json",JSONType,nullable=False))
    op.create_table("role_aliases",sa.Column("id",sa.Integer,primary_key=True),sa.Column("normalized_alias",sa.String(255),nullable=False),sa.Column("canonical_role_id",sa.String(64),sa.ForeignKey("role_abbreviation_mappings.canonical_role_id",ondelete="CASCADE"),nullable=False),sa.Column("is_active",sa.Boolean,nullable=False),sa.UniqueConstraint("normalized_alias","canonical_role_id",name="uq_role_alias_target"))
    op.create_index("ix_role_aliases_normalized_alias","role_aliases",["normalized_alias"])
    op.create_index("ix_role_aliases_canonical_role_id","role_aliases",["canonical_role_id"])
    op.create_table("role_seniority",sa.Column("canonical_role_id",sa.String(64),sa.ForeignKey("role_abbreviation_mappings.canonical_role_id",ondelete="CASCADE"),primary_key=True),sa.Column("seniority_code",sa.String(32),sa.ForeignKey("seniority_levels.code"),nullable=False),sa.Column("role_family",sa.String(255),nullable=False))
    op.create_index("ix_role_seniority_seniority_code","role_seniority",["seniority_code"])
    op.create_table("role_resolution_audit",sa.Column("id",sa.Integer,primary_key=True),sa.Column("query",sa.String(255),nullable=False),sa.Column("company_id",sa.String(32),sa.ForeignKey("companies.id")),sa.Column("actor_user_id",sa.Integer,sa.ForeignKey("users.id")),sa.Column("status",sa.String(32),nullable=False),sa.Column("canonical_role_id",sa.String(64),sa.ForeignKey("role_abbreviation_mappings.canonical_role_id")),sa.Column("resolution_json",JSONType,nullable=False),sa.Column("created_at",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False))
    from sqlalchemy.orm import Session
    from app.services.role_taxonomy_store import seed_role_taxonomy
    with Session(bind=op.get_bind()) as db:
        seed_role_taxonomy(db, include_references=False)
        db.flush()
        # The Alembic outer transaction owns commit/rollback.
        db.commit()


def downgrade():
    op.drop_table("role_resolution_audit")
    op.drop_table("role_seniority")
    op.drop_table("role_aliases")
    op.drop_table("seniority_levels")
    # Existing role identities are retained to protect framework/export references.
