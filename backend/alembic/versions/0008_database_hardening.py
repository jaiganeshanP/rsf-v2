"""database_hardening_foreign_keys_and_responsibilities

Revision ID: 0008_database_hardening
Revises: 0007_learning_module
Create Date: 2026-11-16 13:15:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '0008_database_hardening'
down_revision: Union[str, None] = '0007_learning_module'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # -------------------------------------------------------------
    # 1. users.employee_id Foreign Key Hardening
    # -------------------------------------------------------------
    # Safe cleanup: Set orphaned employee_id references to NULL before creating FK
    op.execute(
        "UPDATE users SET employee_id = NULL WHERE employee_id IS NOT NULL AND employee_id NOT IN (SELECT id FROM employees)"
    )
    op.create_foreign_key(
        'fk_users_employee_id',
        'users',
        'employees',
        ['employee_id'],
        ['id'],
        ondelete='SET NULL'
    )
    op.create_index('ix_users_employee_id', 'users', ['employee_id'], unique=False)

    # -------------------------------------------------------------
    # 2. Skill Categories Normalization
    # -------------------------------------------------------------
    # Populate the 6 standard competency categories into categories table
    op.execute("""
        INSERT INTO categories (slug, name, description, created_at) VALUES
        ('programming_query_languages', 'Programming & Query Languages', 'Software engineering, database querying, scripting, and algorithmic languages', now()),
        ('industry_knowledge', 'Industry Knowledge', 'Domain compliance, market standards, regulatory protocols, and operational workflows', now()),
        ('technical_methods', 'Technical Methods', 'Architecture design, data engineering, statistical modeling, CI/CD, and systems deployment', now()),
        ('software_platforms', 'Software & Platforms', 'Enterprise systems, cloud infrastructure, monitoring suites, and container ecosystems', now()),
        ('frameworks_technologies', 'Frameworks & Technologies', 'Application frameworks, runtime libraries, web engines, and specialized tech stacks', now()),
        ('tools_applications', 'Tools & Applications', 'Developer toolchains, productivity utilities, design packages, and collaboration software', now())
        ON CONFLICT (slug) DO NOTHING;
    """)

    # Add normalized category_slug column to skills
    op.add_column('skills', sa.Column('category_slug', sa.String(length=64), nullable=True))

    # Map existing category string values to category_slug safely
    op.execute("""
        UPDATE skills SET category_slug = 'programming_query_languages' WHERE category = 'Programming & Query Languages' OR category ILIKE '%programming%';
        UPDATE skills SET category_slug = 'industry_knowledge' WHERE category = 'Industry Knowledge' OR category ILIKE '%industry%';
        UPDATE skills SET category_slug = 'technical_methods' WHERE category = 'Technical Methods' OR category ILIKE '%technical%';
        UPDATE skills SET category_slug = 'software_platforms' WHERE category = 'Software & Platforms' OR category ILIKE '%software%';
        UPDATE skills SET category_slug = 'frameworks_technologies' WHERE category = 'Frameworks & Technologies' OR category ILIKE '%framework%';
        UPDATE skills SET category_slug = 'tools_applications' WHERE category = 'Tools & Applications' OR category ILIKE '%tool%';
    """)

    op.create_foreign_key(
        'fk_skills_category_slug',
        'skills',
        'categories',
        ['category_slug'],
        ['slug'],
        ondelete='RESTRICT'
    )
    op.create_index('ix_skills_category_slug', 'skills', ['category_slug'], unique=False)

    # -------------------------------------------------------------
    # 3. Responsibility Duplication Review & Unified Table
    # -------------------------------------------------------------
    op.create_table(
        'role_responsibilities',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('responsibility_uid', sa.String(length=64), nullable=False),
        sa.Column('role_id', sa.String(length=32), nullable=False),
        sa.Column('company_id', sa.String(length=32), nullable=True),
        sa.Column('function_name', sa.String(length=255), nullable=True),
        sa.Column('task_statement', sa.Text(), nullable=False),
        sa.Column('source', sa.String(length=64), server_default='fcpr_provisional', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['company_id'], ['companies.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['role_id'], ['job_roles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('responsibility_uid', name='uq_role_responsibilities_uid'),
    )
    op.create_index('ix_role_responsibilities_role_id', 'role_responsibilities', ['role_id'], unique=False)
    op.create_index('ix_role_responsibilities_company_id', 'role_responsibilities', ['company_id'], unique=False)

    # Safely migrate data from fcpr_provisional without destroying original records
    op.execute("""
        INSERT INTO role_responsibilities (responsibility_uid, role_id, company_id, function_name, task_statement, source)
        SELECT
            'RESP-' || id::text || '-' || role_id,
            role_id,
            company_id,
            function_text,
            task_text,
            'fcpr_provisional'
        FROM fcpr_provisional
        ON CONFLICT (responsibility_uid) DO NOTHING;
    """)


def downgrade() -> None:
    # 3. Drop role_responsibilities
    op.drop_index('ix_role_responsibilities_company_id', table_name='role_responsibilities')
    op.drop_index('ix_role_responsibilities_role_id', table_name='role_responsibilities')
    op.drop_table('role_responsibilities')

    # 2. Revert category normalization
    op.drop_index('ix_skills_category_slug', table_name='skills')
    op.drop_constraint('fk_skills_category_slug', 'skills', type_='foreignkey')
    op.drop_column('skills', 'category_slug')

    # 1. Revert users.employee_id foreign key
    op.drop_index('ix_users_employee_id', table_name='users')
    op.drop_constraint('fk_users_employee_id', 'users', type_='foreignkey')

