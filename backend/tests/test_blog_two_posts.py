"""Two mock blog posts exercised against the full existing CMS API using isolated SQLite."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.course_models import StaffAccess


@pytest.fixture
def live_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)

    def override():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = override
    with TestClient(app) as client:
        created = client.post("/auth/register", json={
            "full_name": "Test-only Blog Admin",
            "email": "two-blog-tests@invalid.example",
            "password": "IsolatedBlogUnitTest-123!",
        })
        assert created.status_code == 201, created.text
        uid = created.json()["user"]["id"]
        with factory() as db:
            db.add(StaffAccess(user_id=uid, role="admin", is_active=True))
            db.commit()
        login = client.post("/api/v1/admin/auth/login", json={
            "email": "two-blog-tests@invalid.example",
            "password": "IsolatedBlogUnitTest-123!",
        })
        assert login.status_code == 200, login.text
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        yield client, headers
    app.dependency_overrides.clear()
    engine.dispose()


def post_payload(slug, title, featured=False):
    return {
        "content_type": "article",
        "locale": "fa",
        "slug": slug,
        "title": title,
        "summary": "یک مقاله نمونه برای اتصال بلاگ به CMS",
        "body": "متن نمونه آموزشی برای بررسی رندر جزئیات بلاگ.\n\nپاراگراف دوم برای بررسی نمایش متن.",
        "image_url": None,
        "image_alt": None,
        "data": {
            "demo": True,
            "category": "آموزش",
            "read_time_minutes": 4,
            "tags": ["آموزش", "منشور پلاس"],
        },
        "seo_title": title,
        "seo_description": "مقاله آموزشی نمونه برای تست اتصال API",
        "sort_order": 1 if featured else 2,
        "is_featured": featured,
        "status": "draft",
    }


def test_two_mock_blog_posts_full_create_publish_list_details_update_revision_flow(live_client):
    client, auth = live_client
    one = post_payload("ai-beginners-guide-demo", "هوش مصنوعی برای شروع", True)
    two = post_payload("python-for-beginners-demo", "پایتون برای شروع", False)

    assert client.get("/api/v1/content?content_type=article&locale=fa").json()["total"] == 0
    created = []
    for payload in (one, two):
        response = client.post("/api/v1/admin/content", json=payload, headers=auth)
        assert response.status_code == 201, response.text
        assert response.json()["status"] == "draft"
        created.append(response.json())
    assert client.get("/api/v1/content?content_type=article&locale=fa").json()["total"] == 0

    for post in created:
        detail = client.get("/api/v1/admin/content/" + post["id"], headers=auth)
        assert detail.status_code == 200
        assert detail.json()["slug"] == post["slug"]
        published = client.patch("/api/v1/admin/content/" + post["id"],
                                 json={"status": "published"}, headers=auth)
        assert published.status_code == 200
        assert published.json()["published_at"] is not None

    response = client.get("/api/v1/content?content_type=article&locale=fa")
    assert response.status_code == 200
    assert response.json()["total"] == 2
    assert [item["slug"] for item in response.json()["items"]] == [
        one["slug"], two["slug"],
    ]
    assert all(item["data"]["demo"] is True for item in response.json()["items"])
    assert all("created_by" not in item and "deleted_at" not in item
               for item in response.json()["items"])
    first_page = client.get("/api/v1/content?content_type=article&locale=fa&page_size=1")
    assert first_page.status_code == 200
    assert first_page.json()["total"] == 2
    assert len(first_page.json()["items"]) == 1
    second_page = client.get("/api/v1/content?content_type=article&locale=fa&page_size=1&page=2")
    assert second_page.json()["items"][0]["slug"] == two["slug"]
    assert client.get("/api/v1/content?content_type=article&featured=true").json()["total"] == 1
    assert client.get("/api/v1/content?content_type=article&featured=false").json()["total"] == 1
    assert client.get("/api/v1/content?content_type=article&q=python-for-beginners").json()["total"] == 1
    assert client.get("/api/v1/content?content_type=article&locale=en").json()["total"] == 0

    for post in created:
        resp = client.get("/api/v1/content/article/" + post["slug"])
        assert resp.status_code == 200
        assert resp.json()["slug"] == post["slug"]

    edit = client.patch("/api/v1/admin/content/" + created[1]["id"],
                        json={"summary": "خلاصه ویرایش‌شده", "data": {
                            **two["data"], "read_time_minutes": 6,
                        }}, headers=auth)
    assert edit.status_code == 200, edit.text
    assert edit.json()["data"]["read_time_minutes"] == 6
    assert client.get("/api/v1/content/article/" + two["slug"]).json()["summary"] == "خلاصه ویرایش‌شده"
    assert client.get("/api/v1/admin/content?content_type=article&status=published",
                      headers=auth).json()["total"] == 2
    history = client.get("/api/v1/admin/content/" + created[1]["id"] + "/revisions", headers=auth)
    assert history.status_code == 200
    assert history.json()["total"] == 3

    unpublish = client.patch("/api/v1/admin/content/" + created[0]["id"],
                             json={"status": "draft"}, headers=auth)
    assert unpublish.status_code == 200
    assert client.get("/api/v1/content/article/" + one["slug"]).status_code == 404
    assert client.get("/api/v1/content?content_type=article").json()["total"] == 1
    republish = client.patch("/api/v1/admin/content/" + created[0]["id"],
                             json={"status": "published"}, headers=auth)
    assert republish.status_code == 200

    removed = client.delete("/api/v1/admin/content/" + created[1]["id"], headers=auth)
    assert removed.status_code == 204
    assert client.get("/api/v1/content/article/" + two["slug"]).status_code == 404
    restore = client.post("/api/v1/admin/content/" + created[1]["id"] + "/restore", headers=auth)
    assert restore.status_code == 200
    assert restore.json()["status"] == "draft"
    assert client.get("/api/v1/content/article/" + two["slug"]).status_code == 404
    restore_pub = client.patch("/api/v1/admin/content/" + created[1]["id"],
                               json={"status": "published"}, headers=auth)
    assert restore_pub.status_code == 200
    assert client.get("/api/v1/content?content_type=article").json()["total"] == 2


def test_staging_preview_is_read_only_noindex_and_api_driven(live_client):
    client, _ = live_client
    res = client.get("/preview/blog")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert res.headers["X-Robots-Tag"] == "noindex, nofollow, noarchive"
    assert "no-store" in res.headers["Cache-Control"]
    assert "script-src 'nonce-" in res.headers["Content-Security-Policy"]
    assert "/api/v1/articles" in res.text
    assert "demoSlugs.has" in res.text
    assert "/api/v1/content" not in res.text
    assert "innerHTML" not in res.text
    assert "مقاله آزمایشی" in res.text
    assert client.get("/preview/blog", headers={"host": "manshoorplus.com"}).status_code == 404
    assert client.get("/api/v1/content?content_type=article").status_code == 200
