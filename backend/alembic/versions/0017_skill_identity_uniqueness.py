"""Backfill immutable skill identities and prevent concurrent name duplicates."""
import re
from alembic import op
import sqlalchemy as sa
revision='0017_skill_identity_uniqueness'
down_revision='0016_organisation_governance'
branch_labels=None
depends_on=None

def upgrade():
    table=op.create_table('skill_canonical_identities',sa.Column('skill_id',sa.String(32),sa.ForeignKey('skills.id',ondelete='CASCADE'),primary_key=True),sa.Column('scope_key',sa.String(64),nullable=False),sa.Column('normalized_name',sa.String(255),nullable=False),sa.UniqueConstraint('scope_key','normalized_name',name='uq_skill_identity_scope_name'))
    bind=op.get_bind()
    rows=bind.execute(sa.text('SELECT s.id,s.name,m.company_id FROM skills s LEFT JOIN skill_library_metadata m ON m.skill_id=s.id')).all()
    values=[dict(skill_id=r.id,scope_key='company:'+r.company_id if r.company_id else 'global',normalized_name=re.sub(r'\s+',' ',r.name.strip()).casefold()) for r in rows]
    if values:op.bulk_insert(table,values)

def downgrade():op.drop_table('skill_canonical_identities')
