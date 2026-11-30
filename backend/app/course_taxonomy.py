"""Shared course taxonomy display metadata; no invented category IDs."""
import re
import unicodedata


def course_category(value: str | None) -> dict | None:
    if not isinstance(value, str) or not value.strip():
        return None
    name = value.strip()
    normalized = unicodedata.normalize("NFKC", name).lower()
    slug = re.sub(r"[^\w]+", "-", normalized, flags=re.UNICODE).strip("-_")[:160]
    return {"id": None, "name": name, "slug": slug}
