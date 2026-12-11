# ParsPack VPS deployment (Ubuntu 24.04, 2 vCPU / 4 GB)

Initial IP-only preview is intentionally read-only. Do not send passwords over HTTP. Public TLS and login are a separate cutover step. Keep Vercel and Neon running until data validation and rollback are complete.

## Server prerequisites
Use SSH with a trusted host fingerprint and a private key. Do not share server passwords, DB URLs or JWT secrets in chat or Git. Inspect existing ports/services/storage before changing anything. Install Docker Engine and Compose plugin from Docker's Ubuntu repository. Make sure the server can reach GitHub, Docker Hub, npm and PyPI. Use a read-only GitHub deploy key to clone this private repo.

## Initial isolated preview
Run in the repo root, after reviewing the VPS PR and QA results:
```sh
sh deploy/init-env.sh
docker compose config --quiet
docker compose build backend frontend
docker compose up -d --wait db
docker compose run --rm backend alembic upgrade head
docker compose up -d --wait --wait-timeout 180
curl -fsS http://127.0.0.1/api/catalog/courses
```
This creates an EMPTY local database and migrates its schema; it does not transfer Neon data. The default HTTP bind is loopback only. To publish a read-only IP preview, change HTTP_BIND to 0.0.0.0 in the root .env, then run docker compose up -d nginx. Ensure host/provider firewalls allow only intended SSH/HTTP traffic; Docker-published ports can bypass UFW filtering. DB, frontend and backend ports are not published. Do not enable HTTP auth. Keep noindex until launch. Docker volume uses the PostgreSQL 18 parent mount path; never use compose down -v on this server.

## Data migration
Verify the actual current Vercel deployment's Neon project/branch/database; do not assume default staging. Source staging project reports PostgreSQL 18. Use a matching pg_dump 18 or newer. Take an encrypted offline backup before cutover, use direct Neon connection (not pooled) with SSL, prompt for password, never put password in shell command or chat. Dump in custom format with --no-owner --no-acl, transfer securely, verify checksum, restore as manshoorplus_auth_app into an EMPTY dedicated destination DB, then verify table row counts and Alembic revision. Do not run blank-schema migrations first on the restore target. For a rehearsal use separate database/volume; preserve the first preview volume. Source must stop accepting writes for final dump and cutover (schedule with stakeholders). Never overwrite a nonempty target or drop a source database. Existing password hashes migrate with rows; a fresh JWT secret invalidates previous sessions, preserve existing JWT only if secure and appropriate. Confirm current Vercel env before migration. Production domain HTTPS, backups, restore drill and end-to-end auth must pass before switching DNS or retiring old services.

## Operations
Keep .env mode 600. Configure off-site encrypted DB backups, resource/disk alerts, SSH key authentication and provider firewall. Use one backend worker initially. Resource limits are estimates; build separately on 4GB VPS or CI and monitor memory. Separate source code from persistent data. No production deploy/migration is performed by this commit.
