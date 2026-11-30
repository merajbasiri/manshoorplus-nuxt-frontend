"""Staff CRM endpoints with auditable and reversible lead workflows."""
import csv
import io
from datetime import date, datetime, time

from fastapi import APIRouter, Depends, Query, Response
from fastapi.responses import StreamingResponse
from sqlalchemy import func, or_, select, update
from sqlalchemy.orm import Session

from app.course_helpers import (
    APIError, admin_identity, audit, change_status, check_session,
    registration_dict, required_registration, staff_identity,
)
from app.course_models import (
    Course, CourseSession, Registration, RegistrationHistory, RegistrationNote,
    RegistrationPayment, StaffAccess,
)
from app.course_schemas import ConvertInput, LeadStatus, Mode, NoteInput, RegistrationPatch
from app.db import get_db
from app.models import utc_now

router = APIRouter(prefix="/api/v1/admin/registrations", tags=["Admin: registrations"])


def safe_csv_cell(value: object) -> str:
    """Prevent spreadsheet formula evaluation in exported, user-controlled cells.

    Legacy/imported records may include leading Unicode whitespace, tabs or BOM
    before an Excel/Sheets formula. Prefix an apostrophe without losing data.
    """
    raw = "" if value is None else str(value)
    stripped = raw.lstrip(" \t\r\n\v\f\ufeff\u200b\u200c\u200d")
    if raw.startswith(("\t", "\r", "\n")) or stripped.startswith(("=", "+", "-", "@")):
        return "'" + raw
    return raw


def filtered_query(
    db: Session, *,
    status: LeadStatus | None = None,
    course_id: str | None = None,
    mode: Mode | None = None,
    assigned_to: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    q: str | None = None,
    staff_user_id: str | None = None,
):
    stmt = select(Registration).where(Registration.deleted_at.is_(None))
    if status:
        stmt = stmt.where(Registration.status == status)
    if course_id:
        stmt = stmt.where(Registration.course_id == course_id)
    if mode:
        stmt = stmt.where(Registration.preferred_mode == mode)
    if assigned_to == "me":
        stmt = stmt.where(Registration.assigned_to == staff_user_id)
    elif assigned_to == "none":
        stmt = stmt.where(Registration.assigned_to.is_(None))
    elif assigned_to:
        stmt = stmt.where(Registration.assigned_to == assigned_to)
    if from_date:
        stmt = stmt.where(Registration.created_at >= datetime.combine(from_date, time.min))
    if to_date:
        stmt = stmt.where(Registration.created_at <= datetime.combine(to_date, time.max))
    if q:
        stmt = stmt.where(or_(
            Registration.full_name.ilike(f"%{q}%"),
            Registration.phone.ilike(f"%{q}%"),
        ))
    return stmt


@router.get("")
def list_registrations(
    status: LeadStatus | None = None,
    course_id: str | None = None,
    mode: Mode | None = None,
    assigned_to: str | None = None,
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    q: str | None = Query(default=None, max_length=100),
    sort: str = Query(default="-created_at", pattern=r"^-?(created_at|updated_at)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    identity=Depends(staff_identity), db: Session = Depends(get_db),
):
    stmt = filtered_query(
        db, status=status, course_id=course_id, mode=mode,
        assigned_to=assigned_to, from_date=from_date,
        to_date=to_date, q=q, staff_user_id=identity[0].id,
    )
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    column = Registration.updated_at if sort.lstrip("-") == "updated_at" else Registration.created_at
    stmt = stmt.order_by(column.desc() if sort.startswith("-") else column.asc(), Registration.id)
    rows = db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).all()
    audit(db, identity[0].id, "list_registrations")
    db.commit()
    return {"items": [registration_dict(x) for x in rows], "total": total,
            "page": page, "page_size": page_size}


@router.get("/export")
def export_csv(
    status: LeadStatus | None = None,
    course_id: str | None = None,
    mode: Mode | None = None,
    assigned_to: str | None = None,
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    q: str | None = Query(default=None, max_length=100),
    identity=Depends(admin_identity), db: Session = Depends(get_db),
):
    query = filtered_query(
        db, status=status, course_id=course_id, mode=mode,
        assigned_to=assigned_to, from_date=from_date,
        to_date=to_date, q=q, staff_user_id=identity[0].id,
    )
    count = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    if count > 5000:
        raise APIError(400, "export_too_large", "برای خروجی، بازه زمانی محدودتری انتخاب کنید")
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "full_name", "phone", "course_id", "status", "assigned_to", "created_at"])
    for r in db.scalars(query.order_by(Registration.created_at)).all():
        # Never evaluate formulas from any legacy or new user-controlled cell.
        writer.writerow([r.id, safe_csv_cell(r.full_name), safe_csv_cell(r.phone), r.course_id,
                         r.status, r.assigned_to or "", r.created_at.isoformat()])
    audit(db, identity[0].id, "export_registrations")
    db.commit()
    return Response(content="\ufeff" + output.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="registrations.csv"'})


@router.get("/stats")
def statistics(
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    identity=Depends(staff_identity), db: Session = Depends(get_db),
):
    query = filtered_query(db, from_date=from_date, to_date=to_date)
    rows = db.scalars(query).all()
    by_status, by_course, by_source = {}, {}, {}
    for r in rows:
        by_status[r.status] = by_status.get(r.status, 0) + 1
        by_course[r.course_id] = by_course.get(r.course_id, 0) + 1
        src = r.utm_source or "unknown"
        by_source[src] = by_source.get(src, 0) + 1
    total = len(rows)
    audit(db, identity[0].id, "read_registration_stats")
    db.commit()
    return {"total": total, "by_status": by_status, "by_course": by_course,
            "by_source": by_source, "conversion_rate": round(
                by_status.get("paid", 0) / total, 4) if total else 0,
            "not_contacted": by_status.get("new", 0)}


@router.get("/{registration_id}")
def registration_detail(registration_id: str, identity=Depends(staff_identity),
                        db: Session = Depends(get_db)):
    obj = required_registration(db, registration_id)
    notes = db.scalars(select(RegistrationNote).where(
        RegistrationNote.registration_id == obj.id).order_by(RegistrationNote.created_at)).all()
    history = db.scalars(select(RegistrationHistory).where(
        RegistrationHistory.registration_id == obj.id).order_by(RegistrationHistory.created_at)).all()
    payment = db.scalar(select(RegistrationPayment).where(RegistrationPayment.registration_id == obj.id))
    audit(db, identity[0].id, "view_registration", obj.id)
    db.commit()
    return {**registration_dict(obj),
            "notes": [{"id": n.id, "note": n.note, "call_result": n.call_result,
                       "staff_user_id": n.staff_user_id, "created_at": n.created_at,
                       "next_follow_up_at": n.next_follow_up_at} for n in notes],
            "history": [{"from_status": h.from_status, "to_status": h.to_status,
                         "staff_user_id": h.staff_user_id, "created_at": h.created_at} for h in history],
            "payment": None if payment is None else {
                "amount": payment.amount, "payment_method": payment.payment_method,
                "created_at": payment.created_at}}


@router.patch("/{registration_id}")
def patch_registration(registration_id: str, data: RegistrationPatch,
                       identity=Depends(staff_identity), db: Session = Depends(get_db)):
    obj = required_registration(db, registration_id)
    if data.status:
        if data.status == "paid":
            raise APIError(400, "use_convert", "ثبت پرداخت فقط از طریق convert انجام می‌شود")
        if obj.status == "paid":
            raise APIError(409, "paid_locked", "برای تغییر وضعیت پرداخت، فرایند برگشت وجه لازم است")
        change_status(db, obj, data.status, identity[0].id)
    if "assigned_to" in data.model_fields_set:
        if data.assigned_to:
            assignee = db.get(StaffAccess, data.assigned_to)
            if not assignee or not assignee.is_active:
                raise APIError(404, "staff_not_found", "پشتیبان فعال یافت نشد")
        obj.assigned_to = data.assigned_to
    if "session_id" in data.model_fields_set:
        if obj.status == "paid":
            raise APIError(409, "paid_locked", "نوبت ثبت‌نام پرداخت‌شده قابل تغییر نیست")
        if data.session_id:
            check_session(db, obj.course_id, data.session_id, obj.preferred_mode)
        obj.session_id = data.session_id
    if "next_follow_up_at" in data.model_fields_set:
        obj.next_follow_up_at = data.next_follow_up_at
    obj.updated_at = utc_now()
    audit(db, identity[0].id, "update_registration", obj.id)
    db.commit()
    return registration_dict(obj)


@router.post("/{registration_id}/claim")
def claim_registration(registration_id: str, identity=Depends(staff_identity),
                       db: Session = Depends(get_db)):
    obj = required_registration(db, registration_id)
    if obj.assigned_to and obj.assigned_to != identity[0].id:
        raise APIError(409, "already_claimed", "این درخواست قبلاً توسط پشتیبان دیگری برداشته شده است")
    if obj.assigned_to is None:
        result = db.execute(update(Registration).where(
            Registration.id == obj.id, Registration.assigned_to.is_(None),
            Registration.deleted_at.is_(None)).values(
            assigned_to=identity[0].id, updated_at=utc_now()))
        if result.rowcount != 1:
            db.rollback()
            raise APIError(409, "already_claimed", "این درخواست هم‌زمان ارجاع داده شده است")
    audit(db, identity[0].id, "claim_registration", obj.id)
    db.commit()
    db.refresh(obj)
    return registration_dict(obj)


@router.post("/{registration_id}/notes", status_code=201)
def add_note(registration_id: str, data: NoteInput, identity=Depends(staff_identity),
             db: Session = Depends(get_db)):
    obj = required_registration(db, registration_id)
    note = RegistrationNote(registration_id=obj.id, staff_user_id=identity[0].id,
                            note=data.note, call_result=data.call_result,
                            next_follow_up_at=data.next_follow_up_at)
    db.add(note)
    if data.next_follow_up_at:
        obj.next_follow_up_at = data.next_follow_up_at
    if data.call_result:
        status = "no_answer" if data.call_result in ("busy", "no_answer") else "contacted"
        if obj.status not in ("paid", "cancelled"):
            change_status(db, obj, status, identity[0].id)
    audit(db, identity[0].id, "add_registration_note", obj.id)
    db.commit()
    return {"id": note.id, "registration_id": obj.id,
            "created_at": note.created_at, "status": obj.status}


@router.get("/{registration_id}/notes")
def list_notes(registration_id: str, identity=Depends(staff_identity),
               db: Session = Depends(get_db)):
    obj = required_registration(db, registration_id)
    notes = db.scalars(select(RegistrationNote).where(
        RegistrationNote.registration_id == obj.id).order_by(RegistrationNote.created_at)).all()
    audit(db, identity[0].id, "list_registration_notes", obj.id)
    db.commit()
    return {"items": [{"id": n.id, "note": n.note, "call_result": n.call_result,
                       "staff_user_id": n.staff_user_id, "created_at": n.created_at,
                       "next_follow_up_at": n.next_follow_up_at} for n in notes]}


@router.post("/{registration_id}/convert")
def convert_registration(registration_id: str, data: ConvertInput,
                         identity=Depends(staff_identity), db: Session = Depends(get_db)):
    obj = required_registration(db, registration_id)
    if obj.status == "paid":
        raise APIError(409, "already_paid", "این ثبت‌نام قبلاً پرداخت شده است")
    if obj.status == "cancelled":
        raise APIError(409, "registration_cancelled", "درخواست لغوشده قابل تبدیل نیست")
    session_id = data.session_id or obj.session_id
    if session_id:
        check_session(db, obj.course_id, session_id, obj.preferred_mode)
        # Atomic capacity decrement across concurrent Vercel instances.
        updated = db.execute(update(CourseSession).where(
            CourseSession.id == session_id,
            CourseSession.course_id == obj.course_id,
            CourseSession.mode == obj.preferred_mode,
            CourseSession.remaining_capacity > 0,
            CourseSession.is_active.is_(True),
            CourseSession.registration_open.is_(True),
        ).values(remaining_capacity=CourseSession.remaining_capacity - 1))
        if updated.rowcount != 1:
            db.rollback()
            raise APIError(422, "session_full", "ظرفیت این نوبت تکمیل است")
    obj.session_id = session_id
    change_status(db, obj, "paid", identity[0].id)
    payment = RegistrationPayment(
        registration_id=obj.id, session_id=session_id, amount=data.amount,
        payment_method=data.payment_method, staff_user_id=identity[0].id,
    )
    db.add(payment)
    audit(db, identity[0].id, "convert_registration", obj.id)
    db.commit()
    return {"id": obj.id, "status": "paid", "payment_id": payment.id}


@router.delete("/{registration_id}", status_code=204)
def soft_delete_registration(registration_id: str, identity=Depends(admin_identity),
                             db: Session = Depends(get_db)):
    obj = required_registration(db, registration_id)
    obj.deleted_at = utc_now()
    audit(db, identity[0].id, "soft_delete_registration", obj.id)
    db.commit()
    return Response(status_code=204)
