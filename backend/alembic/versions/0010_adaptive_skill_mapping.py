"""adaptive_skill_mapping_and_competencies

Revision ID: 0010_adaptive_skill_mapping
Revises: 0009_assessment_management
Create Date: 2026-11-16 16:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '0010_adaptive_skill_mapping'
down_revision: Union[str, None] = '0009_assessment_management'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # -------------------------------------------------------------
    # 1. skill_level_competencies Table
    # -------------------------------------------------------------
    json_type = postgresql.JSONB(astext_type=sa.Text()).with_variant(sa.JSON(), "sqlite")

    op.create_table(
        'skill_level_competencies',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('skill_id', sa.String(64), sa.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False),
        sa.Column('level', sa.Integer(), nullable=False),
        sa.Column('learning_outcomes', json_type, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column('concepts_and_subskills', json_type, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column('practical_exercises', json_type, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column('expected_performance', sa.Text(), nullable=False),
        sa.Column('assessment_criteria', json_type, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column('evidence_of_proficiency', sa.Text(), nullable=False),
        sa.Column('estimated_learning_hours', sa.Numeric(6, 2), nullable=False, server_default='10.00'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint('level BETWEEN 1 AND 5', name='ck_competency_level'),
        sa.UniqueConstraint('skill_id', 'level', name='uq_skill_level_competency'),
    )
    op.create_index('ix_skill_level_competencies_skill_id', 'skill_level_competencies', ['skill_id'])
    op.create_index('ix_skill_level_competencies_level', 'skill_level_competencies', ['level'])

    # -------------------------------------------------------------
    # 2. Add is_hidden column to learning_plan_items
    # -------------------------------------------------------------
    op.add_column(
        'learning_plan_items',
        sa.Column('is_hidden', sa.Boolean(), nullable=False, server_default=sa.text('false'))
    )


def downgrade() -> None:
    op.drop_column('learning_plan_items', 'is_hidden')
    op.drop_index('ix_skill_level_competencies_level', table_name='skill_level_competencies')
    op.drop_index('ix_skill_level_competencies_skill_id', table_name='skill_level_competencies')
    op.drop_table('skill_level_competencies')

