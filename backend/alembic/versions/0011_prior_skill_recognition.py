"""prior_skill_recognition_and_competency_validation_engine

Revision ID: 0011_prior_skill_recognition_engine
Revises: 0010_adaptive_skill_mapping
Create Date: 2026-11-16 17:15:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '0011_prior_skill_recognition'
down_revision: Union[str, None] = '0010_adaptive_skill_mapping'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    json_type = postgresql.JSONB(astext_type=sa.Text()).with_variant(sa.JSON(), "sqlite")

    # -------------------------------------------------------------
    # 1. employee_evidence_submissions Table
    # -------------------------------------------------------------
    op.create_table(
        'employee_evidence_submissions',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('submission_uid', sa.String(64), unique=True, nullable=False),
        sa.Column('company_id', sa.String(32), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('employee_id', sa.String(32), sa.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False),
        sa.Column('submission_type', sa.String(32), nullable=False, server_default='combined'),
        sa.Column('cv_filename', sa.String(255), nullable=True),
        sa.Column('cv_raw_text', sa.Text(), nullable=True),
        sa.Column('portfolio_url', sa.String(512), nullable=True),
        sa.Column('github_url', sa.String(512), nullable=True),
        sa.Column('ai_consent_granted', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('status', sa.String(32), nullable=False, server_default='pending'),
        sa.Column('submitted_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )
    op.create_index('ix_evidence_submissions_company_id', 'employee_evidence_submissions', ['company_id'])
    op.create_index('ix_evidence_submissions_employee_id', 'employee_evidence_submissions', ['employee_id'])
    op.create_index('ix_evidence_submissions_uid', 'employee_evidence_submissions', ['submission_uid'])

    # -------------------------------------------------------------
    # 2. employee_employment_records Table
    # -------------------------------------------------------------
    op.create_table(
        'employee_employment_records',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('record_uid', sa.String(64), unique=True, nullable=False),
        sa.Column('submission_id', sa.Integer(), sa.ForeignKey('employee_evidence_submissions.id', ondelete='CASCADE'), nullable=True),
        sa.Column('company_id', sa.String(32), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('employee_id', sa.String(32), sa.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False),
        sa.Column('company_name', sa.String(255), nullable=False),
        sa.Column('job_title', sa.String(255), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('is_current', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('duration_months', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('responsibilities_text', sa.Text(), nullable=True),
        sa.Column('technologies_used', json_type, nullable=True),
        sa.Column('hr_verification_status', sa.String(32), nullable=False, server_default='pending'),
        sa.Column('hr_verified_by_user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('hr_verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('hr_verification_notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )
    op.create_index('ix_employment_records_company_id', 'employee_employment_records', ['company_id'])
    op.create_index('ix_employment_records_employee_id', 'employee_employment_records', ['employee_id'])
    op.create_index('ix_employment_records_uid', 'employee_employment_records', ['record_uid'])

    # -------------------------------------------------------------
    # 3. employee_skill_claims Table
    # -------------------------------------------------------------
    op.create_table(
        'employee_skill_claims',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('claim_uid', sa.String(64), unique=True, nullable=False),
        sa.Column('submission_id', sa.Integer(), sa.ForeignKey('employee_evidence_submissions.id', ondelete='CASCADE'), nullable=True),
        sa.Column('company_id', sa.String(32), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('employee_id', sa.String(32), sa.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False),
        sa.Column('skill_id', sa.String(64), sa.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False),
        sa.Column('claimed_level', sa.Integer(), nullable=False),
        sa.Column('evidence_source', sa.String(32), nullable=False, server_default='self_declaration'),
        sa.Column('evidence_summary', sa.Text(), nullable=True),
        sa.Column('extraction_confidence', sa.Float(), nullable=False, server_default='1.0'),
        sa.Column('raw_extracted_term', sa.String(255), nullable=True),
        sa.Column('validation_status', sa.String(32), nullable=False, server_default='unverified'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint('claimed_level BETWEEN 1 AND 5', name='ck_claim_level'),
    )
    op.create_index('ix_skill_claims_company_id', 'employee_skill_claims', ['company_id'])
    op.create_index('ix_skill_claims_employee_id', 'employee_skill_claims', ['employee_id'])
    op.create_index('ix_skill_claims_skill_id', 'employee_skill_claims', ['skill_id'])
    op.create_index('ix_skill_claims_uid', 'employee_skill_claims', ['claim_uid'])

    # -------------------------------------------------------------
    # 4. diagnostic_assessments Table
    # -------------------------------------------------------------
    op.create_table(
        'diagnostic_assessments',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('diagnostic_uid', sa.String(64), unique=True, nullable=False),
        sa.Column('company_id', sa.String(32), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('employee_id', sa.String(32), sa.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False),
        sa.Column('assessment_id', sa.Integer(), sa.ForeignKey('assessments.id', ondelete='CASCADE'), nullable=False),
        sa.Column('attempt_id', sa.Integer(), sa.ForeignKey('assessment_attempts.id', ondelete='SET NULL'), nullable=True),
        sa.Column('target_role_id', sa.String(32), sa.ForeignKey('job_roles.id', ondelete='SET NULL'), nullable=True),
        sa.Column('passing_threshold_percent', sa.Float(), nullable=False, server_default='80.0'),
        sa.Column('status', sa.String(32), nullable=False, server_default='assigned'),
        sa.Column('overall_score', sa.Float(), nullable=True),
        sa.Column('overall_passed', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index('ix_diagnostic_assessments_company_id', 'diagnostic_assessments', ['company_id'])
    op.create_index('ix_diagnostic_assessments_employee_id', 'diagnostic_assessments', ['employee_id'])
    op.create_index('ix_diagnostic_assessments_uid', 'diagnostic_assessments', ['diagnostic_uid'])

    # -------------------------------------------------------------
    # 5. diagnostic_skill_results Table
    # -------------------------------------------------------------
    op.create_table(
        'diagnostic_skill_results',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('diagnostic_id', sa.Integer(), sa.ForeignKey('diagnostic_assessments.id', ondelete='CASCADE'), nullable=False),
        sa.Column('skill_id', sa.String(64), sa.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False),
        sa.Column('tested_level', sa.Integer(), nullable=False),
        sa.Column('questions_count', sa.Integer(), nullable=False, server_default='10'),
        sa.Column('correct_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('score_percent', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('passed', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('prerequisites_satisfied', json_type, nullable=True),
        sa.Column('failed_competency_areas', json_type, nullable=True),
        sa.Column('recommended_action', sa.String(64), nullable=False, server_default='recognize_level'),
        sa.Column('lower_diagnostic_offered_level', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint('tested_level BETWEEN 1 AND 5', name='ck_diag_skill_level'),
    )
    op.create_index('ix_diagnostic_skill_results_diagnostic_id', 'diagnostic_skill_results', ['diagnostic_id'])
    op.create_index('ix_diagnostic_skill_results_skill_id', 'diagnostic_skill_results', ['skill_id'])

    # -------------------------------------------------------------
    # 6. competency_recognition_audits Table
    # -------------------------------------------------------------
    op.create_table(
        'competency_recognition_audits',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('audit_uid', sa.String(64), unique=True, nullable=False),
        sa.Column('company_id', sa.String(32), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('employee_id', sa.String(32), sa.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False),
        sa.Column('skill_id', sa.String(64), sa.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False),
        sa.Column('action_type', sa.String(64), nullable=False),
        sa.Column('prior_verified_level', sa.Integer(), nullable=True),
        sa.Column('new_verified_level', sa.Integer(), nullable=True),
        sa.Column('recognized_level', sa.Integer(), nullable=True),
        sa.Column('was_downgrade_prevented', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('decided_by_user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('justification', sa.Text(), nullable=False),
        sa.Column('evidence_snapshot_json', json_type, nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )
    op.create_index('ix_recognition_audits_company_id', 'competency_recognition_audits', ['company_id'])
    op.create_index('ix_recognition_audits_employee_id', 'competency_recognition_audits', ['employee_id'])
    op.create_index('ix_recognition_audits_skill_id', 'competency_recognition_audits', ['skill_id'])
    op.create_index('ix_recognition_audits_uid', 'competency_recognition_audits', ['audit_uid'])


def downgrade() -> None:
    op.drop_table('competency_recognition_audits')
    op.drop_table('diagnostic_skill_results')
    op.drop_table('diagnostic_assessments')
    op.drop_table('employee_skill_claims')
    op.drop_table('employee_employment_records')
    op.drop_table('employee_evidence_submissions')
