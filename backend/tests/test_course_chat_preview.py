"""Staging-only chatbot preview must be secure and never leak to main domain."""
from fastapi.testclient import TestClient
from app.main import app


def test_staging_chatbot_preview_is_readable_and_noncached():
    with TestClient(app) as client:
        r = client.get("/preview/chatbot")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert "no-store" in r.headers["cache-control"]
    assert "noindex" in r.headers["x-robots-tag"]
    assert "frame-ancestors 'none'" in r.headers["content-security-policy"]
    assert "/api/v1/chatbot/ask" in r.text
    assert "منشور" in r.text
    assert "__NONCE__" not in r.text


def test_chatbot_preview_refuses_untrusted_hosts():
    with TestClient(app) as client:
        r = client.get("/preview/chatbot", headers={"host": "manshoorplus.com"})
    assert r.status_code == 404
