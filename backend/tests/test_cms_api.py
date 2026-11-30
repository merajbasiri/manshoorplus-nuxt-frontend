"""CMS API security, publication, audit and migration regression tests."""
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.course_models import StaffAccess


@pytest.fixture
def cms_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False}, poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)

    def override():
        with maker() as db:
            yield db

    app.dependency_overrides[get_db] = override
    with TestClient(app) as client:
        yield client, maker
    app.dependency_overrides.clear()
    engine.dispose()


def create_staff(client, maker, email="cms-admin@example.com", role="admin"):
    registered = client.post("/auth/register", json={
        "full_name": "CMS Test Admin", "email": email,
        "password": "CMS-Only-Tests-12345!",
    })
    assert registered.status_code == 201, registered.text
    user_id = registered.json()["user"]["id"]
    with maker() as db:
        db.add(StaffAccess(user_id=user_id, role=role, is_active=True))
        db.commit()
    logged_in = client.post("/api/v1/admin/auth/login", json={
        "email": email, "password": "CMS-Only-Tests-12345!",
    })
    assert logged_in.status_code == 200, logged_in.text
    return user_id, {"Authorization": f"Bearer {logged_in.json()['access_token']}"}


def content_payload(**overrides):
    data = {
        "content_type": "article",
        "locale": "fa",
        "slug": "cms-test-article",
        "title": "مقاله آزمایشی",
        "summary": "خلاصه مقاله",
        "body": "متن مقاله\nپاراگراف دوم",
        "image_url": "https://cdn.example.com/cms/article.webp",
        "image_alt": "تصویر مقاله",
        "data": {"author_name": "نویسنده آزمایشی", "tags": ["هوش مصنوعی", "آموزش"]},
        "seo_title": "عنوان سئو",
        "seo_description": "توضیحات سئو",
        "sort_order": 10,
        "is_featured": True,
    }
    data.update(overrides)
    return data


def test_cms_public_hides_drafts_and_scheduled_content(cms_client):
    client, maker = cms_client
    _, headers = create_staff(client, maker)
    draft = client.post("/api/v1/admin/content", json=content_payload(), headers=headers)
    assert draft.status_code == 201, draft.text
    assert draft.json()["status"] == "draft"
    assert client.get("/api/v1/content?content_type=article").json()["total"] == 0
    assert client.get("/api/v1/content/article/cms-test-article").status_code == 404

    scheduled_at = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    scheduled = client.post("/api/v1/admin/content", json=content_payload(
        slug="scheduled-article", status="published", published_at=scheduled_at,
    ), headers=headers)
    assert scheduled.status_code == 201, scheduled.text
    assert client.get("/api/v1/content?content_type=article").json()["total"] == 0

    published = client.patch(f"/api/v1/admin/content/{draft.json()['id']}",
        json={"status": "published"}, headers=headers)
    assert published.status_code == 200, published.text
    public = client.get("/api/v1/content?content_type=article&locale=fa")
    assert public.status_code == 200
    assert public.json()["total"] == 1
    item = public.json()["items"][0]
    assert item["slug"] == "cms-test-article"
    assert item["title"] == "مقاله آزمایشی"
    assert "created_by" not in item and "status" not in item
    assert "no-store" not in public.headers.get("cache-control", "")
    assert "s-maxage=60" in public.headers.get("cache-control", "")
    detail = client.get("/api/v1/content/article/cms-test-article")
    assert detail.status_code == 200
    assert detail.json()["data"]["author_name"] == "نویسنده آزمایشی"
    assert client.get("/api/v1/content/article/cms-test-article?locale=en").status_code == 404
    assert client.get("/api/v1/content?featured=true").json()["total"] == 1
    assert client.get("/api/v1/content?featured=false").json()["total"] == 0


def test_cms_admin_crud_revisions_soft_delete_and_restore(cms_client):
    client, maker = cms_client
    actor_id, headers = create_staff(client, maker)
    created = client.post("/api/v1/admin/content", json=content_payload(
        content_type="about", slug="academy", title="درباره مجموعه",
    ), headers=headers)
    assert created.status_code == 201, created.text
    content_id = created.json()["id"]
    assert created.json()["created_by"] == actor_id

    edited = client.patch(f"/api/v1/admin/content/{content_id}", json={
        "title": "درباره منشور پلاس",
        "body": "معرفی به‌روزشده",
        "status": "published",
    }, headers=headers)
    assert edited.status_code == 200, edited.text
    assert edited.json()["status"] == "published"
    assert edited.json()["published_at"] is not None

    revisions = client.get(f"/api/v1/admin/content/{content_id}/revisions", headers=headers)
    assert revisions.status_code == 200
    assert revisions.json()["total"] == 2
    assert [x["action"] for x in reversed(revisions.json()["items"])] == ["create", "publish"]
    assert revisions.json()["items"][0]["actor_user_id"] == actor_id

    deleted = client.delete(f"/api/v1/admin/content/{content_id}", headers=headers)
    assert deleted.status_code == 204
    assert client.get("/api/v1/content/about/academy").status_code == 404
    assert client.get(f"/api/v1/admin/content/{content_id}", headers=headers).status_code == 404
    assert client.get("/api/v1/admin/content?include_deleted=true", headers=headers).json()["total"] == 1

    restored = client.post(f"/api/v1/admin/content/{content_id}/restore", headers=headers)
    assert restored.status_code == 200, restored.text
    assert restored.json()["status"] == "draft"
    assert restored.json()["deleted_at"] is None
    assert client.get("/api/v1/content/about/academy").status_code == 404
    assert client.get(f"/api/v1/admin/content/{content_id}/revisions", headers=headers).json()["total"] == 4

    republished = client.patch(f"/api/v1/admin/content/{content_id}",
        json={"status": "published"}, headers=headers)
    assert republished.status_code == 200
    assert client.get("/api/v1/content/about/academy").status_code == 200


def test_cms_admin_acl_and_slug_conflicts(cms_client):
    client, maker = cms_client
    _, admin_headers = create_staff(client, maker, "cms-owner@example.com", "admin")
    _, support_headers = create_staff(client, maker, "cms-support@example.com", "support")
    assert client.get("/api/v1/admin/content").status_code == 401
    assert client.get("/api/v1/admin/content", headers=support_headers).status_code == 403
    assert client.post("/api/v1/admin/content", json=content_payload(),
                       headers=support_headers).status_code == 403

    admin_list = client.get("/api/v1/admin/content", headers=admin_headers)
    assert admin_list.status_code == 200
    assert "no-store" in admin_list.headers.get("cache-control", "")

    first = client.post("/api/v1/admin/content", json=content_payload(), headers=admin_headers)
    assert first.status_code == 201, first.text
    duplicate = client.post("/api/v1/admin/content", json=content_payload(), headers=admin_headers)
    assert duplicate.status_code == 409
    second = client.post("/api/v1/admin/content", json=content_payload(
        slug="another-article",
    ), headers=admin_headers)
    assert second.status_code == 201
    conflict = client.patch(f"/api/v1/admin/content/{second.json()['id']}",
        json={"slug": "cms-test-article"}, headers=admin_headers)
    assert conflict.status_code == 409
    assert client.get("/api/v1/admin/content?content_type=article&status=draft&page=1&page_size=1",
                      headers=admin_headers).json()["total"] == 2


def test_cms_validation_blocks_unsafe_urls_html_and_secret_metadata(cms_client):
    client, maker = cms_client
    _, headers = create_staff(client, maker)
    base = content_payload()
    for invalid in [
        {"image_url": "javascript:alert(1)"},
        {"image_url": "//evil.example/image.png"},
        {"image_url": "http://cdn.example.com/image.png"},
        {"body": "<script>alert(1)</script>"},
        {"data": {"refresh_token": "should-never-be-stored"}},
        {"data": {"cta_url": "javascript:alert(1)"}},
        {"data": {"social_links": {"linkedin": "javascript:alert(1)"}}},
        {"data": {"rich_text": "<img src=x onerror=alert(1)>" }},
        {"locale": "fa/../../en"},
        {"slug": "../bad-slug"},
        {"body": "x" * 50001},
        {"data": {"large": "x" * 12001}},
    ]:
        payload = {**base, **invalid}
        response = client.post("/api/v1/admin/content", json=payload, headers=headers)
        assert response.status_code == 422, (invalid, response.status_code, response.text)

    empty_patch = client.patch("/api/v1/admin/content/00000000-0000-0000-0000-000000000000",
                               json={}, headers=headers)
    assert empty_patch.status_code == 422
    unknown_type = client.post("/api/v1/admin/content",
        json={**base, "content_type": "not-a-cms-type"}, headers=headers)
    assert unknown_type.status_code == 422


def test_cms_locale_separation_and_public_pagination(cms_client):
    client, maker = cms_client
    _, headers = create_staff(client, maker)
    for locale, slug in [("fa", "fa-first"), ("fa", "fa-second"), ("en", "en-first")]:
        result = client.post("/api/v1/admin/content", json=content_payload(
            locale=locale, slug=slug, status="published",
        ), headers=headers)
        assert result.status_code == 201, result.text
    fa_page = client.get("/api/v1/content?locale=fa&page=1&page_size=1")
    assert fa_page.json()["total"] == 2 and len(fa_page.json()["items"]) == 1
    en_page = client.get("/api/v1/content?locale=en")
    assert en_page.json()["total"] == 1
    assert client.get("/api/v1/content?locale=fa&q=second").json()["total"] == 1


def test_cms_nullable_image_and_seo_fields_can_be_cleared(cms_client):
    client, maker = cms_client
    _, headers = create_staff(client, maker)
    created = client.post("/api/v1/admin/content", json=content_payload(), headers=headers)
    assert created.status_code == 201, created.text
    item_id = created.json()["id"]
    updated = client.patch(f"/api/v1/admin/content/{item_id}", json={
        "image_url": None, "image_alt": None,
        "seo_title": None, "seo_description": None,
    }, headers=headers)
    assert updated.status_code == 200, updated.text
    assert updated.json()["image_url"] is None
    assert updated.json()["image_alt"] is None
    assert updated.json()["seo_title"] is None
    assert updated.json()["seo_description"] is None
