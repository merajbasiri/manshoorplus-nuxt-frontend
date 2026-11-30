from datetime import datetime, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import get_settings
from app.db import Base, get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(bind=engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)

    def override_db():
        with maker() as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


USER = {"full_name": "کاربر آزمایشی", "email": "Test@Example.com", "password": "VeryStrongPassword123!"}


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def refresh_header(token):
    return {"X-Refresh-Token": f"Bearer {token}"}


def test_register_jwt_headers_me_refresh_rotation_logout(client):
    res = client.post("/auth/register", json=USER)
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["user"]["email"] == "test@example.com"
    assert data["token_type"] == "bearer" and data["expires_in"] == 900
    assert "password" not in str(data).lower()
    assert "set-cookie" not in res.headers

    settings = get_settings()
    access_claims = jwt.decode(
        data["access_token"], settings.jwt_secret_key, algorithms=["HS256"],
        issuer=settings.jwt_issuer, audience=settings.jwt_audience,
    )
    refresh_claims = jwt.decode(
        data["refresh_token"], settings.jwt_secret_key, algorithms=["HS256"],
        issuer=settings.jwt_issuer, audience=settings.jwt_audience,
    )
    assert access_claims["typ"] == "access"
    assert refresh_claims["typ"] == "refresh"
    assert access_claims["sid"] == refresh_claims["sid"]
    assert access_claims["exp"] - access_claims["iat"] == 900
    assert refresh_claims["exp"] > access_claims["exp"]

    assert client.get("/auth/me").status_code == 401
    assert client.get("/auth/me", headers=bearer(data["access_token"])).status_code == 200
    assert client.get("/auth/me", headers=bearer(data["refresh_token"])).status_code == 401

    rotated = client.post("/auth/refresh", headers=refresh_header(data["refresh_token"]))
    assert rotated.status_code == 200, rotated.text
    fresh = rotated.json()
    assert fresh["refresh_token"] != data["refresh_token"]
    assert fresh["access_token"] != data["access_token"]
    assert client.post("/auth/refresh", headers=refresh_header(data["refresh_token"])).status_code == 401
    assert client.get("/auth/me", headers=bearer(fresh["access_token"])).status_code == 200

    assert client.post("/auth/logout", headers=refresh_header(fresh["refresh_token"])).status_code == 204
    assert client.get("/auth/me", headers=bearer(fresh["access_token"])).status_code == 401
    assert client.post("/auth/refresh", headers=refresh_header(fresh["refresh_token"])).status_code == 401

    signed_in = client.post("/auth/login", json={"email": USER["email"], "password": USER["password"]})
    assert signed_in.status_code == 200
    assert client.get("/auth/me", headers=bearer(signed_in.json()["access_token"])).status_code == 200


def test_expired_access_and_wrong_token_type(client):
    data = client.post("/auth/register", json=USER).json()
    settings = get_settings()
    claims = jwt.decode(data["access_token"], options={"verify_signature": False})
    claims["exp"] = int(datetime.now(timezone.utc).timestamp()) - 5
    expired = jwt.encode(claims, settings.jwt_secret_key, algorithm="HS256")
    assert client.get("/auth/me", headers=bearer(expired)).status_code == 401
    assert client.post("/auth/refresh", headers=refresh_header(data["access_token"])).status_code == 401
    assert client.post("/auth/refresh", headers=refresh_header(data["refresh_token"])).status_code == 200


def test_missing_headers_and_invalid_signature(client):
    assert client.get("/auth/me").status_code == 401
    assert client.post("/auth/refresh").status_code == 401
    assert client.post("/auth/logout").status_code == 401
    assert client.post("/auth/refresh", headers={"X-Refresh-Token": "bad token"}).status_code == 401
    assert client.get("/auth/me", headers=bearer("not-a-jwt")).status_code == 401


def test_duplicate_email_and_invalid_password(client):
    assert client.post("/auth/register", json=USER).status_code == 201
    assert client.post("/auth/register", json={**USER, "email": "test@example.com"}).status_code == 409
    assert client.post("/auth/login", json={"email": USER["email"], "password": "incorrect"}).status_code == 401


def test_lockout_after_five_invalid_attempts(client):
    for _ in range(5):
        assert client.post("/auth/login", json={"email": "someone@example.com", "password": "wrong"}).status_code == 401
    assert client.post("/auth/login", json={"email": "someone@example.com", "password": "wrong"}).status_code == 429


def test_validation(client):
    assert client.post("/auth/register", json={**USER, "password": "short"}).status_code == 422
    assert client.post("/auth/register", json={**USER, "email": "bad"}).status_code == 422
