# Manshoor Plus — full-stack monorepo

Private source repository for the actual Nuxt frontend and FastAPI backend.

## Layout

- `frontend/`: Nuxt 4.7 / Vue 3 / Nitro server-side API proxy, UI, assets, npm lockfile, tests and Vercel config.
- `backend/`: FastAPI, SQLAlchemy, Alembic migrations, fixtures, Postman collections, Python tests and integration reference code.
- `.github/workflows/monorepo-qa.yml`: independent frontend, SQLite backend and isolated PostgreSQL test jobs.

Source provenance:
- Frontend: 74489cb509edcce83f406ab29f640117a908e577 from this repository; all original files except root workflow and redundant ZIP moved unchanged.
- Backend: 563eba6994bc68108b4d4b197409996d8a3af89b from merajbasiri/manshoorplus-fastapi-backend; all 89 non-ZIP files copied byte-for-byte. Backend history and original staging deployment remain in the original repository as rollback reference.
- Original backend workflows under backend/.github are preserved for reference, not automatically executed by GitHub from that subdirectory. Do not copy staging workflows to the root without reviewing their remote writes and permissions.

## Local development

Use two terminals. Frontend (Node 24):

```bash
cd frontend
npm ci
npm run dev
```

Backend (Python 3.12, isolated virtual environment):

```bash
cd backend
python -m venv .venv
# Activate the virtual environment for your OS.
python -m pip install -r requirements-dev.txt
# Configure a LOCAL SQLite database and a new development JWT secret in .env.
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

For local frontend-to-local-backend testing, set frontend/.env:
```dotenv
NUXT_AUTH_API_BASE=http://127.0.0.1:8000
NUXT_AUTH_COOKIE_SECURE=false
```

Never use a production DATABASE_URL for local migration or testing.

## Vercel — one repository, one Services project (staging)

See [Vercel Services staging guide](docs/VERCEL-SERVICES.md). Use repository root `./`, Services preset, and an isolated staging database. The internal binding supplies `NUXT_AUTH_API_BASE`; never configure that variable manually in Services mode. The alternative below remains available if Services beta is unsuitable.

## Fallback: separate Vercel projects

Both projects may use this Git repository but must have separate Root Directory settings and deployment environments.

1. Frontend project: Root Directory `frontend`, Nuxt framework, Node 24, `npm ci`, `npm run build`, default Nuxt output. For HTTPS staging set `NUXT_AUTH_API_BASE=https://manshoorplus-auth-staging.vercel.app` and `NUXT_AUTH_COOKIE_SECURE=true`.
2. Existing FastAPI staging deployment remains untouched until a reviewed migration of its Git source. If creating a new backend preview project from this repository, Root Directory `backend`, FastAPI framework, Python 3.12. Configure an isolated database and private JWT secret in Vercel; do not copy credentials into Git or attach the production database to an unreviewed deployment. Verify /health and API contracts before changing the frontend upstream.
3. No database migration or custom-domain change is performed by this repository reorganization. Retain the old backend repository and deployment until cutover and rollback have been tested.

The original frontend's DEPLOY-FA.md and backend handoff documents describe their pre-monorepo layouts; this root README supersedes their repository/root-directory instructions.

## Release gates

Run the root QA workflow; inspect remaining npm audit findings (previous frontend audit: 12 moderate, 1 low). Verify deployed routes, authentication/cookie refresh, mobile/desktop browser behavior and catalog proxy against the intended environment. Course registration and contact form remain incomplete; do not present this as a verified production release. The previous backend static security scan flagged urllib usage for review. Keep production credentials and all real .env files outside version control.
