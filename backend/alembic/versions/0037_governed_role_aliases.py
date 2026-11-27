"""Persist the canonical role choices and aliases used by search."""

from alembic import op
from sqlalchemy.orm import Session

revision = "0037_governed_role_aliases"
down_revision = "0036_internal_job_posting_fields"
branch_labels = None
depends_on = None


def upgrade() -> None:
    from app.services.industry_taxonomy_engine import seed_industry_specializations_and_food_officer_roles
    from app.services.role_taxonomy_store import seed_role_taxonomy

    with Session(bind=op.get_bind()) as session:
        seed_role_taxonomy(session)
        seed_industry_specializations_and_food_officer_roles(session)
        session.flush()


def downgrade() -> None:
    # Keep canonical identities that may already be referenced by audit records.
    pass
