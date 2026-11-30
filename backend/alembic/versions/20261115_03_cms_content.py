"""Add editable CMS content and revision history without altering existing data.

Revision ID: 20261115_03
Revises: 20261111_02
"""
from alembic import op
import sqlalchemy as sa

revision = "20261115_03"
down_revision = "20261111_02"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "cms_content",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("content_type", sa.String(20), nullable=False),
        sa.Column("locale", sa.String(10), nullable=False, server_default="fa"),
        sa.Column("slug", sa.String(160), nullable=False),
        sa.Column("title", sa.String(240), nullable=False),
        sa.Column("summary", sa.String(1000), nullable=False, server_default=""),
        sa.Column("body", sa.Text(), nullable=False, server_default=""),
        sa.Column("image_url", sa.String(2048)),
        sa.Column("image_alt", sa.String(300)),
        sa.Column("data", sa.JSON(), nullable=False),
        sa.Column("seo_title", sa.String(70)),
        sa.Column("seo_description", sa.String(170)),
        sa.Column("status", sa.String(20), nullable=False, server_default="draft"),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_featured", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("published_at", sa.DateTime()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("created_by", sa.String(36), sa.ForeignKey("auth_users.id"), nullable=False),
        sa.Column("updated_by", sa.String(36), sa.ForeignKey("auth_users.id")),
        sa.Column("deleted_at", sa.DateTime()),
        sa.UniqueConstraint("content_type", "locale", "slug", name="uq_cms_content_type_locale_slug"),
        sa.CheckConstraint(
            "content_type IN ('about', 'banner', 'faq', 'article', 'instructor')",
            name="ck_cms_content_type",
        ),
        sa.CheckConstraint("status IN ('draft', 'published', 'archived')", name="ck_cms_content_status"),
        sa.CheckConstraint("sort_order >= 0", name="ck_cms_content_sort_order"),
    )
    op.create_index(
        "ix_cms_content_public", "cms_content",
        ["content_type", "locale", "status", "published_at", "sort_order"],
    )
    op.create_index("ix_cms_content_updated", "cms_content", ["updated_at"])

    op.create_table(
        "cms_content_revisions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("content_id", sa.String(36),
                  sa.ForeignKey("cms_content.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("actor_user_id", sa.String(36), sa.ForeignKey("auth_users.id"), nullable=False),
        sa.Column("action", sa.String(20), nullable=False),
        sa.Column("before_data", sa.JSON()),
        sa.Column("after_data", sa.JSON()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index(
        "ix_cms_content_revisions_content_created", "cms_content_revisions",
        ["content_id", "created_at"],
    )


def downgrade():
    # Reversible: removes only CMS rows/tables; auth, course and registration data remain intact.
    op.drop_index("ix_cms_content_revisions_content_created", table_name="cms_content_revisions")
    op.drop_table("cms_content_revisions")
    op.drop_index("ix_cms_content_updated", table_name="cms_content")
    op.drop_index("ix_cms_content_public", table_name="cms_content")
    op.drop_table("cms_content")
