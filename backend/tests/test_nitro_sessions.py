"""JWT session-management regression tests for the Nuxt/Nitro BFF handoff."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False}, poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)

    def override():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    engine.dispose()


def user_data(email):
    return {"full_name": "Sample Staging User", "email": email,
            "password": "Nonproduction-Example-12345!"}


def auth(access):
    return {"Authorization": f"Bearer {access}"}


def test_session_list_revoke_other_session_and_logout_all(client):
    registered = client.post("/auth/register", json=user_data("session@example.com"))
    assert registered.status_code == 201
    first = registered.json()
    login = client.post("/auth/login", json={
        "email": "session@example.com", "password": "Nonproduction-Example-12345!"
    })
    assert login.status_code == 200
    second = login.json()

    listed = client.get("/auth/sessions", headers=auth(second["access_token"]))
    assert listed.status_code == 200, listed.text
    sessions = listed.json()["items"]
    assert len(sessions) == 2
    assert sum(row["current"] for row in sessions) == 1
    assert all(set(row) == {"id", "created_at", "expires_at", "current"} for row in sessions)
    assert all("token_hash" not in row for row in sessions)
    assert "no-store" in listed.headers["Cache-Control"]
    other_session_id = next(row["id"] for row in sessions if not row["current"])

    deleted = client.delete(f"/auth/sessions/{other_session_id}",
                            headers=auth(second["access_token"]))
    assert deleted.status_code == 204, deleted.text
    assert client.get("/auth/me", headers=auth(first["access_token"])).status_code == 401
    assert client.post("/auth/refresh", headers={
        "X-Refresh-Token": f"Bearer {first['refresh_token']}"
    }).status_code == 401
    assert client.get("/auth/me", headers=auth(second["access_token"])).status_code == 200
    assert len(client.get("/auth/sessions", headers=auth(second["access_token"])).json()["items"]) == 1

    revoked = client.post("/auth/logout-all", headers=auth(second["access_token"]))
    assert revoked.status_code == 204
    assert "no-store" in revoked.headers["Cache-Control"]
    assert client.get("/auth/me", headers=auth(second["access_token"])).status_code == 401
    assert client.post("/auth/refresh", headers={
        "X-Refresh-Token": f"Bearer {second['refresh_token']}"
    }).status_code == 401


def test_session_idor_and_authentication_fail_closed(client):
    first = client.post("/auth/register", json=user_data("a@example.com")).json()
    second = client.post("/auth/register", json=user_data("b@example.com")).json()
    first_list = client.get("/auth/sessions", headers=auth(first["access_token"])).json()["items"]
    second_list = client.get("/auth/sessions", headers=auth(second["access_token"])).json()["items"]
    assert len(first_list) == len(second_list) == 1
    own_id = first_list[0]["id"]
    assert client.get("/auth/sessions").status_code == 401
    assert client.post("/auth/logout-all").status_code == 401
    assert client.delete(f"/auth/sessions/{own_id}").status_code == 401

    other_id = second_list[0]["id"]
    forbidden = client.delete(f"/auth/sessions/{other_id}", headers=auth(first["access_token"]))
    assert forbidden.status_code == 404
    missing = client.delete("/auth/sessions/nonexistent-id", headers=auth(first["access_token"]))
    assert missing.status_code == 404
    assert client.get("/auth/me", headers=auth(second["access_token"])).status_code == 200

    self_revoke = client.delete(f"/auth/sessions/{own_id}", headers=auth(first["access_token"]))
    assert self_revoke.status_code == 204
    assert client.get("/auth/sessions", headers=auth(first["access_token"])).status_code == 401
    assert client.get("/auth/me", headers=auth(second["access_token"])).status_code == 200
