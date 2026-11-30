"""Validate real Alembic migration on an empty database, not only ORM create_all."""
import os
import subprocess
import sys

from sqlalchemy import create_engine, inspect, text


def test_alembic_upgrades_existing_auth_schema_to_course_crm(tmp_path):
    db_file = tmp_path / "migrations.db"
    url = f"sqlite:///{db_file.as_posix()}"
    env = {**os.environ, "DATABASE_URL": url, "ENVIRONMENT": "test"}
    p = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        env=env, check=False, capture_output=True, text=True, timeout=30,
    )
    assert p.returncode == 0, p.stdout + p.stderr
    engine = create_engine(url)
    names = set(inspect(engine).get_table_names())
    assert {
        "auth_users", "auth_sessions", "courses", "course_sessions",
        "course_registrations", "staff_access", "registration_notes",
        "registration_history", "registration_payments", "registration_attempts",
        "registration_audit", "cms_content", "cms_content_revisions", "alembic_version",
    }.issubset(names)
    with engine.connect() as conn:
        assert conn.execute(text("SELECT version_num FROM alembic_version")).scalar() == "20261123_05"
    course_cols = {col["name"] for col in inspect(engine).get_columns("courses")}
    assert {"image_url", "category"}.issubset(course_cols)
    assert next(c["nullable"] for c in inspect(engine).get_columns("courses") if c["name"] == "duration_hours")
    assert "ix_courses_active_category" in {x["name"] for x in inspect(engine).get_indexes("courses")}
    engine.dispose()
    # Downgrade through course media and CMS revisions; all auth, course,
    # registration and staff tables must survive.
    p_down = subprocess.run(
        [sys.executable, "-m", "alembic", "downgrade", "20261111_02"],
        env=env, check=False, capture_output=True, text=True, timeout=30,
    )
    assert p_down.returncode == 0, p_down.stdout + p_down.stderr
    engine = create_engine(url)
    names = set(inspect(engine).get_table_names())
    assert "cms_content" not in names
    assert "cms_content_revisions" not in names
    assert {"auth_users", "auth_sessions", "courses", "course_sessions",
            "course_registrations", "staff_access"}.issubset(names)
    engine.dispose()
