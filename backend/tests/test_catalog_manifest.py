"""Integrity of the client-confirmed course catalog manifest."""
import json
from pathlib import Path


def test_23_courses_no_invented_data():
    manifest = json.loads(
        (Path(__file__).resolve().parent.parent / "fixtures" / "manshoor_course_catalog.json").read_text(encoding="utf-8")
    )
    courses = manifest["courses"]
    assert manifest["course_count"] == len(courses) == 23
    assert len({c["slug"] for c in courses}) == 23
    assert {"beginner", "advanced"} == {c["level"] for c in courses}
    assert any(c["slug"] == "ai-fundamentals" for c in courses)
    for c in courses:
        assert c["title"] and c["category"]
        assert c["duration_hours"] is None and c["image_url"] is None
        assert not c["summary"] and not c["description"]
        assert c["syllabus"] == [] and c["instructors"] == []
