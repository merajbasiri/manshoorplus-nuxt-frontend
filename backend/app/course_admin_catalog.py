"""Staff-only endpoints and course/session management. Never expose admin bootstrap publicly."""
from fastapi import APIRouter, Depends, Header, Query, Response
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.course_helpers import (
    APIError, admin_identity, course_dict, required_course, required_session,
    session_dict, staff_identity,
)
from app.course_models import Course, CourseSession, Registration, StaffAccess
from app.course_schemas import (
    CourseInput, CourseStatus, SessionInput, SessionStatus, StaffCreate, StaffPatch,
)
from app.db import get_db
from app.models import User
from app.schemas import LoginRequest
from app.security import decode_token, normalize_email, require_bearer

router = APIRouter(prefix="/api/v1/admin", tags=["Admin: staff and courses"])


def staff_user(db: Session, user_id: str):
    staff = db.get(StaffAccess, user_id)
    user = db.get(User, user_id)
    if not staff or not user:
        raise APIError(404, "staff_not_found", "کارمند یافت نشد")
    return {"id": user.id, "name": user.full_name, "email": user.email,
            "role": staff.role, "is_active": staff.is_active}


@router.post("/auth/login")
def admin_login(payload: LoginRequest, db: Session = Depends(get_db)):
    from app.main import login as existing_login
    email = normalize_email(str(payload.email))
    user = db.scalar(select(User).where(User.email == email))
    staff = db.get(StaffAccess, user.id) if user else None
    if not staff or not staff.is_active:
        raise APIError(401, "invalid_credentials", "اطلاعات ورود یا سطح دسترسی معتبر نیست")
    response = existing_login(payload, db)
    return {
        "access_token": response.access_token, "refresh_token": response.refresh_token,
        "token_type": response.token_type, "expires_in": response.expires_in,
        "user": staff_user(db, user.id),
    }


@router.post("/auth/refresh")
def admin_refresh(
    data: dict, db: Session = Depends(get_db),
):
    from app.main import refresh as existing_refresh
    token = data.get("refresh_token")
    if not isinstance(token, str):
        raise APIError(400, "missing_refresh_token", "توکن تمدید لازم است")
    claims = decode_token(token, "refresh")
    staff = db.get(StaffAccess, claims["sub"])
    if not staff or not staff.is_active:
        raise APIError(403, "staff_forbidden", "مجوز کاربر پنل غیرفعال است")
    response = existing_refresh(x_refresh_token=f"Bearer {token}", db=db)
    return {
        "access_token": response.access_token, "refresh_token": response.refresh_token,
        "token_type": response.token_type, "expires_in": response.expires_in,
        "user": staff_user(db, claims["sub"]),
    }


@router.post("/auth/logout", status_code=204)
def admin_logout(
    x_refresh_token: str | None = Header(default=None, alias="X-Refresh-Token"),
    db: Session = Depends(get_db),
):
    from app.main import logout as existing_logout
    existing_logout(x_refresh_token=x_refresh_token, db=db)
    return Response(status_code=204)


@router.get("/auth/me")
def admin_me(identity=Depends(staff_identity), db: Session = Depends(get_db)):
    return staff_user(db, identity[0].id)


@router.get("/staff")
def list_staff(identity=Depends(admin_identity), db: Session = Depends(get_db)):
    members = db.scalars(select(StaffAccess).order_by(StaffAccess.created_at)).all()
    return {"items": [staff_user(db, access.user_id) for access in members]}


@router.post("/staff", status_code=201)
def create_staff(data: StaffCreate, identity=Depends(admin_identity), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == normalize_email(str(data.email))))
    if not user:
        raise APIError(404, "user_not_found", "ابتدا باید کاربر با حساب عادی ثبت‌نام کند")
    if db.get(StaffAccess, user.id):
        raise APIError(409, "staff_exists", "این کاربر قبلاً به پنل اضافه شده است")
    db.add(StaffAccess(user_id=user.id, role=data.role, is_active=True))
    db.commit()
    return staff_user(db, user.id)


@router.patch("/staff/{user_id}")
def patch_staff(user_id: str, data: StaffPatch, identity=Depends(admin_identity), db: Session = Depends(get_db)):
    current = db.get(StaffAccess, user_id)
    if not current:
        raise APIError(404, "staff_not_found", "کارمند یافت نشد")
    if current.role == "admin" and current.is_active and (
        (data.role is not None and data.role != "admin") or data.is_active is False
    ):
        # Lock all active admin rows before counting. Without row locks, two
        # concurrent requests can each see two admins and demote both to zero.
        # PostgreSQL serializes the check; SQLite ignores FOR UPDATE in tests.
        active_admins = db.scalars(
            select(StaffAccess).where(
                StaffAccess.role == "admin", StaffAccess.is_active.is_(True)
            ).order_by(StaffAccess.user_id).with_for_update()
        ).all()
        db.refresh(current)
        if current.role == "admin" and current.is_active and len(active_admins) <= 1:
            raise APIError(409, "last_admin", "آخرین مدیر فعال را نمی‌توان غیرفعال کرد")
    if data.role is not None:
        current.role = data.role
    if data.is_active is not None:
        current.is_active = data.is_active
    db.commit()
    return staff_user(db, user_id)


@router.get("/courses")
def admin_courses(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    identity=Depends(admin_identity), db: Session = Depends(get_db),
):
    total = db.scalar(select(func.count()).select_from(Course)) or 0
    rows = db.scalars(select(Course).order_by(Course.created_at.desc()).offset(
        (page - 1) * page_size).limit(page_size)).all()
    return {"items": [course_dict(db, c, True) for c in rows],
            "total": total, "page": page, "page_size": page_size}


@router.post("/courses", status_code=201)
def add_course(data: CourseInput, identity=Depends(admin_identity), db: Session = Depends(get_db)):
    if db.scalar(select(Course.id).where(Course.slug == data.slug)):
        raise APIError(409, "course_slug_taken", "این شناسه دوره تکراری است")
    c = Course(**data.model_dump())
    db.add(c)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise APIError(409, "course_slug_taken", "این شناسه دوره تکراری است") from None
    return course_dict(db, c, True)


@router.get("/courses/{course_id}")
def admin_course(course_id: str, identity=Depends(admin_identity), db: Session = Depends(get_db)):
    return course_dict(db, required_course(db, course_id), True)


@router.put("/courses/{course_id}")
def edit_course(course_id: str, data: CourseInput, identity=Depends(admin_identity),
                db: Session = Depends(get_db)):
    c = required_course(db, course_id)
    updates = data.model_dump()
    # Older clients may PUT the full v1 payload without the new optional fields.
    # Preserve already-saved media/category unless explicitly submitted.
    for optional in ("image_url", "category"):
        if optional not in data.model_fields_set:
            updates.pop(optional, None)
    for key, value in updates.items():
        setattr(c, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise APIError(409, "course_slug_taken", "شناسه دوره تکراری است") from None
    return course_dict(db, c, True)


@router.patch("/courses/{course_id}/status")
def set_course_status(course_id: str, data: CourseStatus,
                      identity=Depends(admin_identity), db: Session = Depends(get_db)):
    c = required_course(db, course_id)
    c.is_active = data.is_active
    db.commit()
    return course_dict(db, c, True)


@router.delete("/courses/{course_id}", status_code=204)
def remove_course(course_id: str, identity=Depends(admin_identity),
                  db: Session = Depends(get_db)):
    # Soft-delete: preserving historical leads and payment records.
    c = required_course(db, course_id)
    c.is_active = False
    db.commit()
    return Response(status_code=204)


@router.get("/courses/{course_id}/sessions")
def admin_sessions(course_id: str, identity=Depends(admin_identity),
                   db: Session = Depends(get_db)):
    required_course(db, course_id)
    sessions = db.scalars(select(CourseSession).where(
        CourseSession.course_id == course_id,
    ).order_by(CourseSession.start_date, CourseSession.id)).all()
    return {"items": [session_dict(s) for s in sessions]}


@router.post("/courses/{course_id}/sessions", status_code=201)
def add_session(course_id: str, data: SessionInput, identity=Depends(admin_identity),
                db: Session = Depends(get_db)):
    required_course(db, course_id)
    s = CourseSession(course_id=course_id, remaining_capacity=data.capacity, **data.model_dump())
    db.add(s)
    db.commit()
    return session_dict(s)


@router.put("/sessions/{session_id}")
def update_session(session_id: str, data: SessionInput, identity=Depends(admin_identity),
                   db: Session = Depends(get_db)):
    s = required_session(db, session_id)
    existing_leads = db.scalar(select(func.count()).select_from(Registration).where(
        Registration.session_id == s.id,
    )) or 0
    if existing_leads and s.mode != data.mode:
        raise APIError(409, "session_mode_locked", "تغییر نوع سشن دارای ثبت‌نام مجاز نیست")
    already_sold = s.capacity - s.remaining_capacity
    if data.capacity < already_sold:
        raise APIError(409, "capacity_below_sold", "ظرفیت جدید کمتر از فروش ثبت‌شده است")
    for key, value in data.model_dump().items():
        setattr(s, key, value)
    s.remaining_capacity = data.capacity - already_sold
    db.commit()
    return session_dict(s)


@router.patch("/sessions/{session_id}/status")
def session_status(session_id: str, data: SessionStatus,
                   identity=Depends(admin_identity), db: Session = Depends(get_db)):
    s = required_session(db, session_id)
    if data.registration_open is not None:
        s.registration_open = data.registration_open
    if data.is_active is not None:
        s.is_active = data.is_active
    db.commit()
    return session_dict(s)


@router.delete("/sessions/{session_id}", status_code=204)
def remove_session(session_id: str, identity=Depends(admin_identity),
                   db: Session = Depends(get_db)):
    s = required_session(db, session_id)
    s.is_active = False
    s.registration_open = False
    db.commit()
    return Response(status_code=204)
