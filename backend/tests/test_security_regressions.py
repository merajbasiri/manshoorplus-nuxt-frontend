"""Regression coverage for CSV, CMS metadata and access-control edge cases.

All tests run against an isolated in-memory SQLite DB; no production data.
"""
import csv
import io

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.course_admin_regs import safe_csv_cell
from app.course_models import Course, Registration, StaffAccess
from app.cms_models import CMSContent
from app.db import Base, get_db
from app.main import app
from app.models import User


@pytest.fixture
def qa_client():
    engine = create_engine("sqlite+pysqlite:///:memory:",
                           connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)

    def override():
        with maker() as db:
            yield db

    app.dependency_overrides[get_db] = override
    with TestClient(app) as client:
        register = client.post("/auth/register", json={
            "full_name": "QA Administrator", "email": "qa-security@example.com",
            "password": "Local-QA-only-1234!",
        })
        assert register.status_code == 201, register.text
        admin = register.json()
        with maker() as db:
            db.add(StaffAccess(user_id=admin["user"]["id"], role="admin", is_active=True))
            db.commit()
        yield client, maker, admin
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.mark.parametrize("payload,expected", [
    ("=SUM(1,2)", "'=SUM(1,2)"),
    ("  =HYPERLINK(\"https://evil.test\")", "'  =HYPERLINK(\"https://evil.test\")"),
    ("\t@SUM(1,2)", "'\t@SUM(1,2)"),
    ("\r-2+1", "'\r-2+1"),
    ("\n+CMD", "'\n+CMD"),
    ("\ufeff=2+3", "'\ufeff=2+3"),
    ("\u200b=2+3", "'\u200b=2+3"),
    ("safe name", "safe name"),
    ("نام امن", "نام امن"),
    ("", ""),
    (None, ""),
])
def test_csv_formula_safe_cell(payload, expected):
    assert safe_csv_cell(payload) == expected


def test_csv_export_scrubs_legacy_records_and_preserves_safe_cells(qa_client):
    client, maker, admin = qa_client
    with maker() as db:
        course = Course(
            slug="security-qa", title="دوره تست امنیت", level="beginner",
            duration_hours=10, is_active=True,
        )
        db.add(course)
        db.flush()
        reg = Registration(
            course_id=course.id, full_name=" \t=HYPERLINK(\"https://evil.invalid\")",
            phone="09123456789", preferred_mode="online", consent=True,
        )
        db.add(reg)
        db.commit()
    headers={"Authorization": "Bearer " + admin["access_token"]}
    response=client.get("/api/v1/admin/registrations/export", headers=headers)
    assert response.status_code == 200, response.text
    body=response.content.decode("utf-8-sig")
    rows=list(csv.DictReader(io.StringIO(body)))
    assert len(rows)==1
    assert rows[0]["full_name"].startswith("'")
    assert rows[0]["full_name"].endswith("HYPERLINK(\"https://evil.invalid\")")
    assert rows[0]["phone"]=="09123456789"
    assert "no-store" in response.headers.get("cache-control", "")


def test_cms_facets_exclude_invalid_scalar_tags_and_keep_valid_array(qa_client):
    client, maker, admin = qa_client
    with maker() as db:
        for slug, tags in (
            ("valid-meta", ["AI", "آموزش"]),
            ("missing-tags", None),
            ("broken-scalar", "not-an-array"),
            ("broken-object", {"unexpected": "value"}),
        ):
            metadata={"category":"AI"}
            if tags is not None:
                metadata["tags"]=tags
            db.add(CMSContent(
                content_type="article", locale="fa", slug=slug,
                title=slug+" article", body="متن تست", summary="خلاصه",
                data=metadata, status="published", created_by=admin["user"]["id"],
            ))
        db.commit()
    public=client.get("/api/v1/content/article-filters?locale=fa")
    assert public.status_code==200, public.text
    assert public.json()["tags"]==["AI", "آموزش"]
    assert public.json()["categories"]==["AI"]
    filtered=client.get("/api/v1/content?content_type=article&tag=AI")
    assert filtered.status_code==200, filtered.text
    assert filtered.json()["total"]==1
    structured=client.get("/api/v1/articles/filters?locale=fa")
    assert structured.status_code==200
    assert {x["name"] for x in structured.json()["data"]["tags"]}=={"AI", "آموزش"}


def test_last_admin_guard_and_public_api_permissions(qa_client):
    client, maker, admin = qa_client
    uid=admin["user"]["id"]
    headers={"Authorization": "Bearer " + admin["access_token"]}
    rejected=client.patch(f"/api/v1/admin/staff/{uid}",
                          json={"role":"support"},headers=headers)
    assert rejected.status_code==409
    assert rejected.json()["error"]["code"]=="last_admin"
    assert client.get("/api/v1/admin/staff",headers=headers).json()["items"][0]["role"]=="admin"
    for path in (
        "/api/v1/admin/content",
        "/api/v1/admin/courses",
        "/api/v1/admin/registrations",
        "/api/v1/admin/staff",
    ):
        unauthorized=client.get(path)
        assert unauthorized.status_code==401, (path,unauthorized.text)
        assert "no-store" in unauthorized.headers.get("cache-control","")
    for path in ("/api/v1/articles", "/api/v1/content?content_type=article", "/api/v1/courses"):
        assert client.get(path).status_code==200


def test_missing_public_cms_content_is_not_cached_as_success(qa_client):
    client, _maker, _admin = qa_client
    for path in ("/api/v1/content/article/not-published",
                 "/api/v1/content/about/not-published"):
        result = client.get(path)
        assert result.status_code == 404
        assert "public" not in result.headers.get("cache-control", "").lower()
    ok = client.get("/api/v1/content?content_type=article")
    assert ok.status_code == 200
    assert "public" in ok.headers.get("cache-control", "")
