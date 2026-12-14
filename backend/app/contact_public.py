"""Contact intake and authenticated admin inbox; no public read endpoint."""
import json
from datetime import timedelta
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query
from pydantic import BaseModel, ConfigDict, EmailStr, Field, StrictBool, field_validator
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.contact_models import ContactMessage
from app.course_helpers import APIError, admin_identity
from app.db import get_db
from app.models import utc_now
from app.security import sha256

router = APIRouter(prefix="/api/v1", tags=["Contact"])


class ContactInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr | None = Field(default=None, max_length=254)
    phone: str
    subject: Literal["support", "consulting", "technical", "other"]
    message: str = Field(min_length=10, max_length=2000)
    consent: StrictBool

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value):
        value = value.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")).replace(" ", "").replace("-", "")
        if len(value) != 11 or not value.startswith("09") or not value.isascii() or not value.isdecimal():
            raise ValueError("Invalid mobile number")
        return value

    @field_validator("full_name", "message")
    @classmethod
    def no_nul(cls, value):
        if "\x00" in value:
            raise ValueError("Invalid text")
        return value


@router.post("/contact", status_code=201)
def create_contact(payload: ContactInput, idempotency_key: UUID = Header(alias="Idempotency-Key"), db: Session = Depends(get_db)):
    if not payload.consent:
        raise APIError(400, "consent_required", "رضایت برای تماس الزامی است")
    key = sha256(str(idempotency_key))
    fingerprint = sha256(json.dumps(payload.model_dump(mode="json"), sort_keys=True, ensure_ascii=False))
    # Serialize the small inbox write path on PostgreSQL, including rate-limit checks.
    # This is scoped to this transaction; it never locks course/auth tables.
    if db.get_bind().dialect.name == "postgresql":
        db.execute(text("SELECT pg_advisory_xact_lock(61520414)"))
    existing = db.scalar(select(ContactMessage).where(ContactMessage.idempotency_hash == key))
    if existing:
        if existing.request_hash != fingerprint:
            raise APIError(409, "idempotency_conflict", "درخواست با کلید قبلی متفاوت است")
        return {"id": existing.id}
    since = utc_now() - timedelta(hours=1)
    recent = select(func.count()).select_from(ContactMessage).where(ContactMessage.created_at >= since)
    if (db.scalar(recent.where(ContactMessage.phone == payload.phone)) or 0) >= 3 or (db.scalar(recent) or 0) >= 60:
        raise APIError(429, "rate_limited", "بعداً دوباره تلاش کنید")
    row = ContactMessage(full_name=payload.full_name, email=str(payload.email) if payload.email else None,
                         phone=payload.phone, subject=payload.subject, message=payload.message,
                         idempotency_hash=key, request_hash=fingerprint)
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise APIError(409, "contact_conflict", "درخواست تکراری است") from None
    return {"id": row.id}


@router.get("/admin/contact-messages")
def list_contacts(page: int = Query(default=1, ge=1, le=10000), page_size: int = Query(default=20, ge=1, le=100),
                  identity=Depends(admin_identity), db: Session = Depends(get_db)):
    total = db.scalar(select(func.count()).select_from(ContactMessage)) or 0
    rows = db.scalars(select(ContactMessage).order_by(ContactMessage.created_at.desc(), ContactMessage.id).offset((page-1)*page_size).limit(page_size)).all()
    return {"total": total, "page": page, "page_size": page_size, "items": [
        {"id": r.id, "full_name": r.full_name, "email": r.email, "phone": r.phone,
         "subject": r.subject, "message": r.message, "created_at": r.created_at} for r in rows
    ]}
