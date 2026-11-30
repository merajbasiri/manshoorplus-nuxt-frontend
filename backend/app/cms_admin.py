"""Admin-only content management and append-only revision history."""
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.cms_helpers import add_revision, admin_content_dict, content_snapshot
from app.cms_models import CMSContent, CMSContentRevision
from app.cms_schemas import CMSContentCreate, CMSContentUpdate, ContentStatus, ContentType
from app.course_helpers import APIError, admin_identity
from app.db import get_db
from app.models import utc_now

router = APIRouter(prefix="/api/v1/admin/content", tags=["Admin CMS"])


def get_active_content(db: Session, content_id: str) -> CMSContent:
    row = db.get(CMSContent, content_id)
    if row is None or row.deleted_at is not None:
        raise APIError(404, "content_not_found", "محتوا یافت نشد")
    return row


@router.get("")
def list_admin_content(
    content_type: ContentType | None = None,
    locale: str | None = Query(default=None, pattern=r"^[a-z]{2,3}(?:-[A-Z]{2})?$"),
    status: ContentStatus | None = None,
    q: str | None = Query(default=None, max_length=100),
    include_deleted: bool = False,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    identity=Depends(admin_identity),
    db: Session = Depends(get_db),
):
    stmt = select(CMSContent)
    if not include_deleted:
        stmt = stmt.where(CMSContent.deleted_at.is_(None))
    if content_type:
        stmt = stmt.where(CMSContent.content_type == content_type)
    if locale:
        stmt = stmt.where(CMSContent.locale == locale)
    if status:
        stmt = stmt.where(CMSContent.status == status)
    if q:
        stmt = stmt.where(or_(
            CMSContent.title.ilike(f"%{q}%"),
            CMSContent.slug.ilike(f"%{q}%"),
        ))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.order_by(
        CMSContent.updated_at.desc(), CMSContent.id,
    ).offset((page - 1) * page_size).limit(page_size)).all()
    return {"items": [admin_content_dict(row) for row in rows],
            "total": total, "page": page, "page_size": page_size}


@router.post("", status_code=201)
def create_content(
    data: CMSContentCreate,
    identity=Depends(admin_identity),
    db: Session = Depends(get_db),
):
    now = utc_now()
    row = CMSContent(
        **data.model_dump(exclude={"published_at"}),
        published_at=(data.published_at or now) if data.status == "published" else None,
        created_by=identity[0].id,
        updated_by=identity[0].id,
    )
    db.add(row)
    try:
        db.flush()
        add_revision(db, row, identity[0].id, "create", None, content_snapshot(row))
        db.commit()
        db.refresh(row)
    except IntegrityError:
        db.rollback()
        raise APIError(409, "content_slug_taken", "این شناسه محتوا در همین نوع و زبان تکراری است") from None
    return admin_content_dict(row)


@router.get("/{content_id}")
def get_admin_content(
    content_id: str,
    identity=Depends(admin_identity),
    db: Session = Depends(get_db),
):
    return admin_content_dict(get_active_content(db, content_id))


@router.patch("/{content_id}")
def update_content(
    content_id: str,
    data: CMSContentUpdate,
    identity=Depends(admin_identity),
    db: Session = Depends(get_db),
):
    row = get_active_content(db, content_id)
    before = content_snapshot(row)
    changes = data.model_dump(exclude_unset=True)
    if "published_at" in changes and changes["published_at"] is None:
        raise APIError(422, "invalid_published_at", "تاریخ انتشار معتبر نیست")
    if "data" in changes and changes["data"] is None:
        raise APIError(422, "invalid_content_data", "داده تکمیلی نمی‌تواند null باشد")
    old_status = row.status
    for field, value in changes.items():
        setattr(row, field, value)
    if row.status == "published" and row.published_at is None:
        row.published_at = utc_now()
    if row.status == "draft":
        row.published_at = None
    if "published_at" in changes and row.status != "published":
        raise APIError(422, "invalid_published_at", "برای تعیین تاریخ انتشار، وضعیت باید published باشد")
    row.updated_at = utc_now()
    row.updated_by = identity[0].id
    if row.status == "published" and old_status != "published":
        action = "publish"
    elif row.status == "draft" and old_status == "published":
        action = "unpublish"
    elif row.status == "archived":
        action = "archive"
    else:
        action = "update"
    try:
        db.flush()
        add_revision(db, row, identity[0].id, action, before, content_snapshot(row))
        db.commit()
        db.refresh(row)
    except IntegrityError:
        db.rollback()
        raise APIError(409, "content_slug_taken", "این شناسه محتوا در همین نوع و زبان تکراری است") from None
    return admin_content_dict(row)


@router.delete("/{content_id}", status_code=204)
def delete_content(
    content_id: str,
    identity=Depends(admin_identity),
    db: Session = Depends(get_db),
):
    row = get_active_content(db, content_id)
    before = content_snapshot(row)
    row.status = "archived"
    row.deleted_at = utc_now()
    row.updated_at = utc_now()
    row.updated_by = identity[0].id
    add_revision(db, row, identity[0].id, "delete", before, content_snapshot(row))
    db.commit()
    return Response(status_code=204)


@router.post("/{content_id}/restore")
def restore_content(
    content_id: str,
    identity=Depends(admin_identity),
    db: Session = Depends(get_db),
):
    row = db.get(CMSContent, content_id)
    if row is None:
        raise APIError(404, "content_not_found", "محتوا یافت نشد")
    if row.deleted_at is None:
        raise APIError(409, "content_not_deleted", "این محتوا قبلاً حذف نشده است")
    before = content_snapshot(row)
    row.deleted_at = None
    row.status = "draft"
    row.published_at = None
    row.updated_at = utc_now()
    row.updated_by = identity[0].id
    add_revision(db, row, identity[0].id, "restore", before, content_snapshot(row))
    db.commit()
    db.refresh(row)
    return admin_content_dict(row)


@router.get("/{content_id}/revisions")
def list_content_revisions(
    content_id: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    identity=Depends(admin_identity),
    db: Session = Depends(get_db),
):
    row = db.get(CMSContent, content_id)
    if row is None:
        raise APIError(404, "content_not_found", "محتوا یافت نشد")
    stmt = select(CMSContentRevision).where(
        CMSContentRevision.content_id == content_id
    )
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    revisions = db.scalars(stmt.order_by(
        CMSContentRevision.created_at.desc(), CMSContentRevision.id.desc()
    ).offset((page - 1) * page_size).limit(page_size)).all()
    return {
        "items": [{
            "id": rev.id, "content_id": rev.content_id,
            "actor_user_id": rev.actor_user_id, "action": rev.action,
            "before_data": rev.before_data, "after_data": rev.after_data,
            "created_at": rev.created_at,
        } for rev in revisions],
        "total": total, "page": page, "page_size": page_size,
    }
