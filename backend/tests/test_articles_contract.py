"""Contract tests for new article DTO endpoints and legacy CMS compatibility."""
from datetime import timedelta
from urllib.parse import parse_qs, urlsplit

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.cms_models import CMSContent
from app.db import Base, get_db
from app.main import app
from app.models import User, utc_now


@pytest.fixture
def article_client():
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
    with factory() as db:
        user = User(
            id="a0c31100-a1b2-4c3d-8e4f-001122334455",
            full_name="CMS Editor — not article author",
            email="editor@invalid.example",
            password_hash="disabled-non-login-hash",
        )
        db.add(user)
        db.flush()
        now = utc_now()
        values = [
            ("article-ai-demo", "آشنایی با هوش مصنوعی", "fa", "published", 1, True,
             {"category": "هوش مصنوعی", "tags": ["آموزش", "مدل", "آموزش"],
              "read_time_minutes": 6, "views_count": 125,
              "author": {"id": 5, "name": "نویسنده آزمایشی",
                         "avatar": "https://example.com/avatar.png"}}),
            ("article-python-demo", "مقدمات Python", "fa", "published", 2, False,
             {"category": "برنامه‌نویسی Python", "tags": ["پایتون"],
              "read_time_minutes": 4}),
            ("article-draft", "Draft hidden", "fa", "draft", 3, False,
             {"category": "محرمانه", "tags": ["secret"]}),
            ("article-future", "Scheduled hidden", "fa", "published", 4, False,
             {"category": "آینده", "tags": ["future"]}),
            ("article-english", "English article", "en", "published", 5, False,
             {"category": "Technology", "tags": ["English"]}),
            ("article-removed", "Removed", "fa", "archived", 6, False,
             {"category": "آرشیو", "tags": ["removed"]}),
        ]
        for slug, title, locale, status, order, featured, metadata in values:
            db.add(CMSContent(
                content_type="article", slug=slug, title=title, locale=locale,
                summary="توضیح کوتاه مقاله", body="متن کامل این مقاله تستی",
                status=status, sort_order=order, is_featured=featured,
                image_url="https://example.com/cover.png" if order == 1 else None,
                data=metadata,
                created_by=user.id, updated_by=user.id,
                created_at=now, updated_at=now,
                published_at=(now + timedelta(days=1)) if slug == "article-future"
                else now if status == "published" else None,
                deleted_at=now if slug == "article-removed" else None,
            ))
        db.commit()
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    engine.dispose()


def test_envelope_exact_shape_and_real_not_fabricated_fields(article_client):
    r = article_client.get("/api/v1/articles?page=1&per_page=1")
    assert r.status_code == 200, r.text
    doc = r.json()
    assert set(doc) == {"success", "message", "data", "meta", "links"}
    assert doc["success"] is True
    assert doc["message"] == "Articles retrieved successfully"
    assert doc["meta"] == {
        "current_page": 1, "per_page": 1, "total": 2, "total_pages": 2,
        "has_next": True, "has_prev": False,
    }
    assert doc["links"] == {
        "self": "/api/v1/articles?page=1&per_page=1",
        "first": "/api/v1/articles?page=1&per_page=1",
        "prev": None,
        "next": "/api/v1/articles?page=2&per_page=1",
        "last": "/api/v1/articles?page=2&per_page=1",
    }
    item = doc["data"][0]
    assert set(item) == {
        "id", "title", "slug", "excerpt", "image", "image_url", "cover_image", "status", "reading_time",
        "views_count", "author", "category", "tags", "published_at", "created_at",
        "updated_at",
    }
    assert len(item["id"]) == 36 and isinstance(item["id"], str)
    assert item["slug"] == "article-ai-demo"
    assert item["status"] == "published"
    assert item["cover_image"] == "https://example.com/cover.png"
    assert item["image"] == item["image_url"] == item["cover_image"]
    assert item["excerpt"] == "توضیح کوتاه مقاله"
    assert item["reading_time"] == 6 and item["views_count"] == 125
    assert item["author"] == {
        "id": 5, "name": "نویسنده آزمایشی",
        "avatar": "https://example.com/avatar.png",
    }
    assert item["category"] == {
        "id": None, "name": "هوش مصنوعی", "slug": "هوش-مصنوعی",
    }
    assert item["tags"] == [
        {"id": None, "name": "آموزش", "slug": "آموزش"},
        {"id": None, "name": "مدل", "slug": "مدل"},
    ]
    assert item["published_at"].endswith("Z")
    assert item["created_at"].endswith("Z")
    assert "body" not in item and "password_hash" not in str(doc)
    assert "public" in r.headers["cache-control"]


def test_pagination_empty_page_missing_counters_and_links(article_client):
    r = article_client.get("/api/v1/articles?page=2&per_page=1")
    assert r.status_code == 200
    doc = r.json()
    assert doc["meta"]["total"] == 2
    assert doc["meta"]["has_next"] is False and doc["meta"]["has_prev"] is True
    assert doc["links"]["prev"] == "/api/v1/articles?page=1&per_page=1"
    assert doc["links"]["next"] is None
    item = doc["data"][0]
    assert item["slug"] == "article-python-demo"
    assert item["reading_time"] == 4
    assert item["views_count"] is None
    assert item["author"] == {"id": None, "name": None, "avatar": None}
    assert item["cover_image"] is None
    assert item["image"] is None and item["image_url"] is None
    out_of_range = article_client.get("/api/v1/articles?page=5&per_page=1").json()
    assert out_of_range["data"] == []
    assert out_of_range["meta"]["total_pages"] == 2
    assert out_of_range["links"]["prev"] == "/api/v1/articles?page=4&per_page=1"
    empty = article_client.get("/api/v1/articles?locale=tr").json()
    assert empty["data"] == []
    assert empty["meta"]["total"] == 0
    assert empty["meta"]["total_pages"] == 1
    assert empty["links"]["last"] == "/api/v1/articles?page=1&per_page=10&locale=tr"


def test_detail_filters_visibility_and_error_responses(article_client):
    detail = article_client.get("/api/v1/articles/article-ai-demo")
    assert detail.status_code == 200
    body = detail.json()
    assert set(body) == {"success", "message", "data"}
    assert body["message"] == "Article retrieved successfully"
    assert body["data"]["body"] == "متن کامل این مقاله تستی"
    assert body["data"]["image"] == "https://example.com/cover.png"
    assert body["data"]["category"]["name"] == "هوش مصنوعی"
    assert body["data"]["locale"] == "fa"
    assert body["data"]["featured"] is True
    assert "related_articles" in body["data"]
    related = body["data"]["related_articles"]
    assert [post["slug"] for post in related] == ["article-python-demo"]
    assert "article-draft" not in str(related)
    assert "article-future" not in str(related)
    assert "article-english" not in str(related)
    assert "article-removed" not in str(related)
    assert "body" not in related[0] and "created_by" not in related[0]
    for slug in ["article-draft", "article-future", "article-removed",
                 "article-english", "not-exist"]:
        result = article_client.get("/api/v1/articles/" + slug)
        assert result.status_code == 404, (slug, result.text)
    assert article_client.get("/api/v1/articles/article-english?locale=en").status_code == 200
    assert article_client.get("/api/v1/articles/../../etc").status_code in {404, 307}
    legacy = article_client.get("/api/v1/content?content_type=article&locale=fa")
    assert legacy.status_code == 200
    assert legacy.json()["total"] == 2
    assert "items" in legacy.json() and "data" not in legacy.json()


def test_composable_filters_sorted_links_and_options(article_client):
    base = "/api/v1/articles?"
    by_category = article_client.get(base + "category=هوش مصنوعی&tag=آموزش&featured=true&sort=newest")
    assert by_category.status_code == 200
    data = by_category.json()
    assert data["meta"]["total"] == 1
    assert data["data"][0]["slug"] == "article-ai-demo"
    query = parse_qs(urlsplit(data["links"]["self"]).query)
    assert query["category"] == ["هوش مصنوعی"]
    assert query["tag"] == ["آموزش"]
    assert query["featured"] == ["true"]
    assert query["sort"] == ["newest"]
    assert article_client.get(base + "category=محرمانه").json()["meta"]["total"] == 0
    assert article_client.get(base + "tag=پایتون").json()["data"][0]["slug"] == "article-python-demo"
    assert article_client.get(base + "tag=پایتون-دروغ").json()["meta"]["total"] == 0
    assert article_client.get(base + "search=python").json()["meta"]["total"] == 1
    assert article_client.get(base + "q=article-ai-demo").json()["meta"]["total"] == 1
    assert article_client.get(base + "featured=false").json()["meta"]["total"] == 1
    assert article_client.get(base + "sort=oldest").status_code == 200
    assert article_client.get(base + "sort=title_desc").status_code == 200
    assert article_client.get(base + "sort=title_asc").status_code == 200
    facets = article_client.get("/api/v1/articles/filters?locale=fa")
    assert facets.status_code == 200
    options = facets.json()["data"]
    assert options["categories"] == [
        {"id": None, "name": "برنامه‌نویسی Python", "slug": "برنامه-نویسی-python"},
        {"id": None, "name": "هوش مصنوعی", "slug": "هوش-مصنوعی"},
    ]
    tag_names = {t["name"] for t in options["tags"]}
    assert tag_names == {"آموزش", "مدل", "پایتون"}
    assert "محرمانه" not in str(options)
    assert "آینده" not in str(options)
    assert article_client.get("/api/v1/articles/filters?locale=en").json()["data"]["categories"][0]["name"] == "Technology"


def test_input_validation_rejects_invalid_page_size_and_sort(article_client):
    for target in (
        "/api/v1/articles?page=0",
        "/api/v1/articles?per_page=0",
        "/api/v1/articles?per_page=101",
        "/api/v1/articles?sort=not-valid",
        "/api/v1/articles?locale=../fa",
        "/api/v1/articles?search=" + "x" * 101,
    ):
        r = article_client.get(target)
        assert r.status_code == 422, (target, r.status_code, r.text)
