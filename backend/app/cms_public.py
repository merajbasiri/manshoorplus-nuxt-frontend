"""Public, read-only CMS endpoints. Draft and archived content never leaves the API."""
from typing import Literal

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy import case, cast, exists, func, literal, or_, select, true
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Session

from app.cms_helpers import public_content_dict
from app.cms_models import CMSContent
from app.course_helpers import APIError
from app.db import get_db
from app.models import utc_now

router = APIRouter(prefix="/api/v1/content", tags=["Public CMS"])


@router.get("")
def list_public_content(
    response: Response,
    content_type: Literal["about", "banner", "faq", "article", "instructor"] | None = None,
    locale: str = Query(default="fa", pattern=r"^[a-z]{2,3}(?:-[A-Z]{2})?$"),
    q: str | None = Query(default=None, max_length=100),
    featured: bool | None = None,
    category: str | None = Query(default=None, min_length=1, max_length=100),
    tag: str | None = Query(default=None, min_length=1, max_length=100),
    sort: Literal["default", "newest", "oldest", "title_asc", "title_desc"] = "default",
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    now = utc_now()
    stmt = select(CMSContent).where(
        CMSContent.status == "published",
        CMSContent.deleted_at.is_(None),
        CMSContent.locale == locale,
        or_(CMSContent.published_at.is_(None), CMSContent.published_at <= now),
    )
    if content_type:
        stmt = stmt.where(CMSContent.content_type == content_type)
    if q:
        stmt = stmt.where(or_(
            CMSContent.title.ilike(f"%{q}%"),
            CMSContent.summary.ilike(f"%{q}%"),
            CMSContent.slug.ilike(f"%{q}%"),
        ))
    if featured is not None:
        stmt = stmt.where(CMSContent.is_featured.is_(featured))
    if category is not None:
        stmt = stmt.where(CMSContent.content_type == "article")
        stmt = stmt.where(CMSContent.data["category"].as_string() == category)
    if tag is not None:
        stmt = stmt.where(CMSContent.content_type == "article")
        if db.bind is not None and db.bind.dialect.name == "postgresql":
            tags = cast(CMSContent.data["tags"], JSONB)
            stmt = stmt.where(tags.has_key(tag))  # noqa: W601 - JSONB ? exact array membership
        else:
            tags = func.json_each(CMSContent.data, "$.tags").table_valued("value")
            stmt = stmt.where(exists(select(1).select_from(tags).where(tags.c.value == tag)))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    if sort == "newest":
        ordering = (CMSContent.published_at.desc(), CMSContent.created_at.desc(), CMSContent.id)
    elif sort == "oldest":
        ordering = (CMSContent.published_at.asc(), CMSContent.created_at.asc(), CMSContent.id)
    elif sort == "title_asc":
        ordering = (CMSContent.title.asc(), CMSContent.id)
    elif sort == "title_desc":
        ordering = (CMSContent.title.desc(), CMSContent.id)
    else:
        ordering = (CMSContent.sort_order.asc(), CMSContent.published_at.desc(),
                    CMSContent.created_at.desc(), CMSContent.id)
    rows = db.scalars(stmt.order_by(*ordering).offset(
        (page - 1) * page_size).limit(page_size)).all()
    response.headers["Cache-Control"] = "public, max-age=30, s-maxage=60, stale-while-revalidate=30"
    response.headers["Vary"] = "Accept-Encoding"
    return {
        "items": [public_content_dict(row) for row in rows],
        "total": total, "page": page, "page_size": page_size,
    }


@router.get("/article-filters")
def public_article_filter_options(
    response: Response,
    locale: str = Query(default="fa", pattern=r"^[a-z]{2,3}(?:-[A-Z]{2})?$"),
    db: Session = Depends(get_db),
):
    """Available categories and tags from published articles only, no drafts."""
    now = utc_now()
    filters = (
        CMSContent.content_type == "article",
        CMSContent.status == "published",
        CMSContent.locale == locale,
        CMSContent.deleted_at.is_(None),
        or_(CMSContent.published_at.is_(None), CMSContent.published_at <= now),
    )
    cats = db.scalars(
        select(CMSContent.data["category"].as_string()).where(*filters)
        .distinct().limit(101)
    ).all()
    if db.bind is not None and db.bind.dialect.name == "postgresql":
        # CMS data is extensible: older articles may lack tags or store a
        # non-array. jsonb_array_elements_text(scalar) otherwise raises 500.
        raw_tags = cast(CMSContent.data["tags"], JSONB)
        safe_tags = case(
            (func.jsonb_typeof(raw_tags) == "array", raw_tags),
            else_=cast(literal("[]"), JSONB),
        )
        tags_expression = func.jsonb_array_elements_text(safe_tags).label("tag")
        tag_rows = db.scalars(
            select(tags_expression).where(*filters).distinct().limit(101)
        ).all()
    else:
        tag_table = func.json_each(CMSContent.data, "$.tags").table_valued("value")
        tag_rows = db.scalars(
            select(tag_table.c.value).select_from(CMSContent)
            .join(tag_table, true()).where(
                *filters, func.json_type(CMSContent.data, "$.tags") == "array"
            ).distinct().limit(101)
        ).all()
    categories = sorted(x for x in cats if isinstance(x, str) and x.strip())[:100]
    tags = sorted(x for x in tag_rows if isinstance(x, str) and x.strip())[:100]
    response.headers["Cache-Control"] = "public, max-age=30, s-maxage=60, stale-while-revalidate=30"
    return {"categories": categories, "tags": tags}


@router.get("/{content_type}/{slug}")
def get_public_content(
    content_type: Literal["about", "banner", "faq", "article", "instructor"],
    slug: str,
    response: Response,
    locale: str = Query(default="fa", pattern=r"^[a-z]{2,3}(?:-[A-Z]{2})?$"),
    db: Session = Depends(get_db),
):
    row = db.scalar(select(CMSContent).where(
        CMSContent.content_type == content_type,
        CMSContent.slug == slug,
        CMSContent.locale == locale,
        CMSContent.status == "published",
        CMSContent.deleted_at.is_(None),
        or_(CMSContent.published_at.is_(None), CMSContent.published_at <= utc_now()),
    ))
    if row is None:
        raise APIError(404, "content_not_found", "محتوای منتشرشده یافت نشد")
    response.headers["Cache-Control"] = "public, max-age=30, s-maxage=60, stale-while-revalidate=30"
    response.headers["Vary"] = "Accept-Encoding"
    return public_content_dict(row)
