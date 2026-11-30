"""Public course discovery and privacy-aware registration lead intake."""
import os
import json
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Header, Query, Request, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.course_helpers import APIError, check_session, course_dict, session_dict
from app.course_models import (
    Course, CourseSession, Registration, RegistrationAttempt, RegistrationHistory,
)
from app.course_schemas import Level, Mode, RegistrationInput
from app.db import get_db
from app.models import utc_now
from app.security import sha256

router = APIRouter(prefix="/api/v1", tags=["Courses and registrations"])


@router.get("/courses")
def list_courses(
    mode: Mode | None = None,
    level: Level | None = None,
    q: str | None = Query(default=None, max_length=100),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = select(Course).where(Course.is_active.is_(True))
    if level:
        query = query.where(Course.level == level)
    if q:
        query = query.where(Course.title.ilike(f"%{q}%"))
    if mode:
        available = select(CourseSession.course_id).where(
            CourseSession.mode == mode, CourseSession.is_active.is_(True),
            CourseSession.registration_open.is_(True),
            CourseSession.remaining_capacity > 0,
        )
        query = query.where(Course.id.in_(available))
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    courses = db.scalars(query.order_by(Course.created_at.desc(), Course.id).offset(
        (page - 1) * page_size).limit(page_size)).all()
    return {
        "items": [course_dict(db, course) for course in courses],
        "total": total, "page": page, "page_size": page_size,
    }


@router.get("/courses/{slug}")
def get_course(slug: str, db: Session = Depends(get_db)):
    course = db.scalar(select(Course).where(
        Course.slug == slug, Course.is_active.is_(True)
    ))
    if not course:
        raise APIError(404, "course_not_found", "دوره موجود نیست یا غیرفعال است")
    return course_dict(db, course, detailed=True)


@router.get("/courses/{slug}/sessions")
def list_course_sessions(
    slug: str,
    mode: Mode | None = None,
    city: str | None = Query(default=None, max_length=100),
    db: Session = Depends(get_db),
):
    course = db.scalar(select(Course).where(
        Course.slug == slug, Course.is_active.is_(True),
    ))
    if not course:
        raise APIError(404, "course_not_found", "دوره موجود نیست یا غیرفعال است")
    query = select(CourseSession).where(
        CourseSession.course_id == course.id,
        CourseSession.is_active.is_(True),
        CourseSession.registration_open.is_(True),
        CourseSession.remaining_capacity > 0,
    )
    if mode:
        query = query.where(CourseSession.mode == mode)
    if city:
        query = query.where(CourseSession.city == city)
    return {"items": [session_dict(s) for s in db.scalars(query.order_by(
        CourseSession.start_date, CourseSession.id)).all()]}


def _check_rate(db: Session, phone: str, request: Request):
    since = utc_now() - timedelta(hours=1)
    # Vercel overwrites x-forwarded-for to prevent IP spoofing at its ingress.
    # Ignore forwarding headers on local/non-Vercel requests.
    ip = (request.headers.get("x-vercel-forwarded-for") or request.headers.get("x-forwarded-for")) if os.getenv("VERCEL") == "1" else None
    ip = (ip or (request.client.host if request.client else "unknown")).split(",")[0].strip()
    phone_hash, ip_hash = sha256(phone), sha256(ip)
    phone_count = db.scalar(select(func.count(RegistrationAttempt.id)).where(
        RegistrationAttempt.phone_hash == phone_hash,
        RegistrationAttempt.created_at >= since,
    )) or 0
    ip_count = db.scalar(select(func.count(RegistrationAttempt.id)).where(
        RegistrationAttempt.ip_hash == ip_hash,
        RegistrationAttempt.created_at >= since,
    )) or 0
    if phone_count >= 5 or ip_count >= 30:
        raise APIError(429, "rate_limited", "تعداد تلاش‌ها زیاد است؛ بعداً امتحان کنید")
    db.add(RegistrationAttempt(phone_hash=phone_hash, ip_hash=ip_hash))


@router.post("/registrations", status_code=status.HTTP_201_CREATED)
def create_registration(
    payload: RegistrationInput, request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    db: Session = Depends(get_db),
):
    if not payload.consent:
        raise APIError(400, "consent_required", "رضایت برای تماس الزامی است")
    if payload.verification_token:
        raise APIError(400, "otp_not_enabled", "تأیید پیامکی فعلاً فعال نیست")
    if idempotency_key is not None and not (8 <= len(idempotency_key) <= 128):
        raise APIError(400, "invalid_idempotency_key", "کلید یکتایی باید ۸ تا ۱۲۸ کاراکتر باشد")
    fingerprint = sha256(json.dumps(payload.model_dump(mode="json"), sort_keys=True, ensure_ascii=False))
    key_hash = sha256(idempotency_key) if idempotency_key else None
    if key_hash:
        existing = db.scalar(select(Registration).where(Registration.idempotency_hash == key_hash))
        if existing:
            if existing.request_hash != fingerprint:
                raise APIError(409, "idempotency_conflict", "این کلید برای درخواست دیگری استفاده شده است")
            return {"id": existing.id, "status": existing.status, "message": "درخواست قبلاً ثبت شده است"}

    course = db.get(Course, payload.course_id)
    if course is None or not course.is_active:
        raise APIError(404, "course_not_found", "دوره موردنظر یافت نشد")
    if payload.session_id:
        check_session(db, course.id, payload.session_id, payload.preferred_mode)
    cutoff = utc_now() - timedelta(minutes=10)
    duplicated = db.scalar(select(Registration.id).where(
        Registration.phone == payload.phone,
        Registration.course_id == course.id,
        Registration.created_at >= cutoff,
        Registration.deleted_at.is_(None),
    ).limit(1))
    if duplicated:
        raise APIError(409, "duplicate_registration", "درخواست مشابهی اخیراً ثبت شده است")

    _check_rate(db, payload.phone, request)
    utm = payload.utm
    reg = Registration(
        full_name=payload.full_name, phone=payload.phone,
        course_id=course.id, session_id=payload.session_id,
        preferred_mode=payload.preferred_mode, city=payload.city,
        message=payload.message, consent=True, status="new",
        utm_source=utm.source if utm else None,
        utm_medium=utm.medium if utm else None,
        utm_campaign=utm.campaign if utm else None,
        idempotency_hash=key_hash, request_hash=fingerprint,
    )
    db.add(reg)
    try:
        db.flush()
        db.add(RegistrationHistory(registration_id=reg.id, from_status=None, to_status="new"))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise APIError(409, "registration_conflict", "این درخواست قبلاً ثبت شده است") from None
    return {"id": reg.id, "status": reg.status, "message": "درخواست ثبت شد؛ پشتیبانی تماس می‌گیرد"}


@router.post("/otp/request", status_code=501)
@router.post("/otp/verify", status_code=501)
def otp_not_configured():
    # Never issue fake verification codes or tokens.
    raise APIError(501, "otp_not_configured", "سرویس ارسال پیامک هنوز پیکربندی نشده است")
