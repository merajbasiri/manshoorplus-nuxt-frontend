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
        "registration_audit", "cms_content", "cms_content_revisions", "contact_messages", "alembic_version",
    }.issubset(names)
    with engine.connect() as conn:
        assert conn.execute(text("SELECT version_num FROM alembic_version")).scalar() == "20261214_06"
    course_cols = {col["name"] for col in inspect(engine).get_columns("courses")}
    assert {"image_url", "category"}.issubset(course_cols)
    assert next(c["nullable"] for c in inspect(engine).get_columns("courses") if c["name"] == "duration_hours")
    assert "ix_courses_active_category" in {x["name"] for x in inspect(engine).get_indexes("courses")}
    contact_columns = {c["name"] for c in inspect(engine).get_columns("contact_messages")}
    assert {"id", "phone", "subject", "message", "idempotency_hash", "request_hash", "created_at"}.issubset(contact_columns)
    assert {"ix_contact_phone_created", "ix_contact_created"}.issubset({i["name"] for i in inspect(engine).get_indexes("contact_messages")})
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
    assert "contact_messages" not in names
    assert "cms_content" not in names
    assert "cms_content_revisions" not in names
    assert {"auth_users", "auth_sessions", "courses", "course_sessions",
            "course_registrations", "staff_access"}.issubset(names)
    engine.dispose()

def test_contact_migration_preserves_existing_auth_record(tmp_path):
    url = f"sqlite:///{(tmp_path / 'contact-upgrade.db').as_posix()}"
    env = {**os.environ, "DATABASE_URL": url, "ENVIRONMENT": "test"}
    def migrate(target):
        result = subprocess.run([sys.executable, "-m", "alembic", "upgrade", target],
                                env=env, capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, result.stdout + result.stderr
    migrate("20261123_05")
    engine = create_engine(url)
    with engine.begin() as conn:
        conn.execute(text("INSERT INTO auth_users (id, full_name, email, password_hash, created_at) VALUES (:id, :name, :email, :password, :created)"),
                     {"id":"migration-test", "name":"Test", "email":"migration@example.test", "password":"test-only", "created":"2026-01-01 00:00:00"})
    migrate("head")
    with engine.connect() as conn:
        assert conn.execute(text("SELECT full_name FROM auth_users WHERE id='migration-test'")).scalar() == "Test"
        assert conn.execute(text("SELECT COUNT(*) FROM contact_messages")).scalar() == 0
    engine.dispose()
