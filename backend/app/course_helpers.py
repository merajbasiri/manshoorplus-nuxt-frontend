"""Shared access control and response helpers for /api/v1."""
from datetime import datetime

from fastapi import Depends, Header
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AuthSession, User, utc_now
from app.course_taxonomy import course_category
from app.course_models import (
    Course, CourseSession, Registration, RegistrationAudit, RegistrationHistory, StaffAccess,
)
from app.security import decode_token, require_bearer


class APIError(Exception):
    def __init__(self, status: int, code: str, message: str, fields: dict | None = None):
        self.status = status
        self.code = code
        self.message = message
        self.fields = fields or {}


def staff_identity(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> tuple[User, StaffAccess]:
    token = require_bearer(authorization)
    claims = decode_token(token, "access")
    session = db.scalar(select(AuthSession).where(
        AuthSession.id == claims["sid"],
        AuthSession.user_id == claims["sub"],
        AuthSession.expires_at > utc_now(),
    ))
    user = db.get(User, claims["sub"])
    access = db.get(StaffAccess, claims["sub"])
    if not session or not user or not access or not access.is_active:
        raise APIError(403, "staff_forbidden", "دسترسی پنل برای این کاربر فعال نیست")
    return user, access


def admin_identity(identity: tuple[User, StaffAccess] = Depends(staff_identity)):
    if identity[1].role != "admin":
        raise APIError(403, "admin_required", "این عملیات فقط برای مدیر مجاز است")
    return identity


def audit(db: Session, user_id: str, action: str, registration_id: str | None = None):
    db.add(RegistrationAudit(
        staff_user_id=user_id, action=action, registration_id=registration_id
    ))


def change_status(db: Session, registration: Registration, next_status: str, user_id: str | None):
    old = registration.status
    if old != next_status:
        registration.status = next_status
        registration.updated_at = utc_now()
        db.add(RegistrationHistory(
            registration_id=registration.id, staff_user_id=user_id,
            from_status=old, to_status=next_status,
        ))


def session_dict(obj: CourseSession) -> dict:
    return {
        "id": obj.id, "course_id": obj.course_id, "mode": obj.mode,
        "city": obj.city, "venue": obj.venue, "start_date": obj.start_date,
        "schedule": obj.schedule, "price": obj.price,
        "capacity": obj.capacity, "remaining_capacity": obj.remaining_capacity,
        "registration_open": obj.registration_open, "is_active": obj.is_active,
    }


def course_dict(db: Session, obj: Course, detailed: bool = False) -> dict:
    sessions = db.scalars(select(CourseSession).where(
        CourseSession.course_id == obj.id,
        CourseSession.is_active.is_(True),
    )).all()
    open_sessions = [s for s in sessions if s.registration_open and s.remaining_capacity > 0]
    modes = sorted(set(s.mode for s in open_sessions))
    prices = [s.price for s in open_sessions]
    dates = [s.start_date for s in open_sessions]
    result = {
        "id": obj.id, "slug": obj.slug, "title": obj.title,
        "summary": obj.summary, "level": obj.level,
        "image": obj.image_url, "image_url": obj.image_url,
        "category": course_category(obj.category),
        "duration_hours": obj.duration_hours,
        "available_modes": modes,
        "next_start_date": min(dates) if dates else None,
        "starting_price": min(prices) if prices else None,
    }
    if detailed:
        result.update(
            description=obj.description, syllabus=obj.syllabus,
            prerequisites=obj.prerequisites, instructors=obj.instructors,
            is_active=obj.is_active,
        )
    return result


def registration_dict(obj: Registration) -> dict:
    return {
        "id": obj.id, "full_name": obj.full_name, "phone": obj.phone,
        "course_id": obj.course_id, "session_id": obj.session_id,
        "preferred_mode": obj.preferred_mode, "city": obj.city,
        "message": obj.message, "consent": obj.consent,
        "status": obj.status, "assigned_to": obj.assigned_to,
        "utm": {"source": obj.utm_source, "medium": obj.utm_medium, "campaign": obj.utm_campaign},
        "next_follow_up_at": obj.next_follow_up_at,
        "created_at": obj.created_at, "updated_at": obj.updated_at,
    }


def required_registration(db: Session, registration_id: str) -> Registration:
    obj = db.get(Registration, registration_id)
    if not obj or obj.deleted_at is not None:
        raise APIError(404, "registration_not_found", "درخواست ثبت‌نام یافت نشد")
    return obj


def required_course(db: Session, course_id: str) -> Course:
    obj = db.get(Course, course_id)
    if obj is None:
        raise APIError(404, "course_not_found", "دوره یافت نشد")
    return obj


def required_session(db: Session, session_id: str) -> CourseSession:
    obj = db.get(CourseSession, session_id)
    if obj is None:
        raise APIError(404, "session_not_found", "جلسه یا نوبت دوره یافت نشد")
    return obj


def check_session(db: Session, course_id: str, session_id: str, mode: str):
    s = required_session(db, session_id)
    if s.course_id != course_id or s.mode != mode:
        raise APIError(400, "session_mismatch", "سشن با دوره یا نوع ثبت‌نام مطابقت ندارد")
    if not s.is_active or not s.registration_open:
        raise APIError(400, "session_closed", "ثبت‌نام این نوبت بسته است")
    if s.remaining_capacity <= 0:
        raise APIError(422, "session_full", "ظرفیت این نوبت تکمیل است")
    return s
