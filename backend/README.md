# Manshoor Plus Backend — Auth, Courses and CMS (v0.6.0)

FastAPI is **private**, called only from the Nuxt server (Nitro/BFF). Do **not** expose its address or JWT secret to the browser bundle.

## API contract

- `POST /auth/register` — JSON `{full_name,email,password}` → `{user,access_token,refresh_token,token_type:"bearer",expires_in:900}`
- `POST /auth/login` — JSON `{email,password}` → same token response
- `GET /auth/me` — header `Authorization: Bearer <access_token>` → user
- `POST /auth/refresh` — header `X-Refresh-Token: Bearer <refresh_token>` → rotated access **and** refresh tokens
- `POST /auth/logout` — header `X-Refresh-Token: Bearer <refresh_token>` → 204, revokes active session (and existing access tokens)
- `GET /health` → `{"status":"ok"}`

**Access lifetime:** exactly 15 min. **Refresh lifetime:** maximum `SESSION_LIFETIME_DAYS` (7 by default), from initial login — not extended indefinitely by rotation. Each refresh token is **single use**; only SHA-256 digest of the active refresh JWT is in the existing `auth_sessions.token_hash` column. `auth_users`, `auth_sessions` and `auth_login_attempts` remain unchanged. All tokens are HS256 JWTs with `sub`, `sid`, `jti`, `iss`, `aud`, `iat`, `nbf`, `exp`, `typ` claims.

## Windows development

This repository contains **only the FastAPI backend** (no Nuxt frontend).

In **Windows CMD**, from the repository root:

```bat
py -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -r requirements-dev.txt
if not exist .env copy .env.example .env
rem Add a strong unique JWT_SECRET_KEY to .env (see SETUP-WINDOWS-CMD-FA.md)
python -m alembic upgrade head
python -m pytest -q
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

For the full Persian setup instructions, including JWT key setup and how to share the repository with a teammate, see `SETUP-WINDOWS-CMD-FA.md`.


`JWT_SECRET_KEY` must be **unique, secret and persistent**. If absent in development, a random temporary key is generated at server start (restarting requires re-login). Production refuses to start without a >=32-character secret and PostgreSQL. Keep `.env` out of Git. For production set `ENVIRONMENT=production` and a secret from a secure secret store, plus HTTPS and Nuxt `NUXT_AUTH_COOKIE_SECURE=true`.

## Manual Swagger check

1. Register/login. Copy both token fields from the JSON response.
2. Use Swagger **Authorize** (Bearer access JWT) to call `/auth/me`.
3. For `/auth/refresh`, click `Try it out` and enter the *full* `Bearer <refresh JWT>` string in the `X-Refresh-Token` field.
4. Use newly returned refresh JWT for next refresh; reuse of previous refresh JWT is denied.
5. Logout using the latest refresh JWT, then confirm `/auth/me` returns 401 even for the last issued access JWT.

Do not paste real JWTs into screenshots/logs or send them in chat.

## Compatibility and deployment

This is a **breaking authentication protocol** change relative to v0.1: opaque `manshoor_session` cookies no longer authenticate; existing users must sign in again. No user records are deleted; no schema migration is needed. Old sessions are left to expire. Back up the database/config before deploy; deploy backend and Nuxt together, verify, and revert code as needed. If rolling back while already-issued JWT sessions exist, users must sign in again.

When deploying more than one Nuxt instance, implement a **shared/distributed refresh lock** or another coordination strategy across workers so simultaneous refreshes don't conflict; current in-process deduplication protects only requests within one Nitro worker. Production requires IP-based rate limits, monitoring, TLS, central secrets management and security review (CSRF/origin/SSRF, cookie domains, proxy host handling). Never use SQLite in production.

## API documentation and Postman

- [API reference — Persian (v0.5.0)](docs/API-FA.md)
- [CMS API — Persian (v1)](docs/CMS-API-FA.md)
- [CMS Postman collection](postman/ManshoorPlus-CMS.postman_collection.json)
- [Postman collection — all six auth endpoints](postman/ManshoorPlus-Auth.postman_collection.json)
- [CMS Postman collection — public and admin APIs](postman/ManshoorPlus-CMS.postman_collection.json)
- [Postman local environment — empty template](postman/ManshoorPlus-Local.postman_environment.json)

Import both Postman JSON files, choose the local environment, and set a **unique test email** and **strong test password** locally. Run Health → Register → Login → Me → Refresh → Logout. After successful Register/Login/Refresh calls, Postman scripts update the selected environment's JWT values; successful Logout clears them. Never commit or export a populated environment with tokens/passwords.

- [Article response contract — Persian](docs/ARTICLES-API-FA.md)
- [Articles Postman collection](postman/ManshoorPlus-Articles.postman_collection.json)
