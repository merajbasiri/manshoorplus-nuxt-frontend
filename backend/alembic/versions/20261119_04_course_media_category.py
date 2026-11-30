"""Add optional course image URL and category without rewriting existing rows.

Revision ID: 20261119_04
Revises: 20261115_03
"""
from alembic import op
import sqlalchemy as sa

revision = "20261119_04"
down_revision = "20261115_03"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("courses", sa.Column("image_url", sa.String(2048), nullable=True))
    op.add_column("courses", sa.Column("category", sa.String(100), nullable=True))
    op.create_index("ix_courses_active_category", "courses", ["is_active", "category"])


def downgrade():
    # CAUTION: dropping populated columns loses course media/taxonomy values.
    # Roll back application code first; prefer preserving columns on live DB.
    op.drop_index("ix_courses_active_category", table_name="courses")
    op.drop_column("courses", "category")
    op.drop_column("courses", "image_url")
