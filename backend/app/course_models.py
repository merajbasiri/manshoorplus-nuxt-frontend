"""Course catalogue, lead intake, staff ACL and audit models (additive schema)."""

import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models import utc_now


def uid() -> str:
    return str(uuid.uuid4())


class Course(Base):
    __tablename__ = "courses"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    slug: Mapped[str] = mapped_column(String(140), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    summary: Mapped[str] = mapped_column(String(600), nullable=False, default="")
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    level: Mapped[str] = mapped_column(String(20), nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(2048))
    category: Mapped[str | None] = mapped_column(String(100), index=False)
    duration_hours: Mapped[int | None] = mapped_column(Integer, nullable=True)
    syllabus: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    prerequisites: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    instructors: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)


class CourseSession(Base):
    __tablename__ = "course_sessions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    course_id: Mapped[str] = mapped_column(String(36), ForeignKey("courses.id"), nullable=False, index=True)
    mode: Mapped[str] = mapped_column(String(20), nullable=False)
    city: Mapped[str | None] = mapped_column(String(100))
    venue: Mapped[str | None] = mapped_column(String(200))
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    schedule: Mapped[str] = mapped_column(String(250), nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    remaining_capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    registration_open: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)


class StaffAccess(Base):
    __tablename__ = "staff_access"
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("auth_users.id"), primary_key=True)
    role: Mapped[str] = mapped_column(String(12), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)


class Registration(Base):
    __tablename__ = "course_registrations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    course_id: Mapped[str] = mapped_column(String(36), ForeignKey("courses.id"), nullable=False, index=True)
    session_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("course_sessions.id"))
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(11), nullable=False)
    preferred_mode: Mapped[str] = mapped_column(String(20), nullable=False)
    city: Mapped[str | None] = mapped_column(String(100))
    message: Mapped[str | None] = mapped_column(String(1500))
    consent: Mapped[bool] = mapped_column(Boolean, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="new")
    assigned_to: Mapped[str | None] = mapped_column(String(36), ForeignKey("staff_access.user_id"))
    next_follow_up_at: Mapped[datetime | None] = mapped_column(DateTime)
    utm_source: Mapped[str | None] = mapped_column(String(120))
    utm_medium: Mapped[str | None] = mapped_column(String(120))
    utm_campaign: Mapped[str | None] = mapped_column(String(120))
    idempotency_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    request_hash: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)
    __table_args__ = (Index("ix_course_registrations_phone_course_created", "phone", "course_id", "created_at"),)


class RegistrationNote(Base):
    __tablename__ = "registration_notes"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    registration_id: Mapped[str] = mapped_column(String(36), ForeignKey("course_registrations.id"), nullable=False, index=True)
    staff_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("staff_access.user_id"), nullable=False)
    note: Mapped[str] = mapped_column(String(2000), nullable=False)
    call_result: Mapped[str | None] = mapped_column(String(20))
    next_follow_up_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)


class RegistrationHistory(Base):
    __tablename__ = "registration_history"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    registration_id: Mapped[str] = mapped_column(String(36), ForeignKey("course_registrations.id"), nullable=False, index=True)
    staff_user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("staff_access.user_id"))
    from_status: Mapped[str | None] = mapped_column(String(20))
    to_status: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)


class RegistrationPayment(Base):
    __tablename__ = "registration_payments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    registration_id: Mapped[str] = mapped_column(String(36), ForeignKey("course_registrations.id"), unique=True, nullable=False)
    session_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("course_sessions.id"))
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    payment_method: Mapped[str] = mapped_column(String(40), nullable=False)
    staff_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("staff_access.user_id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)


class RegistrationAttempt(Base):
    __tablename__ = "registration_attempts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    phone_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    ip_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)


class RegistrationAudit(Base):
    __tablename__ = "registration_audit"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    staff_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("staff_access.user_id"), nullable=False)
    registration_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("course_registrations.id"))
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
