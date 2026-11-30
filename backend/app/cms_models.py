"""CMS content and immutable revision history; additive to existing schema."""
import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer,
    JSON, String, Text, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models import utc_now


def uid() -> str:
    return str(uuid.uuid4())


class CMSContent(Base):
    __tablename__ = "cms_content"
    __table_args__ = (
        UniqueConstraint("content_type", "locale", "slug", name="uq_cms_content_type_locale_slug"),
        CheckConstraint(
            "content_type IN ('about', 'banner', 'faq', 'article', 'instructor')",
            name="ck_cms_content_type",
        ),
        CheckConstraint("status IN ('draft', 'published', 'archived')", name="ck_cms_content_status"),
        CheckConstraint("sort_order >= 0", name="ck_cms_content_sort_order"),
        Index("ix_cms_content_public", "content_type", "locale", "status", "published_at", "sort_order"),
        Index("ix_cms_content_updated", "updated_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    content_type: Mapped[str] = mapped_column(String(20), nullable=False)
    locale: Mapped[str] = mapped_column(String(10), nullable=False, default="fa")
    slug: Mapped[str] = mapped_column(String(160), nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    summary: Mapped[str] = mapped_column(String(1000), nullable=False, default="")
    body: Mapped[str] = mapped_column(Text, nullable=False, default="")
    image_url: Mapped[str | None] = mapped_column(String(2048))
    image_alt: Mapped[str | None] = mapped_column(String(300))
    data: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    seo_title: Mapped[str | None] = mapped_column(String(70))
    seo_description: Mapped[str | None] = mapped_column(String(170))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft")
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_featured: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    created_by: Mapped[str] = mapped_column(String(36), ForeignKey("auth_users.id"), nullable=False)
    updated_by: Mapped[str | None] = mapped_column(String(36), ForeignKey("auth_users.id"))
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)


class CMSContentRevision(Base):
    __tablename__ = "cms_content_revisions"
    __table_args__ = (
        Index("ix_cms_content_revisions_content_created", "content_id", "created_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    content_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("cms_content.id", ondelete="RESTRICT"), nullable=False
    )
    actor_user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("auth_users.id"), nullable=False
    )
    action: Mapped[str] = mapped_column(String(20), nullable=False)
    before_data: Mapped[dict | None] = mapped_column(JSON)
    after_data: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
