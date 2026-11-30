"""Vercel Python runtime entrypoint for the existing FastAPI application.

Vercel discovers the ASGI variable named `app` in this root module.
The actual routes, authentication and database dependencies remain in app.main.
"""

from app.main import app

__all__ = ["app"]
