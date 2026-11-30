"""Ensure the Vercel entrypoint references the actual API without forking routes."""

from app.main import app as fastapi_app
from index import app as vercel_app


def test_vercel_entrypoint_exports_existing_fastapi_app():
    assert vercel_app is fastapi_app
