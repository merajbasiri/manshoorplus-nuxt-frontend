"""Stable, read-only article DTOs for Nuxt. Built on existing CMS; no migration.

The CMS stores UUID content IDs and string categories/tags. No author taxonomy or
page-view ledger exists yet: missing IDs and view counts are deliberately null.
"""
from datetime import datetime, timezone
from math import ceil
import re
import unicodedata
from typing import Literal
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy import cast, exists, func, or_, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Session

from app.cms_models import CMSContent
from app.cms_schemas import validate_safe_url
from app.course_helpers import APIError
from app.db import get_db
from app.models import utc_now

router = APIRouter(prefix="/api/v1/articles", tags=["Public Articles"])

ArticleSort = Literal["default", "newest", "oldest", "title_asc", "title_desc"]
_LOCALE_PATTERN = r"^[a-z]{2,3}(?:-[A-Z]{2})?$"
_SLUG_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"


def _published_predicates(locale: str):
    now = utc_now()
    return (
        CMSContent.content_type == "article",
        CMSContent.locale == locale,
        CMSContent.status == "published",
        CMSContent.deleted_at.is_(None),
        or_(CMSContent.published_at.is_(None), CMSContent.published_at <= now),
    )


def _safe_slug(value: str) -> str:
    """Human-readable Unicode slug for metadata, not a made-up taxonomy ID."""
    normalized = unicodedata.normalize("NFKC", value).lower().strip()
    normalized = re.sub(r"[^\w]+", "-", normalized, flags=re.UNICODE)
    return normalized.strip("-_")[:160]


def _date_iso(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    aware = dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
    return aware.isoformat().replace("+00:00", "Z")


def _int_or_null(value: object) -> int | None:
    if type(value) is int and value >= 0:  # True is not an integer metric
        return value
    return None


def _object_or_none(value: object) -> dict | None:
    return value if isinstance(value, dict) else None


def _author(meta: dict) -> dict:
    provided = _object_or_none(meta.get("author")) or {}
    name = provided.get("name") or meta.get("author_name")
    avatar = provided.get("avatar") or meta.get("author_avatar")
    if isinstance(avatar, str):
        try:
            avatar = validate_safe_url(avatar)
        except ValueError:
            avatar = None
    # created_by is a CMS editor/account, NOT proof of article authorship.
    identifier = provided.get("id")
    if not isinstance(identifier, (str, int)) or isinstance(identifier, bool):
        identifier = None
    return {
        "id": identifier,
        "name": name if isinstance(name, str) and name.strip() else None,
        "avatar": avatar if isinstance(avatar, str) and avatar.strip() else None,
    }


def _category(meta: dict) -> dict | None:
    value = meta.get("category")
    if not isinstance(value, str) or not value.strip():
        return None
    name = value.strip()
    return {"id": None, "name": name, "slug": _safe_slug(name)}


def _tags(meta: dict) -> list[dict]:
    original = meta.get("tags")
    if not isinstance(original, list):
        return []
    seen: set[str] = set()
    result = []
    for value in original:
        if not isinstance(value, str) or not value.strip():
            continue
        name = value.strip()
        if name in seen:
            continue
        seen.add(name)
        result.append({"id": None, "name": name, "slug": _safe_slug(name)})
    return result


def article_dict(article: CMSContent, *, detailed: bool = False) -> dict:
    meta = article.data if isinstance(article.data, dict) else {}
    result = {
        "id": article.id,  # Existing UUID (not an invented numeric ID)
        "title": article.title,
        "slug": article.slug,
        "excerpt": article.summary,
        "image": article.image_url,
        "image_url": article.image_url,
        "cover_image": article.image_url,
        "status": "published",
        "reading_time": _int_or_null(meta.get("read_time_minutes")),
        "views_count": _int_or_null(meta.get("views_count")),
        "author": _author(meta),
        "category": _category(meta),
        "tags": _tags(meta),
        "published_at": _date_iso(article.published_at),
        "created_at": _date_iso(article.created_at),
        "updated_at": _date_iso(article.updated_at),
    }
    if detailed:
        result.update({
            "body": article.body,
            "image_alt": article.image_alt,
            "seo_title": article.seo_title,
            "seo_description": article.seo_description,
            "featured": article.is_featured,
            "locale": article.locale,
        })
    return result


def _public_cache(response: Response) -> None:
    response.headers["Cache-Control"] = "public, max-age=30, s-maxage=60, stale-while-revalidate=30"
    response.headers["Vary"] = "Accept-Encoding"


def _links(page: int, per_page: int, total_pages: int, extra: dict) -> dict:
    def link(target: int) -> str:
        return "/api/v1/articles?" + urlencode({"page": target, "per_page": per_page, **extra})

    return {
        "self": link(page),
        "first": link(1),
        "prev": link(page - 1) if page > 1 else None,
        "next": link(page + 1) if page < total_pages else None,
        "last": link(total_pages),
    }


@router.get("")
def list_articles(
    response: Response,
    page: int = Query(default=1, ge=1, le=1_000_000),
    per_page: int = Query(default=10, ge=1, le=100),
    locale: str = Query(default="fa", pattern=_LOCALE_PATTERN),
    search: str | None = Query(default=None, max_length=100),
    q: str | None = Query(default=None, max_length=100),
    category: str | None = Query(default=None, min_length=1, max_length=100),
    tag: str | None = Query(default=None, min_length=1, max_length=100),
    featured: bool | None = None,
    sort: ArticleSort = "default",
    db: Session = Depends(get_db),
):
    stmt = select(CMSContent).where(*_published_predicates(locale))
    term = search if search is not None else q
    if term and term.strip():
        term = term.strip()
        stmt = stmt.where(or_(
            CMSContent.title.ilike(f"%{term}%"),
            CMSContent.summary.ilike(f"%{term}%"),
            CMSContent.slug.ilike(f"%{term}%"),
        ))
    if category is not None:
        stmt = stmt.where(CMSContent.data["category"].as_string() == category)
    if tag is not None:
        if db.bind is not None and db.bind.dialect.name == "postgresql":
            stmt = stmt.where(cast(CMSContent.data["tags"], JSONB).has_key(tag))
        else:
            tags = func.json_each(CMSContent.data, "$.tags").table_valued("value")
            stmt = stmt.where(exists(select(1).select_from(tags).where(tags.c.value == tag)))
    if featured is not None:
        stmt = stmt.where(CMSContent.is_featured.is_(featured))

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    order = {
        "default": (CMSContent.sort_order.asc(), CMSContent.published_at.desc(), CMSContent.id),
        "newest": (CMSContent.published_at.desc(), CMSContent.created_at.desc(), CMSContent.id),
        "oldest": (CMSContent.published_at.asc(), CMSContent.created_at.asc(), CMSContent.id),
        "title_asc": (CMSContent.title.asc(), CMSContent.id),
        "title_desc": (CMSContent.title.desc(), CMSContent.id),
    }[sort]
    rows = db.scalars(stmt.order_by(*order).offset((page - 1) * per_page).limit(per_page)).all()
    total_pages = max(1, ceil(total / per_page))
    extras: dict[str, str] = {}
    if locale != "fa":
        extras["locale"] = locale
    if term:
        extras["search"] = term
    if category is not None:
        extras["category"] = category
    if tag is not None:
        extras["tag"] = tag
    if featured is not None:
        extras["featured"] = str(featured).lower()
    if sort != "default":
        extras["sort"] = sort

    _public_cache(response)
    return {
        "success": True,
        "message": "Articles retrieved successfully",
        "data": [article_dict(article) for article in rows],
        "meta": {
            "current_page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
        },
        "links": _links(page, per_page, total_pages, extras),
    }


@router.get("/filters")
def article_filters(
    response: Response,
    locale: str = Query(default="fa", pattern=_LOCALE_PATTERN),
    db: Session = Depends(get_db),
):
    categories: set[str] = set()
    tags: set[str] = set()
    # Stream JSON metadata in batches so memory does not grow with article count.
    stmt = select(CMSContent.data).where(*_published_predicates(locale))
    for metadata in db.scalars(stmt.execution_options(yield_per=200)):
        if not isinstance(metadata, dict):
            continue
        category = metadata.get("category")
        if isinstance(category, str) and category.strip():
            categories.add(category.strip())
        for value in metadata.get("tags", []) if isinstance(metadata.get("tags"), list) else []:
            if isinstance(value, str) and value.strip():
                tags.add(value.strip())
    _public_cache(response)
    return {
        "success": True,
        "message": "Article filters retrieved successfully",
        "data": {
            "categories": [
                {"id": None, "name": name, "slug": _safe_slug(name)}
                for name in sorted(categories)[:100]
            ],
            "tags": [
                {"id": None, "name": name, "slug": _safe_slug(name)}
                for name in sorted(tags)[:100]
            ],
        },
    }


@router.get("/{slug}")
def get_article(
    slug: str,
    response: Response,
    locale: str = Query(default="fa", pattern=_LOCALE_PATTERN),
    db: Session = Depends(get_db),
):
    if not re.fullmatch(_SLUG_PATTERN, slug):
        raise APIError(404, "article_not_found", "مقاله یافت نشد")
    article = db.scalar(select(CMSContent).where(
        CMSContent.slug == slug,
        *_published_predicates(locale),
    ))
    if article is None:
        raise APIError(404, "article_not_found", "مقاله یافت نشد")
    # Related posts are always published and in the same locale. Prefer the
    # article's category, then fall back to recent content if there is no match.
    # This is a bounded read (max 3 items), not a fabricated recommendation.
    metadata = article.data if isinstance(article.data, dict) else {}
    category = metadata.get("category")
    related_query = select(CMSContent).where(
        *_published_predicates(locale),
        CMSContent.id != article.id,
    )
    related_order = (CMSContent.published_at.desc(), CMSContent.created_at.desc(), CMSContent.id)
    related = []
    if isinstance(category, str) and category.strip():
        related = db.scalars(
            related_query.where(
                CMSContent.data["category"].as_string() == category
            ).order_by(*related_order).limit(3)
        ).all()
    if not related:
        related = db.scalars(related_query.order_by(*related_order).limit(3)).all()

    details = article_dict(article, detailed=True)
    details["related_articles"] = [article_dict(row) for row in related]
    _public_cache(response)
    return {
        "success": True,
        "message": "Article retrieved successfully",
        "data": details,
    }
