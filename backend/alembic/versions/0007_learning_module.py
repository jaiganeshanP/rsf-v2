"""learning_module_and_streaks

Revision ID: 0007_learning_module
Revises: 0006_universal_taxonomy
Create Date: 2026-11-16 11:25:35.545739

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '0007_learning_module'
down_revision: Union[str, None] = '0006_universal_taxonomy'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'learning_resources',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('resource_uid', sa.String(length=64), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('resource_type', sa.String(length=64), nullable=False),
        sa.Column('url', sa.String(length=1024), nullable=True),
        sa.Column('provider', sa.String(length=128), nullable=True),
        sa.Column('skill_id', sa.String(length=32), nullable=True),
        sa.Column('skill_name', sa.String(length=255), nullable=False),
        sa.Column('target_level', sa.Integer(), nullable=False),
        sa.Column('estimated_minutes', sa.Integer(), nullable=False),
        sa.Column('difficulty', sa.String(length=32), nullable=False),
        sa.Column('is_official', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['skill_id'], ['skills.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_learning_resources_resource_uid'), 'learning_resources', ['resource_uid'], unique=True)
    op.create_index(op.f('ix_learning_resources_skill_id'), 'learning_resources', ['skill_id'], unique=False)
    op.create_index(op.f('ix_learning_resources_skill_name'), 'learning_resources', ['skill_name'], unique=False)

    op.create_table(
        'employee_streaks',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('employee_id', sa.String(length=32), nullable=False),
        sa.Column('current_streak', sa.Integer(), nullable=False),
        sa.Column('longest_streak', sa.Integer(), nullable=False),
        sa.Column('last_activity_date', sa.Date(), nullable=True),
        sa.Column('streak_freeze_available', sa.Integer(), nullable=False),
        sa.Column('total_active_days', sa.Integer(), nullable=False),
        sa.Column('total_minutes_learned', sa.Integer(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_employee_streaks_employee_id'), 'employee_streaks', ['employee_id'], unique=True)

    op.create_table(
        'learning_plans',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('plan_uid', sa.String(length=64), nullable=False),
        sa.Column('employee_id', sa.String(length=32), nullable=False),
        sa.Column('company_id', sa.String(length=32), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('plan_type', sa.String(length=64), nullable=False),
        sa.Column('target_role_id', sa.String(length=32), nullable=True),
        sa.Column('target_role_title', sa.String(length=255), nullable=False),
        sa.Column('is_active_primary', sa.Boolean(), nullable=False),
        sa.Column('status', sa.String(length=32), nullable=False),
        sa.Column('total_estimated_hours', sa.Float(), nullable=False),
        sa.Column('daily_commitment_minutes', sa.Integer(), nullable=False),
        sa.Column('progress_percent', sa.Float(), nullable=False),
        sa.Column('generation_source', sa.String(length=64), nullable=False),
        sa.Column('ai_model_used', sa.String(length=64), nullable=True),
        sa.Column('prompt_version', sa.String(length=32), nullable=True),
        sa.Column('target_completion_date', sa.Date(), nullable=True),
        sa.Column('activated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['company_id'], ['companies.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['target_role_id'], ['job_roles.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_learning_plans_company_id'), 'learning_plans', ['company_id'], unique=False)
    op.create_index(op.f('ix_learning_plans_employee_id'), 'learning_plans', ['employee_id'], unique=False)
    op.create_index(op.f('ix_learning_plans_is_active_primary'), 'learning_plans', ['is_active_primary'], unique=False)
    op.create_index(op.f('ix_learning_plans_plan_uid'), 'learning_plans', ['plan_uid'], unique=True)
    op.create_index(op.f('ix_learning_plans_status'), 'learning_plans', ['status'], unique=False)
    op.create_index(op.f('ix_learning_plans_target_role_id'), 'learning_plans', ['target_role_id'], unique=False)

    op.create_table(
        'learning_plan_items',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('plan_id', sa.Integer(), nullable=False),
        sa.Column('skill_id', sa.String(length=32), nullable=False),
        sa.Column('skill_name', sa.String(length=255), nullable=False),
        sa.Column('stage', sa.String(length=64), nullable=False),
        sa.Column('priority_order', sa.Integer(), nullable=False),
        sa.Column('current_level', sa.Integer(), nullable=False),
        sa.Column('target_level', sa.Integer(), nullable=False),
        sa.Column('gap', sa.Integer(), nullable=False),
        sa.Column('estimated_hours', sa.Float(), nullable=False),
        sa.Column('completed_hours', sa.Float(), nullable=False),
        sa.Column('status', sa.String(length=32), nullable=False),
        sa.Column('skip_justification', sa.Text(), nullable=True),
        sa.Column('resource_id', sa.Integer(), nullable=True),
        sa.Column('resource_title', sa.String(length=255), nullable=True),
        sa.Column('resource_url', sa.String(length=1024), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['plan_id'], ['learning_plans.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['resource_id'], ['learning_resources.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['skill_id'], ['skills.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_learning_plan_items_plan_id'), 'learning_plan_items', ['plan_id'], unique=False)
    op.create_index(op.f('ix_learning_plan_items_skill_id'), 'learning_plan_items', ['skill_id'], unique=False)
    op.create_index(op.f('ix_learning_plan_items_status'), 'learning_plan_items', ['status'], unique=False)

    op.create_table(
        'learning_tasks',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('task_uid', sa.String(length=64), nullable=False),
        sa.Column('plan_id', sa.Integer(), nullable=False),
        sa.Column('plan_item_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.String(length=32), nullable=False),
        sa.Column('skill_id', sa.String(length=32), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('task_type', sa.String(length=32), nullable=False),
        sa.Column('estimated_minutes', sa.Integer(), nullable=False),
        sa.Column('actual_minutes_spent', sa.Integer(), nullable=False),
        sa.Column('scheduled_date', sa.Date(), nullable=False),
        sa.Column('due_date', sa.Date(), nullable=False),
        sa.Column('status', sa.String(length=32), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('skip_reason', sa.Text(), nullable=True),
        sa.Column('order_in_day', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['plan_id'], ['learning_plans.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['plan_item_id'], ['learning_plan_items.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['skill_id'], ['skills.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_learning_tasks_employee_id'), 'learning_tasks', ['employee_id'], unique=False)
    op.create_index(op.f('ix_learning_tasks_plan_id'), 'learning_tasks', ['plan_id'], unique=False)
    op.create_index(op.f('ix_learning_tasks_plan_item_id'), 'learning_tasks', ['plan_item_id'], unique=False)
    op.create_index(op.f('ix_learning_tasks_scheduled_date'), 'learning_tasks', ['scheduled_date'], unique=False)
    op.create_index(op.f('ix_learning_tasks_skill_id'), 'learning_tasks', ['skill_id'], unique=False)
    op.create_index(op.f('ix_learning_tasks_status'), 'learning_tasks', ['status'], unique=False)
    op.create_index(op.f('ix_learning_tasks_task_uid'), 'learning_tasks', ['task_uid'], unique=True)

    op.create_table(
        'learning_activities',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('activity_uid', sa.String(length=64), nullable=False),
        sa.Column('employee_id', sa.String(length=32), nullable=False),
        sa.Column('activity_date', sa.Date(), nullable=False),
        sa.Column('activity_type', sa.String(length=64), nullable=False),
        sa.Column('minutes_spent', sa.Integer(), nullable=False),
        sa.Column('task_id', sa.Integer(), nullable=True),
        sa.Column('plan_id', sa.Integer(), nullable=True),
        sa.Column('metadata_json', sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), 'postgresql'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['plan_id'], ['learning_plans.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['task_id'], ['learning_tasks.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_learning_activities_activity_date'), 'learning_activities', ['activity_date'], unique=False)
    op.create_index(op.f('ix_learning_activities_activity_uid'), 'learning_activities', ['activity_uid'], unique=True)
    op.create_index(op.f('ix_learning_activities_employee_id'), 'learning_activities', ['employee_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_learning_activities_employee_id'), table_name='learning_activities')
    op.drop_index(op.f('ix_learning_activities_activity_uid'), table_name='learning_activities')
    op.drop_index(op.f('ix_learning_activities_activity_date'), table_name='learning_activities')
    op.drop_table('learning_activities')

    op.drop_index(op.f('ix_learning_tasks_task_uid'), table_name='learning_tasks')
    op.drop_index(op.f('ix_learning_tasks_status'), table_name='learning_tasks')
    op.drop_index(op.f('ix_learning_tasks_skill_id'), table_name='learning_tasks')
    op.drop_index(op.f('ix_learning_tasks_scheduled_date'), table_name='learning_tasks')
    op.drop_index(op.f('ix_learning_tasks_plan_item_id'), table_name='learning_tasks')
    op.drop_index(op.f('ix_learning_tasks_plan_id'), table_name='learning_tasks')
    op.drop_index(op.f('ix_learning_tasks_employee_id'), table_name='learning_tasks')
    op.drop_table('learning_tasks')

    op.drop_index(op.f('ix_learning_plan_items_status'), table_name='learning_plan_items')
    op.drop_index(op.f('ix_learning_plan_items_skill_id'), table_name='learning_plan_items')
    op.drop_index(op.f('ix_learning_plan_items_plan_id'), table_name='learning_plan_items')
    op.drop_table('learning_plan_items')

    op.drop_index(op.f('ix_learning_plans_target_role_id'), table_name='learning_plans')
    op.drop_index(op.f('ix_learning_plans_status'), table_name='learning_plans')
    op.drop_index(op.f('ix_learning_plans_plan_uid'), table_name='learning_plans')
    op.drop_index(op.f('ix_learning_plans_is_active_primary'), table_name='learning_plans')
    op.drop_index(op.f('ix_learning_plans_employee_id'), table_name='learning_plans')
    op.drop_index(op.f('ix_learning_plans_company_id'), table_name='learning_plans')
    op.drop_table('learning_plans')

    op.drop_index(op.f('ix_employee_streaks_employee_id'), table_name='employee_streaks')
    op.drop_table('employee_streaks')

    op.drop_index(op.f('ix_learning_resources_skill_name'), table_name='learning_resources')
    op.drop_index(op.f('ix_learning_resources_skill_id'), table_name='learning_resources')
    op.drop_index(op.f('ix_learning_resources_resource_uid'), table_name='learning_resources')
    op.drop_table('learning_resources')

