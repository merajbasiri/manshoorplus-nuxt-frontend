"""Contract and security regression tests for /api/v1 (isolated SQLite)."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest

from app.db import Base, get_db
from app.main import app
from app.course_models import StaffAccess, CourseSession, Registration
from app.models import User


@pytest.fixture
def session():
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


def seed_admin(client, maker, email="admin-test@example.com", role="admin"):
    res = client.post("/auth/register", json={
        "full_name": "Staging Administrator", "email": email,
        "password": "OnlyForTests-123456!",
    })
    assert res.status_code == 201, res.text
    user_id = res.json()["user"]["id"]
    with maker() as db:
        db.add(StaffAccess(user_id=user_id, role=role, is_active=True))
        db.commit()
    login = client.post("/api/v1/admin/auth/login", json={
        "email": email, "password": "OnlyForTests-123456!",
    })
    assert login.status_code == 200, login.text
    return user_id, {"Authorization": f"Bearer {login.json()['access_token']}"}, login.json()


def create_course_and_session(client, headers, capacity=1):
    c = client.post("/api/v1/admin/courses", json={
        "slug": "ai-basics", "title": "مبانی هوش مصنوعی",
        "summary": "دوره مقدماتی", "description": "آموزش مفاهیم اولیه",
        "level": "beginner", "duration_hours": 24,
        "syllabus": ["مفاهیم", "پرامپت نویسی"],
        "prerequisites": [], "instructors": [],
    }, headers=headers)
    assert c.status_code == 201, c.text
    course_id = c.json()["id"]
    s = client.post(f"/api/v1/admin/courses/{course_id}/sessions", json={
        "mode": "online", "start_date": "2027-01-01",
        "schedule": "شنبه‌ها ساعت 10", "price": 500000,
        "capacity": capacity,
    }, headers=headers)
    assert s.status_code == 201, s.text
    return course_id, s.json()["id"]


def registration_data(course_id, session_id, phone="09123456789"):
    return {
        "full_name": "هنرجوی آزمایشی", "phone": phone,
        "course_id": course_id, "session_id": session_id,
        "preferred_mode": "online", "consent": True,
        "utm": {"source": "instagram", "medium": "social"},
    }


def test_public_catalogue_registration_idempotency_and_no_store(session):
    client, maker = session
    assert client.get("/api/v1/courses").json()["total"] == 0
    r = client.post("/api/v1/registrations", json=registration_data("x" * 36, None))
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "course_not_found"
    assert client.get("/api/v1/admin/courses").status_code == 401
    admin_id, headers, tokens = seed_admin(client, maker)
    course_id, session_id = create_course_and_session(client, headers)
    assert client.get("/api/v1/courses?mode=online&level=beginner").json()["total"] == 1
    assert client.get("/api/v1/courses/ai-basics").status_code == 200
    assert client.get("/api/v1/courses/ai-basics/sessions").json()["items"][0]["remaining_capacity"] == 1
    payload = registration_data(course_id, session_id)
    created = client.post("/api/v1/registrations", json=payload,
                          headers={"Idempotency-Key": "test-key-123456"})
    assert created.status_code == 201, created.text
    assert created.json()["status"] == "new"
    assert "no-store" in created.headers["cache-control"]
    repeated = client.post("/api/v1/registrations", json=payload,
                           headers={"Idempotency-Key": "test-key-123456"})
    assert repeated.status_code == 201
    assert repeated.json()["id"] == created.json()["id"]
    assert client.post("/api/v1/registrations", json=payload).status_code == 409
    assert client.post("/api/v1/registrations", json={**payload, "consent": False}).status_code == 400
    assert client.post("/api/v1/registrations", json={**payload, "phone": "bad"}).status_code == 422
    assert client.post("/api/v1/otp/request", json={"phone": "09123456789"}).status_code == 501
    assert "no-store" in client.post("/auth/login", json={
        "email": "admin-test@example.com", "password": "OnlyForTests-123456!"
    }).headers["cache-control"]


def test_admin_claim_notes_convert_capacity_and_csv(session):
    client, maker = session
    admin_id, headers, tokens = seed_admin(client, maker)
    course_id, session_id = create_course_and_session(client, headers)
    payload = registration_data(course_id, session_id)
    lead = client.post("/api/v1/registrations", json=payload)
    assert lead.status_code == 201, lead.text
    lid = lead.json()["id"]
    assert client.get("/api/v1/admin/registrations", headers=headers).json()["total"] == 1
    claimed = client.post(f"/api/v1/admin/registrations/{lid}/claim", headers=headers)
    assert claimed.status_code == 200
    assert claimed.json()["assigned_to"] == admin_id
    noted = client.post(f"/api/v1/admin/registrations/{lid}/notes", json={
        "note": "تماس موفق", "call_result": "answered"
    }, headers=headers)
    assert noted.status_code == 201, noted.text
    assert noted.json()["status"] == "contacted"
    assert len(client.get(f"/api/v1/admin/registrations/{lid}/notes", headers=headers).json()["items"]) == 1
    converted = client.post(f"/api/v1/admin/registrations/{lid}/convert", json={
        "session_id": session_id, "amount": 500000, "payment_method": "bank_transfer"
    }, headers=headers)
    assert converted.status_code == 200, converted.text
    assert converted.json()["status"] == "paid"
    assert client.post(f"/api/v1/admin/registrations/{lid}/convert",
                       json={"amount": 500000, "payment_method": "bank_transfer"},
                       headers=headers).status_code == 409
    with maker() as db:
        assert db.get(CourseSession, session_id).remaining_capacity == 0
    assert client.get("/api/v1/courses/ai-basics/sessions").json()["items"] == []
    assert client.get("/api/v1/admin/registrations/stats", headers=headers).json()["by_status"]["paid"] == 1
    csv_res = client.get("/api/v1/admin/registrations/export", headers=headers)
    assert csv_res.status_code == 200 and b"registrations.csv" in csv_res.headers["content-disposition"].encode()
    detail = client.get(f"/api/v1/admin/registrations/{lid}", headers=headers).json()
    assert detail["payment"]["amount"] == 500000 and detail["phone"] == payload["phone"]
    assert client.delete(f"/api/v1/admin/registrations/{lid}", headers=headers).status_code == 204
    assert client.get(f"/api/v1/admin/registrations/{lid}", headers=headers).status_code == 404


def test_support_cannot_manage_catalogue_or_export(session):
    client, maker = session
    user_id, headers, tokens = seed_admin(client, maker, "support-test@example.com", role="support")
    assert client.get("/api/v1/admin/auth/me", headers=headers).json()["role"] == "support"
    assert client.get("/api/v1/admin/courses", headers=headers).status_code == 403
    assert client.get("/api/v1/admin/registrations/export", headers=headers).status_code == 403
    assert client.get("/api/v1/admin/registrations", headers=headers).status_code == 200
    assert client.post("/api/v1/admin/auth/refresh",
                       json={"refresh_token": tokens["refresh_token"]}).status_code == 200


def test_no_self_escalation_and_staff_management(session):
    client, maker = session
    user_id, headers, _ = seed_admin(client, maker)
    public = client.post("/auth/register", json={
        "full_name": "Ordinary User", "email": "ordinary@example.com",
        "password": "Ordinary-Pass-12345!"
    })
    assert public.status_code == 201
    public_headers = {"Authorization": "Bearer " + public.json()["access_token"]}
    assert client.get("/api/v1/admin/registrations", headers=public_headers).status_code == 403
    assert client.post("/api/v1/admin/auth/login", json={
        "email": "ordinary@example.com", "password": "Ordinary-Pass-12345!"
    }).status_code == 401
    created = client.post("/api/v1/admin/staff",
                          json={"email": "ordinary@example.com", "role": "support"},
                          headers=headers)
    assert created.status_code == 201
    assert created.json()["role"] == "support"
    assert client.patch(f"/api/v1/admin/staff/{user_id}",
                        json={"is_active": False}, headers=headers).status_code == 409



def test_admin_course_image_and_category_create_update_validation(session):
    client, maker = session
    _, headers, _ = seed_admin(client, maker, "catalog-admin@example.com")
    payload = {
        "slug": "category-image-test",
        "title": "دوره پیشرفته پایتون",
        "summary": "آموزش پیشرفته",
        "level": "advanced",
        "duration_hours": 10,
        "image_url": "https://cdn.example.com/courses/python.webp",
        "category": "  برنامه‌نویسی   پایتون  ",
    }
    created = client.post("/api/v1/admin/courses", json=payload, headers=headers)
    assert created.status_code == 201, created.text
    course_id = created.json()["id"]
    assert created.json()["image"] == payload["image_url"]
    assert created.json()["category"]["name"] == "برنامه‌نویسی پایتون"
    public = client.get("/api/v2/courses/category-image-test")
    assert public.status_code == 200
    assert public.json()["data"]["image"] == payload["image_url"]
    assert client.get("/api/v2/courses", params={"category": "برنامه‌نویسی پایتون"}).json()["meta"]["total"] == 1
    categories = client.get("/api/v2/courses/filters").json()["data"]["categories"]
    assert {"value": "برنامه‌نویسی پایتون", "label": "برنامه‌نویسی پایتون",
            "id": None, "name": "برنامه‌نویسی پایتون", "slug": "برنامه-نویسی-پایتون"} in categories

    legacy_update = {key: value for key, value in payload.items()
                     if key not in ("image_url", "category")}
    preserved = client.put(f"/api/v1/admin/courses/{course_id}",
                           json=legacy_update, headers=headers)
    assert preserved.status_code == 200
    assert preserved.json()["image"] == payload["image_url"]
    assert preserved.json()["category"]["name"] == "برنامه‌نویسی پایتون"

    updated = client.put(
        f"/api/v1/admin/courses/{course_id}",
        json={**payload, "image_url": None, "category": None},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["image"] is None and updated.json()["category"] is None
    assert client.get("/api/v2/courses/category-image-test").json()["data"]["category"] is None
    assert client.get("/api/v2/courses/filters").json()["data"]["categories"] == []

    for bad in ("javascript:alert(1)", "//evil.example/img.png", "http://example.com/img.png"):
        response = client.post("/api/v1/admin/courses", json={
            **payload, "slug": "invalid-course", "image_url": bad,
        }, headers=headers)
        assert response.status_code == 422
    assert client.get("/api/v2/courses?category=").status_code == 422
