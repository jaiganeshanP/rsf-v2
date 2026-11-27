"""Add department hierarchy and reviewed mapping change proposals."""
from alembic import op
import sqlalchemy as sa
revision='0016_organisation_governance'
down_revision='0015_skill_library'
branch_labels=None
depends_on=None

def upgrade():
    op.create_table('department_profiles',sa.Column('department_id',sa.String(32),sa.ForeignKey('departments.id'),primary_key=True),sa.Column('parent_department_id',sa.String(32),sa.ForeignKey('departments.id'),nullable=True),sa.Column('is_active',sa.Boolean(),nullable=False,server_default=sa.true()))
    op.create_table('mapping_change_proposals',sa.Column('id',sa.String(32),primary_key=True),sa.Column('company_id',sa.String(32),sa.ForeignKey('companies.id'),nullable=False),sa.Column('pixel_id',sa.String(64),sa.ForeignKey('role_skill_mappings.pixel_id'),nullable=False),sa.Column('requested_by',sa.Integer(),sa.ForeignKey('users.id'),nullable=False),sa.Column('reviewed_by',sa.Integer(),sa.ForeignKey('users.id'),nullable=True),sa.Column('status',sa.String(32),nullable=False),sa.Column('before_json',sa.JSON(),nullable=False),sa.Column('proposed_json',sa.JSON(),nullable=False),sa.Column('reason',sa.Text(),nullable=False),sa.Column('review_reason',sa.Text(),nullable=True),sa.Column('created_at',sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()),sa.Column('reviewed_at',sa.DateTime(timezone=True),nullable=True))
    op.create_index('ix_mapping_change_proposals_company_id','mapping_change_proposals',['company_id'])
    op.create_index('ix_mapping_change_proposals_pixel_id','mapping_change_proposals',['pixel_id'])

def downgrade():
    op.drop_table('mapping_change_proposals');op.drop_table('department_profiles')
