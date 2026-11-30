"""Integration tests for public blog filtering, sorting and facet security."""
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
    engine = create_engine("sqlite+pysqlite:///:memory:",
                           connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)

    def override():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = override
    with TestClient(app) as client:
        registered = client.post("/auth/register", json={
            "full_name": "Blog Filter Test User",
            "email": "blog-filter-tests@invalid.example",
            "password": "TestOnlyPassword-12345!",
        })
        assert registered.status_code == 201
        user_id = registered.json()["user"]["id"]
        with factory() as db:
            db.add(StaffAccess(user_id=user_id, role="admin", is_active=True))
            db.commit()
        login = client.post("/api/v1/admin/auth/login", json={
            "email": "blog-filter-tests@invalid.example",
            "password": "TestOnlyPassword-12345!",
        })
        assert login.status_code == 200
        yield client, {"Authorization": "Bearer " + login.json()["access_token"]}
    app.dependency_overrides.clear()
    engine.dispose()


def post_payload(slug, title, featured=False):
    return {
        "content_type": "article", "locale": "fa", "slug": slug,
        "title": title, "summary": "خلاصه تست مقاله", "body": "متن تست مقاله",
        "data": {"demo": True, "category": "آموزش", "tags": ["آموزش"]},
        "is_featured": featured, "status": "draft",
    }


def test_blog_filters_category_tag_featured_search_and_sort(live_client):
    client, auth = live_client
    posts = [
        ("ai-filter-demo", "هوش مصنوعی برای همه", "هوش مصنوعی", ["هوش مصنوعی", "آموزش"], True),
        ("python-filter-demo", "آموزش پایتون", "برنامه‌نویسی Python", ["پایتون", "آموزش"], False),
    ]
    for slug, title, category, tags, featured in posts:
        data = post_payload(slug, title, featured)
        data["data"]["category"] = category
        data["data"]["tags"] = tags
        data["status"] = "published"
        created = client.post("/api/v1/admin/content", json=data, headers=auth)
        assert created.status_code == 201, created.text

    url = "/api/v1/content?content_type=article&locale=fa"
    assert client.get(url).json()["total"] == 2
    assert [x["slug"] for x in client.get(url + "&category=هوش مصنوعی").json()["items"]] == [
        "ai-filter-demo"
    ]
    assert [x["slug"] for x in client.get(url + "&category=برنامه‌نویسی Python").json()["items"]] == [
        "python-filter-demo"
    ]
    assert client.get(url + "&category=ناموجود").json()["total"] == 0
    assert client.get(url + "&tag=آموزش").json()["total"] == 2
    assert client.get(url + "&tag=پایتون").json()["items"][0]["slug"] == "python-filter-demo"
    assert client.get(url + "&tag=پایتون+اضافی").json()["total"] == 0
    assert client.get(url + "&tag=هوش مصنوعی&category=برنامه‌نویسی Python").json()["total"] == 0
    assert client.get(url + "&featured=true").json()["total"] == 1
    assert client.get(url + "&featured=false").json()["total"] == 1
    assert client.get(url + "&q=python-filter-demo").json()["items"][0]["slug"] == "python-filter-demo"
    assert [x["slug"] for x in client.get(url + "&sort=title_asc").json()["items"]] == [
        "python-filter-demo", "ai-filter-demo"
    ]
    assert [x["slug"] for x in client.get(url + "&sort=title_desc").json()["items"]] == [
        "ai-filter-demo", "python-filter-demo"
    ]
    assert client.get(url + "&sort=newest").status_code == 200
    assert client.get(url + "&sort=oldest").status_code == 200
    assert client.get(url + "&sort=not-valid").status_code == 422
    assert client.get(url + "&page_size=0").status_code == 422
    assert client.get(url + "&category=" + "a" * 110).status_code == 422
    assert client.get(url + "&tag=پایتون&page_size=1&page=2").json()["total"] == 1


def test_public_filter_options_exclude_drafts_and_other_locales(live_client):
    client, auth = live_client
    for slug, status, locale, category, tags in [
        ("visible-post", "published", "fa", "هوش مصنوعی", ["AI", "آموزش"]),
        ("hidden-draft", "draft", "fa", "محرمانه", ["private"]),
        ("english-post", "published", "en", "Technology", ["EnglishTag"]),
    ]:
        payload = post_payload(slug, slug)
        payload["status"] = status
        payload["locale"] = locale
        payload["data"]["category"] = category
        payload["data"]["tags"] = tags
        res = client.post("/api/v1/admin/content", json=payload, headers=auth)
        assert res.status_code == 201, res.text

    fa = client.get("/api/v1/content/article-filters?locale=fa")
    assert fa.status_code == 200, fa.text
    assert fa.json()["categories"] == ["هوش مصنوعی"]
    assert fa.json()["tags"] == ["AI", "آموزش"]
    assert "private" not in str(fa.json())
    assert "Technology" not in str(fa.json())
    en = client.get("/api/v1/content/article-filters?locale=en")
    assert en.json()["categories"] == ["Technology"]
    assert en.json()["tags"] == ["EnglishTag"]
    assert "public" in fa.headers["Cache-Control"]


def test_filter_preview_contains_accessible_controls(live_client):
    client, _ = live_client
    response = client.get("/preview/blog")
    assert response.status_code == 200
    for name in ["blog-q", "blog-category", "blog-tag", "blog-sort",
                 "blog-featured", "blog-reset", "blog-pagination"]:
        assert f'id="{name}"' in response.text
    assert "filters?locale=fa" in response.text
    assert "/api/v1/articles" in response.text
    assert "noindex" in response.headers["X-Robots-Tag"]
