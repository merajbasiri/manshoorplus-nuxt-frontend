# Production reconciliation and staged CI/CD

This draft builds on the deployed frontend SEO release 535d10d. It is not a replacement for the current VPS configuration. The actual live Compose, Nginx, sitemap, backup and systemd files must be captured and reviewed before merging production templates. Never commit .env, database dumps, private TLS/SSH keys, credentials, or full resolved Compose config.

## Stage 1: configuration reconciliation
Record the actual live configuration (review/redact before sharing), preserving environment references and file ownership. Compare to the repository. Put verified production-specific files under deploy/production/config, separate from disposable CI/preview configuration. Never overwrite the active project from the old full-stack offline archive.

## Stage 2: frontend release promotion
Existing CI builds tested artifacts. The root-operated deploy-frontend.sh accepts a trusted extracted artifact and full commit SHA. It verifies checksums, exact archive image config digest, Linux amd64 and non-root runtime user, acquires a server-side lock, runs a baseline acceptance audit, tags the running image for rollback, replaces only frontend and reloads Nginx. A failed post-deployment check triggers rollback and rechecks the baseline. No migrations or DB/backend recreation. Run from a root-owned tools directory, not from an untrusted release directory. Keep rollback image tags and release logs. A process killed with SIGKILL or host power loss requires manual recovery. A short frontend interruption is possible.

## Stage 3: gated remote CD (not installed yet)
Use a dedicated deployment identity, not the existing root SSH key, not the Docker group and not a general shell. Prefer a GitHub-hosted runner with pinned VPS host key, a protected production environment (verify plan support), a workflow-dispatch promotion of an artifact from a successful trusted-branch CI run, and a narrow server-side entrypoint. Verify connectivity before enabling; retain the offline transfer method if GitHub runners cannot reach the VPS. Install only reviewed root-owned code. No long-lived general-purpose root runner on production. Do not configure production secrets or activate CD before the live configuration reconciliation and rollback rehearsal. The actual permission/transport setup is a separate step.

## Backend and DB
Do not use the frontend deploy script for backend. Verify contract compatibility with the deployed backend, back up and restore-test before migrations, require separate reviewed migration plans, and never assume image rollback reverses a database migration. Retain PostgreSQL data volume and existing secret files. The initial automation covers frontend releases only.
