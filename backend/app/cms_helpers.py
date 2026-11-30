"""CMS serializers and immutable revision helpers."""
from app.cms_models import CMSContent, CMSContentRevision


def content_snapshot(item: CMSContent) -> dict:
    return {
        "id": item.id,
        "content_type": item.content_type,
        "locale": item.locale,
        "slug": item.slug,
        "title": item.title,
        "summary": item.summary,
        "body": item.body,
        "image_url": item.image_url,
        "image_alt": item.image_alt,
        "data": item.data,
        "seo_title": item.seo_title,
        "seo_description": item.seo_description,
        "status": item.status,
        "sort_order": item.sort_order,
        "is_featured": item.is_featured,
        "published_at": item.published_at.isoformat() if item.published_at else None,
        "deleted_at": item.deleted_at.isoformat() if item.deleted_at else None,
    }


def public_content_dict(item: CMSContent) -> dict:
    return {
        "id": item.id,
        "content_type": item.content_type,
        "locale": item.locale,
        "slug": item.slug,
        "title": item.title,
        "summary": item.summary,
        "body": item.body,
        "image_url": item.image_url,
        "image_alt": item.image_alt,
        "data": item.data,
        "seo_title": item.seo_title,
        "seo_description": item.seo_description,
        "sort_order": item.sort_order,
        "is_featured": item.is_featured,
        "published_at": item.published_at,
    }


def admin_content_dict(item: CMSContent) -> dict:
    return {
        **content_snapshot(item),
        "created_at": item.created_at,
        "updated_at": item.updated_at,
        "created_by": item.created_by,
        "updated_by": item.updated_by,
    }


def add_revision(db, item: CMSContent, actor_id: str, action: str,
                 before: dict | None, after: dict | None) -> None:
    db.add(CMSContentRevision(
        content_id=item.id,
        actor_user_id=actor_id,
        action=action,
        before_data=before,
        after_data=after,
    ))
