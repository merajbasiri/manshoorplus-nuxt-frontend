"""Add course catalogue, lead intake and staff access; never modify auth tables.

Revision ID: 20261111_02
Revises: 20261029_01
"""
from alembic import op
import sqlalchemy as sa

revision = "20261111_02"
down_revision = "20261029_01"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("courses",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("slug", sa.String(140), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("summary", sa.String(600), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("level", sa.String(20), nullable=False),
        sa.Column("duration_hours", sa.Integer(), nullable=False),
        sa.Column("syllabus", sa.JSON(), nullable=False),
        sa.Column("prerequisites", sa.JSON(), nullable=False),
        sa.Column("instructors", sa.JSON(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False))
    op.create_index("ix_courses_slug", "courses", ["slug"], unique=True)

    op.create_table("course_sessions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("course_id", sa.String(36), sa.ForeignKey("courses.id"), nullable=False),
        sa.Column("mode", sa.String(20), nullable=False),
        sa.Column("city", sa.String(100)),
        sa.Column("venue", sa.String(200)),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("schedule", sa.String(250), nullable=False),
        sa.Column("price", sa.Integer(), nullable=False),
        sa.Column("capacity", sa.Integer(), nullable=False),
        sa.Column("remaining_capacity", sa.Integer(), nullable=False),
        sa.Column("registration_open", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False))
    op.create_index("ix_course_sessions_course_id", "course_sessions", ["course_id"])

    op.create_table("staff_access",
        sa.Column("user_id", sa.String(36), sa.ForeignKey("auth_users.id"), primary_key=True),
        sa.Column("role", sa.String(12), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False))

    op.create_table("course_registrations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("course_id", sa.String(36), sa.ForeignKey("courses.id"), nullable=False),
        sa.Column("session_id", sa.String(36), sa.ForeignKey("course_sessions.id")),
        sa.Column("full_name", sa.String(100), nullable=False),
        sa.Column("phone", sa.String(11), nullable=False),
        sa.Column("preferred_mode", sa.String(20), nullable=False),
        sa.Column("city", sa.String(100)),
        sa.Column("message", sa.String(1500)),
        sa.Column("consent", sa.Boolean(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("assigned_to", sa.String(36), sa.ForeignKey("staff_access.user_id")),
        sa.Column("next_follow_up_at", sa.DateTime()),
        sa.Column("utm_source", sa.String(120)),
        sa.Column("utm_medium", sa.String(120)),
        sa.Column("utm_campaign", sa.String(120)),
        sa.Column("idempotency_hash", sa.String(64), unique=True),
        sa.Column("request_hash", sa.String(64)),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("deleted_at", sa.DateTime()))
    op.create_index("ix_course_registrations_course_id", "course_registrations", ["course_id"])
    op.create_index("ix_course_registrations_phone_course_created", "course_registrations",
                    ["phone", "course_id", "created_at"])

    op.create_table("registration_notes",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("registration_id", sa.String(36), sa.ForeignKey("course_registrations.id"), nullable=False),
        sa.Column("staff_user_id", sa.String(36), sa.ForeignKey("staff_access.user_id"), nullable=False),
        sa.Column("note", sa.String(2000), nullable=False),
        sa.Column("call_result", sa.String(20)),
        sa.Column("next_follow_up_at", sa.DateTime()),
        sa.Column("created_at", sa.DateTime(), nullable=False))
    op.create_index("ix_registration_notes_registration_id", "registration_notes", ["registration_id"])

    op.create_table("registration_history",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("registration_id", sa.String(36), sa.ForeignKey("course_registrations.id"), nullable=False),
        sa.Column("staff_user_id", sa.String(36), sa.ForeignKey("staff_access.user_id")),
        sa.Column("from_status", sa.String(20)),
        sa.Column("to_status", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False))
    op.create_index("ix_registration_history_registration_id", "registration_history", ["registration_id"])

    op.create_table("registration_payments",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("registration_id", sa.String(36), sa.ForeignKey("course_registrations.id"), nullable=False, unique=True),
        sa.Column("session_id", sa.String(36), sa.ForeignKey("course_sessions.id")),
        sa.Column("amount", sa.Integer(), nullable=False),
        sa.Column("payment_method", sa.String(40), nullable=False),
        sa.Column("staff_user_id", sa.String(36), sa.ForeignKey("staff_access.user_id"), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False))

    op.create_table("registration_attempts",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("phone_hash", sa.String(64), nullable=False),
        sa.Column("ip_hash", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False))
    op.create_index("ix_registration_attempts_phone_hash", "registration_attempts", ["phone_hash"])
    op.create_index("ix_registration_attempts_ip_hash", "registration_attempts", ["ip_hash"])

    op.create_table("registration_audit",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("staff_user_id", sa.String(36), sa.ForeignKey("staff_access.user_id"), nullable=False),
        sa.Column("registration_id", sa.String(36), sa.ForeignKey("course_registrations.id")),
        sa.Column("action", sa.String(50), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False))


def downgrade():
    # DANGEROUS: removes ONLY newly introduced course/lead data; take a snapshot first.
    op.drop_table("registration_audit")
    op.drop_index("ix_registration_attempts_ip_hash", table_name="registration_attempts")
    op.drop_index("ix_registration_attempts_phone_hash", table_name="registration_attempts")
    op.drop_table("registration_attempts")
    op.drop_table("registration_payments")
    op.drop_index("ix_registration_history_registration_id", table_name="registration_history")
    op.drop_table("registration_history")
    op.drop_index("ix_registration_notes_registration_id", table_name="registration_notes")
    op.drop_table("registration_notes")
    op.drop_index("ix_course_registrations_phone_course_created", table_name="course_registrations")
    op.drop_index("ix_course_registrations_course_id", table_name="course_registrations")
    op.drop_table("course_registrations")
    op.drop_table("staff_access")
    op.drop_index("ix_course_sessions_course_id", table_name="course_sessions")
    op.drop_table("course_sessions")
    op.drop_index("ix_courses_slug", table_name="courses")
    op.drop_table("courses")
