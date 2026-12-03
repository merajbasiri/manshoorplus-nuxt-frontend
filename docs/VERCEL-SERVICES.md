# Vercel Services — single-project staging

The root vercel.json defines two services, Nuxt (public) and FastAPI (internal).
Select **Services** as the application preset and repository root `./`.
Do not add a public /api rewrite to FastAPI: the Nuxt Nitro routes handle authentication, cookies, CSRF and catalog proxying. The existing Nuxt server runtime config already reads NUXT_AUTH_API_BASE. Vercel injects that variable using a service binding at runtime; do not set it manually for a Services deployment. The default upstream is now empty so a missing binding cannot silently access the old staging database.

## Environment variables (new staging project only)
- ENVIRONMENT=production (enable FastAPI's production configuration guard)
- DATABASE_URL: a PostgreSQL connection string for an isolated staging database with the existing schema, preferably a dedicated Neon branch. Never use a production DB for preview testing.
- JWT_SECRET_KEY: new persistent random secret, at least 32 characters. Generate locally with Python: `python -c "import secrets; print(secrets.token_urlsafe(48))"` and enter directly into Vercel.
- NUXT_AUTH_COOKIE_SECURE=true
- JWT_ISSUER and JWT_AUDIENCE are optional, defaults match the existing app. No provider API key is required for the existing extractive chatbot.

Do not commit credentials. Ensure the intended staging DB already has the required Alembic schema; back up and review before any migration. No migration runs in this change.

## Verification
1. Wait for both service builds to be Ready. Services is beta; configuration and local CI do not prove the Vercel runtime works.
2. Open the assigned .vercel.app URL. Check homepage, /courses, /blog and their details; call GET /api/catalog/courses and /api/catalog/articles. Expect valid data from the intended staging database, not the former fallback upstream.
3. Check auth register/login/me/logout and refresh, verifying Secure/HttpOnly cookies and no raw tokens in browser responses. Use only a test account. Verify a direct backend-only /health or /docs request is not routed to FastAPI publicly.
4. Test chatbot and cross-origin rejection. Existing course registration and contact form remain unfinished. Review remaining dependency findings and multi-instance auth refresh before production.
5. Keep original backend staging deployment and custom domain untouched. If Services fails, use two independent Vercel projects from the same repo, rooted in frontend and backend, explicitly setting the standalone frontend's NUXT_AUTH_API_BASE to the intended backend origin. The existing frontend/vercel.json remains available for that fallback.
