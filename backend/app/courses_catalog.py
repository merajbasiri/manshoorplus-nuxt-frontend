"""Article-style, read-only course catalogue API.

This v2 contract is additive: the legacy /api/v1/courses response is preserved
for existing clients while Nuxt can migrate to the consistent envelope.
"""
from datetime import date, datetime, timezone
from math import ceil
from typing import Literal
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.course_helpers import APIError, session_dict
from app.course_models import Course, CourseSession
from app.course_taxonomy import course_category
from app.db import get_db

router = APIRouter(prefix="/api/v2/courses", tags=["Public Courses v2"])

CourseLevel = Literal["beginner", "intermediate", "advanced"]
CourseMode = Literal["online", "in_person"]
CourseSort = Literal["default", "newest", "oldest", "title_asc", "title_desc"]

_LEVEL_LABELS = {
    "beginner": "مقدماتی",
    "intermediate": "متوسط",
    "advanced": "پیشرفته",
}
_MODE_LABELS = {
    "online": "آنلاین",
    "in_person": "حضوری",
}


def _iso(value: datetime | date | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        aware = value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
        return aware.isoformat().replace("+00:00", "Z")
    return value.isoformat()


def _available_sessions(db: Session, course_id: str) -> list[CourseSession]:
    stmt = select(CourseSession).where(
        CourseSession.course_id == course_id,
        CourseSession.is_active.is_(True),
        CourseSession.registration_open.is_(True),
        CourseSession.remaining_capacity > 0,
    ).order_by(CourseSession.start_date.asc(), CourseSession.id.asc())
    return list(db.scalars(stmt).all())


def course_item(db: Session, course: Course, *, detailed: bool = False) -> dict:
    sessions = _available_sessions(db, course.id)
    modes = sorted({item.mode for item in sessions})
    prices = [item.price for item in sessions]
    dates = [item.start_date for item in sessions]
    result = {
        "id": course.id,
        "title": course.title,
        "slug": course.slug,
        "excerpt": course.summary,
        "image": course.image_url,
        "image_url": course.image_url,
        "category": course_category(course.category),
        "status": "active",
        "level": course.level,
        "duration_hours": course.duration_hours,
        "available_modes": modes,
        "next_start_date": _iso(min(dates)) if dates else None,
        "starting_price": min(prices) if prices else None,
        "registration_open": bool(sessions),
        "instructors": course.instructors if isinstance(course.instructors, list) else [],
        "created_at": _iso(course.created_at),
    }
    if detailed:
        result.update({
            "description": course.description,
            "syllabus": course.syllabus if isinstance(course.syllabus, list) else [],
            "prerequisites": course.prerequisites if isinstance(course.prerequisites, list) else [],
            "sessions": [session_dict(item) for item in sessions],
        })
    return result


def _links(page: int, per_page: int, total_pages: int, extra: dict[str, str]) -> dict:
    def make(target: int) -> str:
        return "/api/v2/courses?" + urlencode({"page": target, "per_page": per_page, **extra})

    return {
        "self": make(page),
        "first": make(1),
        "prev": make(page - 1) if page > 1 else None,
        "next": make(page + 1) if page < total_pages else None,
        "last": make(total_pages),
    }


def _public_cache(response: Response) -> None:
    response.headers["Cache-Control"] = "public, max-age=30, s-maxage=60, stale-while-revalidate=30"
    response.headers["Vary"] = "Accept-Encoding"


@router.get("")
def list_courses_v2(
    response: Response,
    page: int = Query(default=1, ge=1, le=1_000_000),
    per_page: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None, max_length=100),
    q: str | None = Query(default=None, max_length=100),
    level: CourseLevel | None = None,
    category: str | None = Query(default=None, min_length=1, max_length=100),
    mode: CourseMode | None = None,
    city: str | None = Query(default=None, min_length=1, max_length=100),
    sort: CourseSort = "default",
    db: Session = Depends(get_db),
):
    stmt = select(Course).where(Course.is_active.is_(True))
    term = search if search is not None else q
    if term and term.strip():
        term = term.strip()
        stmt = stmt.where(or_(
            Course.title.ilike(f"%{term}%"),
            Course.summary.ilike(f"%{term}%"),
            Course.slug.ilike(f"%{term}%"),
        ))
    if level:
        stmt = stmt.where(Course.level == level)
    if category is not None and category != "all":
        stmt = stmt.where(Course.category == category)
    if mode or city:
        matching_sessions = select(CourseSession.course_id).where(
            CourseSession.course_id == Course.id,
            CourseSession.is_active.is_(True),
            CourseSession.registration_open.is_(True),
            CourseSession.remaining_capacity > 0,
        )
        if mode:
            matching_sessions = matching_sessions.where(CourseSession.mode == mode)
        if city:
            matching_sessions = matching_sessions.where(CourseSession.city == city)
        stmt = stmt.where(Course.id.in_(matching_sessions))

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    ordering = {
        "default": (Course.created_at.desc(), Course.id.asc()),
        "newest": (Course.created_at.desc(), Course.id.asc()),
        "oldest": (Course.created_at.asc(), Course.id.asc()),
        "title_asc": (Course.title.asc(), Course.id.asc()),
        "title_desc": (Course.title.desc(), Course.id.asc()),
    }[sort]
    rows = db.scalars(
        stmt.order_by(*ordering).offset((page - 1) * per_page).limit(per_page)
    ).all()
    total_pages = max(1, ceil(total / per_page))

    extra: dict[str, str] = {}
    if term:
        extra["search"] = term
    if level:
        extra["level"] = level
    if category is not None:
        extra["category"] = category
    if mode:
        extra["mode"] = mode
    if city:
        extra["city"] = city
    if sort != "default":
        extra["sort"] = sort

    _public_cache(response)
    return {
        "success": True,
        "message": "Courses retrieved successfully",
        "data": [course_item(db, row) for row in rows],
        "meta": {
            "current_page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
        },
        "links": _links(page, per_page, total_pages, extra),
    }


@router.get("/filters")
def course_filters(
    response: Response,
    db: Session = Depends(get_db),
):
    levels = db.scalars(
        select(Course.level).where(Course.is_active.is_(True)).distinct()
    ).all()
    categories = db.scalars(
        select(Course.category).where(
            Course.is_active.is_(True),
            Course.category.is_not(None),
            Course.category != "",
        ).distinct()
    ).all()
    session_base = (
        CourseSession.is_active.is_(True),
        CourseSession.registration_open.is_(True),
        CourseSession.remaining_capacity > 0,
        Course.is_active.is_(True),
    )
    modes = db.scalars(
        select(CourseSession.mode)
        .join(Course, Course.id == CourseSession.course_id)
        .where(*session_base)
        .distinct()
    ).all()
    cities = db.scalars(
        select(CourseSession.city)
        .join(Course, Course.id == CourseSession.course_id)
        .where(*session_base, CourseSession.city.is_not(None), CourseSession.city != "")
        .distinct()
    ).all()
    _public_cache(response)
    return {
        "success": True,
        "message": "Course filters retrieved successfully",
        "data": {
            "all": {"value": "all", "label": "تمامی دوره‌ها"},
            "categories": [
                {**course_category(value), "value": value, "label": value}
                for value in sorted(set(categories))
            ],
            "levels": [
                {"value": value, "label": _LEVEL_LABELS.get(value, value)}
                for value in sorted(set(levels))
            ],
            "modes": [
                {"value": value, "label": _MODE_LABELS.get(value, value)}
                for value in sorted(set(modes))
            ],
            "cities": [
                {"value": value, "label": value}
                for value in sorted(set(cities))
            ],
            "sort_options": [
                {"value": "default", "label": "پیش‌فرض"},
                {"value": "newest", "label": "جدیدترین"},
                {"value": "oldest", "label": "قدیمی‌ترین"},
                {"value": "title_asc", "label": "عنوان: الف تا ی"},
                {"value": "title_desc", "label": "عنوان: ی تا الف"},
            ],
        },
    }


@router.get("/catalog")
def full_course_catalog(
    response: Response,
    db: Session = Depends(get_db),
):
    # A finite one-call handoff for today's small catalog. Use paginated /courses
    # when the number of courses exceeds this bound.
    stmt = select(Course).where(Course.is_active.is_(True))
    count = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    courses = db.scalars(
        stmt.order_by(Course.created_at.desc(), Course.id.asc()).limit(100)
    ).all()
    facets = course_filters(response=response, db=db)["data"]
    _public_cache(response)
    return {
        "success": True,
        "message": "Full course catalog retrieved successfully",
        "data": {
            "all": facets["all"],
            "categories": facets["categories"],
            "courses": [course_item(db, course) for course in courses],
        },
        "meta": {"total": count, "truncated": count > len(courses)},
    }


@router.get("/{slug}/sessions")
def list_course_sessions_v2(
    slug: str,
    response: Response,
    mode: CourseMode | None = None,
    city: str | None = Query(default=None, min_length=1, max_length=100),
    db: Session = Depends(get_db),
):
    course = db.scalar(select(Course).where(
        Course.slug == slug, Course.is_active.is_(True)
    ))
    if course is None:
        raise APIError(404, "course_not_found", "دوره یافت نشد")
    stmt = select(CourseSession).where(
        CourseSession.course_id == course.id,
        CourseSession.is_active.is_(True),
        CourseSession.registration_open.is_(True),
        CourseSession.remaining_capacity > 0,
    )
    if mode:
        stmt = stmt.where(CourseSession.mode == mode)
    if city:
        stmt = stmt.where(CourseSession.city == city)
    rows = db.scalars(stmt.order_by(CourseSession.start_date, CourseSession.id)).all()
    _public_cache(response)
    return {
        "success": True,
        "message": "Course sessions retrieved successfully",
        "data": [session_dict(row) for row in rows],
        "meta": {"total": len(rows)},
    }


@router.get("/{slug}")
def get_course_v2(
    slug: str,
    response: Response,
    db: Session = Depends(get_db),
):
    course = db.scalar(select(Course).where(
        Course.slug == slug, Course.is_active.is_(True)
    ))
    if course is None:
        raise APIError(404, "course_not_found", "دوره یافت نشد")

    related_query = select(Course).where(
        Course.is_active.is_(True),
        Course.id != course.id,
        Course.level == course.level,
    ).order_by(Course.created_at.desc(), Course.id.asc()).limit(3)
    related = db.scalars(related_query).all()
    if not related:
        related = db.scalars(
            select(Course).where(
                Course.is_active.is_(True), Course.id != course.id
            ).order_by(Course.created_at.desc(), Course.id.asc()).limit(3)
        ).all()

    detail = course_item(db, course, detailed=True)
    detail["related_courses"] = [course_item(db, item) for item in related]
    _public_cache(response)
    return {
        "success": True,
        "message": "Course retrieved successfully",
        "data": detail,
    }
