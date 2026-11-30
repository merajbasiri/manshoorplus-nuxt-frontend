# Security & handoff checklist

- This repository is prepared for **private sharing**, not production deployment.
- Keep `.env`, real JWTs, DB dumps, API keys, passwords, PEM keys and `.venv` outside version control.
- The previously shared development JWT secret must be rotated; **never reuse it for production**.
- Give collaborators only the minimum required GitHub permissions; use Pull Requests and protected `main` for review.
- Back up the database before applying future schema migrations.
- Access JWT lifetime is 15 minutes; refresh JWT rotation is implemented. Test frontend integration and concurrent refreshes before production.
- Production requires Postgres, HTTPS, Nuxt secure HttpOnly cookies, rate limiting, request logging and CSRF/origin review.
- Run dependency and code security scans before deploy; do not deploy this demo setup directly.
