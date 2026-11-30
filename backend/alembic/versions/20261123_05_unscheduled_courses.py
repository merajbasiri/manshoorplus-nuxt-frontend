"""Permit course catalog titles to publish without invented duration details.

Revision ID: 20261123_05
Revises: 20261119_04
"""
from alembic import op
import sqlalchemy as sa

revision = "20261123_05"
down_revision = "20261119_04"
branch_labels = None
depends_on = None


def upgrade():
    # SQLite migrations in CI require batch recreation; PostgreSQL uses ALTER.
    with op.batch_alter_table("courses") as batch:
        batch.alter_column(
            "duration_hours", existing_type=sa.Integer(),
            existing_nullable=False, nullable=True,
        )


def downgrade():
    # Refuse implicit invented defaults: fill unknown durations before downgrade.
    with op.batch_alter_table("courses") as batch:
        batch.alter_column(
            "duration_hours", existing_type=sa.Integer(),
            existing_nullable=True, nullable=False,
        )
