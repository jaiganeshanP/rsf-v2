"""0025_enterprise_database_reliability

Revision ID: d57be6e10fc3
Revises: 0024_reconcile_schema_drift
Create Date: 2026-11-19 01:41:04.126725

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'd57be6e10fc3'
down_revision: Union[str, None] = '0024_reconcile_schema_drift'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Idempotency Records table
    op.create_table(
        'idempotency_records',
        sa.Column('idempotency_key', sa.String(length=64), primary_key=True, nullable=False),
        sa.Column('tenant_id', sa.String(length=64), nullable=True),
        sa.Column('endpoint', sa.String(length=255), nullable=False),
        sa.Column('request_hash', sa.String(length=64), nullable=False),
        sa.Column('response_status', sa.Integer(), nullable=True),
        sa.Column('response_body', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=32), server_default='PROCESSING', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index('ix_idempotency_records_expires_at', 'idempotency_records', ['expires_at'])
    op.create_index('ix_idempotency_records_tenant_id', 'idempotency_records', ['tenant_id'])

    # 2. OCC version_id columns
    op.add_column('job_roles', sa.Column('version_id', sa.Integer(), server_default='1', nullable=False))
    op.add_column('skills', sa.Column('version_id', sa.Integer(), server_default='1', nullable=False))
    op.add_column('role_skill_mappings', sa.Column('version_id', sa.Integer(), server_default='1', nullable=False))

    # 3. Tenant-scoped indexes
    op.create_index('ix_job_roles_company_title', 'job_roles', ['company_id', 'job_title'])
    op.create_index('ix_rsm_company_role_status', 'role_skill_mappings', ['company_id', 'role_id', 'lifecycle_status'])
    op.create_index('ix_employees_company_dept_mgr', 'employees', ['company_id', 'department_id', 'manager_id'])
    op.create_index('ix_skill_claims_company_status', 'employee_skill_claims', ['company_id', 'validation_status'])


def downgrade() -> None:
    op.drop_index('ix_skill_claims_company_status', table_name='employee_skill_claims')
    op.drop_index('ix_employees_company_dept_mgr', table_name='employees')
    op.drop_index('ix_rsm_company_role_status', table_name='role_skill_mappings')
    op.drop_index('ix_job_roles_company_title', table_name='job_roles')

    op.drop_column('role_skill_mappings', 'version_id')
    op.drop_column('skills', 'version_id')
    op.drop_column('job_roles', 'version_id')

    op.drop_index('ix_idempotency_records_tenant_id', table_name='idempotency_records')
    op.drop_index('ix_idempotency_records_expires_at', table_name='idempotency_records')
    op.drop_table('idempotency_records')
