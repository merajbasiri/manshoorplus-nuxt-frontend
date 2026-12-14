"""Create private contact inbox.

Revision ID: 20261214_06
Revises: 20261123_05
"""
from alembic import op
import sqlalchemy as sa

revision = "20261214_06"
down_revision = "20261123_05"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "contact_messages",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("full_name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(254), nullable=True),
        sa.Column("phone", sa.String(11), nullable=False),
        sa.Column("subject", sa.String(20), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("idempotency_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("request_hash", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_contact_phone_created", "contact_messages", ["phone", "created_at"])
    op.create_index("ix_contact_created", "contact_messages", ["created_at"])


def downgrade():
    # Deliberately refuse to discard real inbox messages.
    if op.get_bind().execute(sa.text("SELECT COUNT(*) FROM contact_messages")).scalar():
        raise RuntimeError("Contact inbox is not empty; preserve messages before downgrade")
    op.drop_table("contact_messages")
