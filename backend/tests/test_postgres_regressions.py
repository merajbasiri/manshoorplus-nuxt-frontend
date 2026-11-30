"""PostgreSQL-only integration/regression tests using a throwaway CI service.

Never touches Neon/Staging or any shared database. TEST_POSTGRES_URL must refer
to a disposable DB (CI uses its own postgres service with a fixed test name).
"""
import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from app.course_models import StaffAccess
from app.cms_models import CMSContent
from app.db import Base, get_db
from app.main import app


@pytest.fixture
def pg_api():
    url = os.getenv("TEST_POSTGRES_URL")
    if not url:
        pytest.skip("Disposable TEST_POSTGRES_URL not configured")
    if "mp_backend_qa" not in url or not url.startswith("postgresql+psycopg://"):
        pytest.fail("Refusing to run PostgreSQL QA against a non-disposable database")
    engine = create_engine(url, pool_pre_ping=True, pool_size=5, max_overflow=5)
    Base.metadata.create_all(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)

    def override():
        with maker() as db:
            yield db

    app.dependency_overrides[get_db] = override
    try:
        with TestClient(app) as client:
            yield client, maker
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_postgres_cms_facets_resist_missing_and_scalar_tags(pg_api):
    client, maker = pg_api
    signup = client.post("/auth/register", json={
        "full_name": "PostgreSQL QA User",
        "email": "pg-cms-qa@invalid.example",
        "password": "Disposable-Postgres-QA-123!",
    })
    assert signup.status_code == 201, signup.text
    user_id = signup.json()["user"]["id"]
    with maker() as db:
        for slug, tags in [
            ("valid-article", ["برنامه‌نویسی", "آموزش"]),
            ("missing-article", None),
            ("scalar-article", "not-a-list"),
            ("object-article", {"key": "value"}),
        ]:
            metadata = {"category": "آموزش"}
            if tags is not None:
                metadata["tags"] = tags
            db.add(CMSContent(
                content_type="article", locale="fa", slug=slug,
                title=slug+" title", summary="خلاصه تست", body="متن تست",
                data=metadata, status="published", created_by=user_id,
            ))
        db.commit()

    old_facets = client.get("/api/v1/content/article-filters?locale=fa")
    assert old_facets.status_code == 200, old_facets.text
    assert set(old_facets.json()["tags"]) == {"برنامه‌نویسی", "آموزش"}

    old_filtered = client.get("/api/v1/content?content_type=article&tag=آموزش")
    assert old_filtered.status_code == 200, old_filtered.text
    assert old_filtered.json()["total"] == 1

    new_facets = client.get("/api/v1/articles/filters")
    assert new_facets.status_code == 200
    assert {item["name"] for item in new_facets.json()["data"]["tags"]} == {
        "برنامه‌نویسی", "آموزش",
    }
    new_filtered = client.get("/api/v1/articles?tag=برنامه‌نویسی")
    assert new_filtered.status_code == 200, new_filtered.text
    assert new_filtered.json()["meta"]["total"] == 1


def test_postgres_concurrent_admin_demotions_cannot_lock_everyone_out(pg_api):
    client, maker = pg_api
    identities = []
    for index in (1, 2):
        response = client.post("/auth/register", json={
            "full_name": f"Parallel QA Admin {index}",
            "email": f"pg-admin-{index}@invalid.example",
            "password": "Disposable-Postgres-QA-123!",
        })
        assert response.status_code == 201, response.text
        identities.append(response.json())

    with maker() as db:
        for account in identities:
            db.add(StaffAccess(
                user_id=account["user"]["id"], role="admin", is_active=True,
            ))
        db.commit()

    barrier = Barrier(2)

    def deactivate_own_access(account):
        barrier.wait(timeout=15)
        uid = account["user"]["id"]
        result = client.patch(
            f"/api/v1/admin/staff/{uid}",
            json={"is_active": False},
            headers={"Authorization": "Bearer " + account["access_token"]},
        )
        return result.status_code, result.text

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(deactivate_own_access, account) for account in identities]
        outcomes = [future.result(timeout=25) for future in futures]
    assert sorted(status for status, _ in outcomes) == [200, 409], outcomes
    with maker() as db:
        active = db.scalar(select(func.count()).select_from(StaffAccess).where(
            StaffAccess.role == "admin",
            StaffAccess.is_active.is_(True),
        ))
    assert active == 1
