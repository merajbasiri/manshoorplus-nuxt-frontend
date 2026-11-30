"""Staging-safe read-only chat and ground-truth catalog retrieval tests."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.course_models import Course
from app.db import Base, get_db
from app.main import app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("CHATBOT_MODEL", raising=False)
    monkeypatch.setenv("CHATBOT_LLM_ENABLED", "0")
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
        for slug, title, category, level, active in [
            ("python-beginner", "پایتون مقدماتی", "پایتون", "beginner", True),
            ("python-advanced", "پایتون پیشرفته", "پایتون", "advanced", True),
            ("scratch-beginner", "اسکرچ مقدماتی", "Scratch", "beginner", True),
            ("internal-hidden", "دوره محرمانه", "محرمانه", "advanced", False),
        ]:
            db.add(Course(
                slug=slug, title=title, category=category, level=level,
                duration_hours=None, is_active=active,
                summary="", description="", syllabus=[], prerequisites=[], instructors=[],
            ))
        db.commit()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


def test_chat_retrieval_has_sources_no_guessed_facts(client):
    response = client.post("/api/v1/chatbot/ask", json={"question": "دوره پایتون مقدماتی دارید؟"})
    assert response.status_code == 200, response.text
    assert "no-store" in response.headers["cache-control"]
    data = response.json()["data"]
    assert data["mode"] == "extractive"
    assert data["sources"][0]["slug"] == "python-beginner"
    assert data["sources"][0]["duration_hours"] is None
    assert "محرمانه" not in str(response.json())


def test_chat_no_match_and_invalid_body(client):
    unknown = client.post("/api/v1/chatbot/ask", json={"question": "بلوچین صنعتی"})
    assert unknown.status_code == 200
    assert unknown.json()["data"]["total_sources"] == 0
    assert "اطلاعات تأییدشده" in unknown.json()["data"]["answer"]
    assert client.post("/api/v1/chatbot/ask", json={"question": "  "}).status_code == 422
    assert client.post("/api/v1/chatbot/ask", json={"question": "a" * 301}).status_code == 422


def test_chat_all_courses_discloses_only_public_catalog(client):
    response = client.post("/api/v1/chatbot/ask", json={"question": "تمامی دوره ها چی هستند؟"})
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["total_sources"] == 3
    assert {item["slug"] for item in data["sources"]} == {
        "python-beginner", "python-advanced", "scratch-beginner",
    }
    assert "internal-hidden" not in str(response.json())
