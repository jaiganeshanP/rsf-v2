"""assessment_management_models_and_tables

Revision ID: 0009_assessment_management
Revises: 0008_database_hardening
Create Date: 2026-11-16 14:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '0009_assessment_management'
down_revision: Union[str, None] = '0008_database_hardening'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # -------------------------------------------------------------
    # 1. assessments Table
    # -------------------------------------------------------------
    op.create_table(
        'assessments',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('assessment_uid', sa.String(64), unique=True, nullable=False),
        sa.Column('company_id', sa.String(64), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('assessment_type', sa.String(32), nullable=False, server_default='quiz'),
        sa.Column('target_role_id', sa.String(64), sa.ForeignKey('job_roles.id', ondelete='SET NULL'), nullable=True),
        sa.Column('target_proficiency_level', sa.Integer(), nullable=True),
        sa.Column('time_limit_minutes', sa.Integer(), nullable=False, server_default='30'),
        sa.Column('passing_score_percent', sa.Numeric(5, 2), nullable=False, server_default='70.00'),
        sa.Column('max_attempts', sa.Integer(), nullable=False, server_default='3'),
        sa.Column('is_auto_graded', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('requires_manager_review', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('status', sa.String(32), nullable=False, server_default='active'),
        sa.Column('created_by_user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("status IN ('draft', 'active', 'archived')", name='ck_assessment_status'),
        sa.CheckConstraint("target_proficiency_level IS NULL OR (target_proficiency_level BETWEEN 1 AND 5)", name='ck_assessment_target_level'),
    )
    op.create_index('ix_assessments_company_id', 'assessments', ['company_id'])
    op.create_index('ix_assessments_assessment_uid', 'assessments', ['assessment_uid'])
    op.create_index('ix_assessments_status', 'assessments', ['status'])

    # -------------------------------------------------------------
    # 2. assessment_skills Table
    # -------------------------------------------------------------
    op.create_table(
        'assessment_skills',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('assessment_id', sa.Integer(), sa.ForeignKey('assessments.id', ondelete='CASCADE'), nullable=False),
        sa.Column('skill_id', sa.String(64), sa.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False),
        sa.Column('target_level', sa.Integer(), nullable=False, server_default='3'),
        sa.Column('weight', sa.Numeric(4, 2), nullable=False, server_default='1.00'),
        sa.UniqueConstraint('assessment_id', 'skill_id', name='uq_assessment_skill'),
        sa.CheckConstraint('target_level BETWEEN 1 AND 5', name='ck_assessment_skill_level'),
    )
    op.create_index('ix_assessment_skills_assessment_id', 'assessment_skills', ['assessment_id'])
    op.create_index('ix_assessment_skills_skill_id', 'assessment_skills', ['skill_id'])

    # -------------------------------------------------------------
    # 3. assessment_questions Table
    # -------------------------------------------------------------
    op.create_table(
        'assessment_questions',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('question_uid', sa.String(64), unique=True, nullable=False),
        sa.Column('assessment_id', sa.Integer(), sa.ForeignKey('assessments.id', ondelete='CASCADE'), nullable=False),
        sa.Column('skill_id', sa.String(64), sa.ForeignKey('skills.id', ondelete='SET NULL'), nullable=True),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('question_type', sa.String(32), nullable=False, server_default='multiple_choice'),
        sa.Column('options_json', sa.JSON(), nullable=True),
        sa.Column('correct_answers_json', sa.JSON(), nullable=True),
        sa.Column('explanation', sa.Text(), nullable=True),
        sa.Column('rubric_json', sa.JSON(), nullable=True),
        sa.Column('points', sa.Numeric(5, 2), nullable=False, server_default='10.00'),
        sa.Column('sequence_order', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )
    op.create_index('ix_assessment_questions_assessment_id', 'assessment_questions', ['assessment_id'])
    op.create_index('ix_assessment_questions_question_uid', 'assessment_questions', ['question_uid'])
    op.create_index('ix_assessment_questions_skill_id', 'assessment_questions', ['skill_id'])

    # -------------------------------------------------------------
    # 4. assessment_schedules Table
    # -------------------------------------------------------------
    op.create_table(
        'assessment_schedules',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('schedule_uid', sa.String(64), unique=True, nullable=False),
        sa.Column('company_id', sa.String(64), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('assessment_id', sa.Integer(), sa.ForeignKey('assessments.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('start_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('timezone', sa.String(64), nullable=False, server_default='UTC'),
        sa.Column('is_proctored', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('instructions', sa.Text(), nullable=True),
        sa.Column('created_by_user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )
    op.create_index('ix_assessment_schedules_company_id', 'assessment_schedules', ['company_id'])
    op.create_index('ix_assessment_schedules_assessment_id', 'assessment_schedules', ['assessment_id'])
    op.create_index('ix_assessment_schedules_schedule_uid', 'assessment_schedules', ['schedule_uid'])

    # -------------------------------------------------------------
    # 5. assessment_assignments Table
    # -------------------------------------------------------------
    op.create_table(
        'assessment_assignments',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('assignment_uid', sa.String(64), unique=True, nullable=False),
        sa.Column('company_id', sa.String(64), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('assessment_id', sa.Integer(), sa.ForeignKey('assessments.id', ondelete='CASCADE'), nullable=False),
        sa.Column('schedule_id', sa.Integer(), sa.ForeignKey('assessment_schedules.id', ondelete='SET NULL'), nullable=True),
        sa.Column('employee_id', sa.String(64), sa.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False),
        sa.Column('assigned_by_user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('due_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(32), nullable=False, server_default='assigned'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.UniqueConstraint('assessment_id', 'employee_id', 'schedule_id', name='uq_assessment_employee_schedule'),
        sa.CheckConstraint("status IN ('assigned', 'in_progress', 'completed', 'expired')", name='ck_assignment_status'),
    )
    op.create_index('ix_assessment_assignments_company_id', 'assessment_assignments', ['company_id'])
    op.create_index('ix_assessment_assignments_assessment_id', 'assessment_assignments', ['assessment_id'])
    op.create_index('ix_assessment_assignments_employee_id', 'assessment_assignments', ['employee_id'])

    # -------------------------------------------------------------
    # 6. assessment_attempts Table
    # -------------------------------------------------------------
    op.create_table(
        'assessment_attempts',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('attempt_uid', sa.String(64), unique=True, nullable=False),
        sa.Column('company_id', sa.String(64), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('assessment_id', sa.Integer(), sa.ForeignKey('assessments.id', ondelete='CASCADE'), nullable=False),
        sa.Column('assignment_id', sa.Integer(), sa.ForeignKey('assessment_assignments.id', ondelete='SET NULL'), nullable=True),
        sa.Column('employee_id', sa.String(64), sa.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False),
        sa.Column('attempt_number', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('status', sa.String(32), nullable=False, server_default='NOT_STARTED'),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('score_percent', sa.Numeric(5, 2), nullable=True),
        sa.Column('points_earned', sa.Numeric(6, 2), nullable=True),
        sa.Column('points_possible', sa.Numeric(6, 2), nullable=True),
        sa.Column('passed', sa.Boolean(), nullable=True),
        sa.Column('answers_json', sa.JSON(), nullable=True),
        sa.Column('evaluator_user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('evaluator_feedback', sa.Text(), nullable=True),
        sa.Column('evaluated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('verified_assessment_id', sa.Integer(), sa.ForeignKey('employee_skill_assessments.id', ondelete='SET NULL'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint(
            "status IN ('NOT_STARTED', 'IN_PROGRESS', 'SUBMITTED', 'EXPIRED', 'UNDER_REVIEW', 'PASSED', 'FAILED')",
            name='ck_attempt_status'
        ),
    )
    op.create_index('ix_assessment_attempts_company_id', 'assessment_attempts', ['company_id'])
    op.create_index('ix_assessment_attempts_assessment_id', 'assessment_attempts', ['assessment_id'])
    op.create_index('ix_assessment_attempts_employee_id', 'assessment_attempts', ['employee_id'])
    op.create_index('ix_assessment_attempts_status', 'assessment_attempts', ['status'])
    op.create_index('ix_assessment_attempts_attempt_uid', 'assessment_attempts', ['attempt_uid'])

    # -------------------------------------------------------------
    # 7. assessment_audit_logs Table
    # -------------------------------------------------------------
    op.create_table(
        'assessment_audit_logs',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('company_id', sa.String(64), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('actor_user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('actor_email', sa.String(255), nullable=True),
        sa.Column('actor_role', sa.String(64), nullable=False),
        sa.Column('action', sa.String(64), nullable=False),
        sa.Column('resource_type', sa.String(64), nullable=False),
        sa.Column('resource_uid', sa.String(64), nullable=False),
        sa.Column('details_json', sa.JSON(), nullable=True),
        sa.Column('timestamp', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )
    op.create_index('ix_assessment_audit_logs_company_id', 'assessment_audit_logs', ['company_id'])
    op.create_index('ix_assessment_audit_logs_action', 'assessment_audit_logs', ['action'])
    op.create_index('ix_assessment_audit_logs_resource_uid', 'assessment_audit_logs', ['resource_uid'])


def downgrade() -> None:
    op.drop_table('assessment_audit_logs')
    op.drop_table('assessment_attempts')
    op.drop_table('assessment_assignments')
    op.drop_table('assessment_schedules')
    op.drop_table('assessment_questions')
    op.drop_table('assessment_skills')
    op.drop_table('assessments')

