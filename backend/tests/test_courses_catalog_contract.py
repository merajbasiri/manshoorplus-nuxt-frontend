"""API contract tests for the additive article-style public course catalogue."""
from datetime import date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.course_models import Course, CourseSession
from app.db import Base, get_db
from app.main import app


@pytest.fixture
def course_catalog_client():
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
        created = {}
        rows = [
            ("prompt-demo", "مهندسی پرامپت", "آموزش طراحی پرامپت", "beginner", 16, 1),
            ("python-demo", "برنامه‌نویسی Python", "مبانی پایتون", "intermediate", 24, 2),
            ("scratch-demo", "برنامه‌نویسی Scratch", "برنامه‌نویسی کودک", "beginner", 16, 3),
            ("data-demo", "تحلیل داده", "مبانی تحلیل داده", "intermediate", 20, 4),
            ("inactive-demo", "دوره غیرفعال", "نباید نمایش داده شود", "advanced", 10, 5),
        ]
        for slug, title, summary, level, duration, order in rows:
            course = Course(
                id=f"00000000-0000-4000-8000-{order:012d}",
                slug=slug,
                title=title,
                summary=summary,
                description=f"شرح کامل {title}",
                level=level,
                category={
                    "prompt-demo": "هوش مصنوعی",
                    "python-demo": "برنامه‌نویسی",
                    "scratch-demo": "برنامه‌نویسی",
                    "inactive-demo": "دسته محرمانه",
                }.get(slug),
                image_url="https://cdn.example.com/courses/prompt.webp" if slug == "prompt-demo" else None,
                duration_hours=duration,
                syllabus=["مقدمه", "تمرین عملی"],
                prerequisites=[],
                instructors=["مدرس آزمایشی"],
                is_active=slug != "inactive-demo",
                created_at=datetime(2026, 11, order, 9, 0, 0),
            )
            db.add(course)
            created[slug] = course.id
        db.flush()

        sessions = [
            ("prompt-online", "prompt-demo", "online", None, date(2027, 1, 10), 4_800_000, 12, 12, True, True),
            ("python-online", "python-demo", "online", None, date(2027, 1, 15), 5_900_000, 10, 10, True, True),
            ("python-person", "python-demo", "in_person", "تهران", date(2027, 1, 17), 6_900_000, 8, 7, True, True),
            ("python-closed", "python-demo", "online", None, date(2027, 1, 20), 5_500_000, 10, 10, False, True),
            ("scratch-person", "scratch-demo", "in_person", "تهران", date(2027, 1, 22), 3_800_000, 8, 8, True, True),
            ("inactive-city", "inactive-demo", "in_person", "شیراز", date(2027, 1, 25), 2_000_000, 5, 5, True, True),
        ]
        for index, (suffix, slug, mode, city, start, price, capacity, remaining, opened, active) in enumerate(sessions, 1):
            db.add(CourseSession(
                id=f"10000000-0000-4000-8000-{index:012d}",
                course_id=created[slug],
                mode=mode,
                city=city,
                venue="شعبه آزمایشی" if city else None,
                start_date=start,
                schedule="شنبه‌ها ساعت ۱۷",
                price=price,
                capacity=capacity,
                remaining_capacity=remaining,
                registration_open=opened,
                is_active=active,
            ))
        db.commit()

    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    engine.dispose()


def test_course_list_uses_article_style_envelope_and_pagination(course_catalog_client):
    response = course_catalog_client.get("/api/v2/courses?page=1&per_page=2")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"success", "message", "data", "meta", "links"}
    assert body["success"] is True
    assert body["message"] == "Courses retrieved successfully"
    assert len(body["data"]) == 2
    assert body["meta"] == {
        "current_page": 1,
        "per_page": 2,
        "total": 4,
        "total_pages": 2,
        "has_next": True,
        "has_prev": False,
    }
    assert body["links"]["next"] == "/api/v2/courses?page=2&per_page=2"
    assert body["data"][0]["status"] == "active"
    assert "password_hash" not in body["data"][0]
    assert "public" in response.headers["cache-control"]


def test_course_list_search_level_mode_city_and_sort_filters(course_catalog_client):
    client = course_catalog_client
    assert client.get("/api/v2/courses?search=Python").json()["meta"]["total"] == 1
    assert client.get("/api/v2/courses?q=scratch").json()["meta"]["total"] == 1
    assert client.get("/api/v2/courses?level=beginner").json()["meta"]["total"] == 2

    online = client.get("/api/v2/courses?mode=online&per_page=20").json()
    assert {item["slug"] for item in online["data"]} == {"prompt-demo", "python-demo"}

    in_person_tehran = client.get(
        "/api/v2/courses?mode=in_person&city=" + "%D8%AA%D9%87%D8%B1%D8%A7%D9%86"
    ).json()
    assert {item["slug"] for item in in_person_tehran["data"]} == {"python-demo", "scratch-demo"}
    assert "mode=in_person" in in_person_tehran["links"]["self"]
    assert "city=" in in_person_tehran["links"]["self"]

    title_order = client.get("/api/v2/courses?sort=title_asc&per_page=20").json()
    assert title_order["data"][0]["slug"] == "python-demo"


def test_course_filter_options_only_include_public_available_values(course_catalog_client):
    response = course_catalog_client.get("/api/v2/courses/filters")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    data = body["data"]
    assert {item["value"] for item in data["levels"]} == {"beginner", "intermediate"}
    assert {item["value"] for item in data["modes"]} == {"online", "in_person"}
    assert {item["value"] for item in data["cities"]} == {"تهران"}
    assert {item["value"] for item in data["categories"]} == {"هوش مصنوعی", "برنامه‌نویسی"}
    assert data["all"] == {"value": "all", "label": "تمامی دوره‌ها"}
    assert all(item["slug"] and item["name"] for item in data["categories"])
    assert "دسته محرمانه" not in str(data)
    assert "شیراز" not in str(data)
    assert "محرمانه" not in str(data)


def test_course_detail_contains_syllabus_sessions_and_related_courses(course_catalog_client):
    response = course_catalog_client.get("/api/v2/courses/python-demo")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"success", "message", "data"}
    course = body["data"]
    assert course["slug"] == "python-demo"
    assert course["description"] == "شرح کامل برنامه‌نویسی Python"
    assert course["syllabus"] == ["مقدمه", "تمرین عملی"]
    assert course["prerequisites"] == []
    assert len(course["sessions"]) == 2
    assert all(session["registration_open"] is True for session in course["sessions"])
    assert all(session["remaining_capacity"] > 0 for session in course["sessions"])
    assert [item["slug"] for item in course["related_courses"]] == ["data-demo"]


def test_course_sessions_filters_and_not_found_errors(course_catalog_client):
    client = course_catalog_client
    sessions = client.get("/api/v2/courses/python-demo/sessions?mode=in_person&city=%D8%AA%D9%87%D8%B1%D8%A7%D9%86")
    assert sessions.status_code == 200
    assert sessions.json()["meta"]["total"] == 1
    assert sessions.json()["data"][0]["mode"] == "in_person"

    missing = client.get("/api/v2/courses/not-a-real-course")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "course_not_found"
    assert client.get("/api/v2/courses/missing/sessions").status_code == 404


def test_course_catalog_validation_and_legacy_v1_compatibility(course_catalog_client):
    client = course_catalog_client
    for path in (
        "/api/v2/courses?page=0",
        "/api/v2/courses?per_page=101",
        "/api/v2/courses?level=expert",
        "/api/v2/courses?sort=invalid",
        "/api/v2/courses?city=",
    ):
        response = client.get(path)
        assert response.status_code == 422, (path, response.text)
        assert response.json()["error"]["code"] == "validation_error"

    legacy = client.get("/api/v1/courses")
    assert legacy.status_code == 200
    assert "items" in legacy.json()
    assert "total" in legacy.json()
    assert "success" not in legacy.json()
    assert legacy.json()["total"] == 4



def test_course_category_image_and_filter_survive_pagination(course_catalog_client):
    client = course_catalog_client
    listing = client.get("/api/v2/courses", params={"category": "هوش مصنوعی", "per_page": 1})
    assert listing.status_code == 200
    payload = listing.json()
    assert payload["meta"]["total"] == 1
    assert payload["data"][0]["slug"] == "prompt-demo"
    assert payload["data"][0]["image"] == "https://cdn.example.com/courses/prompt.webp"
    assert payload["data"][0]["image_url"] == payload["data"][0]["image"]
    assert payload["data"][0]["category"] == {"id": None, "name": "هوش مصنوعی", "slug": "هوش-مصنوعی"}
    assert "category=" in payload["links"]["self"]

    combined = client.get("/api/v2/courses", params={"category": "برنامه‌نویسی", "mode": "in_person"})
    assert {c["slug"] for c in combined.json()["data"]} == {"python-demo", "scratch-demo"}
    no_match = client.get("/api/v2/courses", params={"category": "دسته محرمانه"})
    assert no_match.json()["meta"]["total"] == 0

    detail = client.get("/api/v2/courses/prompt-demo").json()["data"]
    assert detail["image"] == payload["data"][0]["image"]
    assert detail["category"]["name"] == "هوش مصنوعی"
    unclassified = client.get("/api/v2/courses/data-demo").json()["data"]
    assert unclassified["image"] is None and unclassified["category"] is None
    assert client.get("/api/v2/courses?category=").status_code == 422



def test_all_category_is_unfiltered(course_catalog_client):
    client = course_catalog_client
    result = client.get("/api/v2/courses?category=all&per_page=100")
    assert result.status_code == 200
    assert result.json()["meta"]["total"] == 4
    assert "category=all" in result.json()["links"]["self"]



def test_full_catalog_has_all_categories_and_courses(course_catalog_client):
    response = course_catalog_client.get("/api/v2/courses/catalog")
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["meta"] == {"total": 4, "truncated": False}
    assert len(data["data"]["courses"]) == 4
    assert data["data"]["all"]["value"] == "all"
    assert {x["name"] for x in data["data"]["categories"]} == {"هوش مصنوعی", "برنامه‌نویسی"}
    assert all("registration_open" in course for course in data["data"]["courses"])
