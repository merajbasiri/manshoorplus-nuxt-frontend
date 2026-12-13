# Course registration — lead intake (product completion)

## Scope
A public visitor can request enrollment in an active course, optionally select an available session, consent to contact, and receive the registration UUID. This is lead intake, not confirmed enrollment, a seat reservation, payment, or phone verification. The existing FastAPI v1 registration contract and schema are unchanged. No production writes or deployments were performed.

## Request path
Browser -> HTTPS Nginx (activation pending) -> Nitro POST /api/registrations -> private FastAPI POST /api/v1/registrations -> PostgreSQL course_registrations and registration_history. The form uses the sessions already returned by course detail v2. A session is optional; when selected its mode and city are used. The existing backend rechecks course/session eligibility; capacity is not decremented by lead intake.

## Validation and retry
- Shared normalization accepts Persian/Arabic digits, validates the 09 mobile contract, UUIDs, allowed modes, required consent, text lengths, and an exact field allowlist.
- The Nitro endpoint rejects cross-origin requests, unsupported content types, oversized requests, invalid idempotency keys and untrusted upstream configuration. Only the registration ID and status are returned; no response caching.
- Each normalized form payload receives a browser-generated UUID idempotency key. Identical retries in the same mounted form reuse the key; a changed payload receives a new key. The key is not persisted across reloads. Existing backend duplicate checks provide additional protection. This is not a guarantee of exactly-once behavior for all concurrent requests.
- The backend stores the lead and its initial history in a single transaction. No personal data is intentionally sent to browser storage or logs by the new form. Staff intake and data retention need operational review.

## Activation gate
Default off in Nuxt runtime config. Both form and API are gated by NUXT_PUBLIC_COURSE_REGISTRATION_ENABLED. Test Compose accepts COURSE_REGISTRATION_ENABLED=true for isolated CI; never enable on the live server until the release gates below are met. Preserve the existing IP-only preview's prohibition of write requests.

The production HTTPS Nginx configuration captured in PR #6 restricts writes. A reviewed change to the actual live config is needed: add a dedicated per-client registration rate-limit zone at HTTP context, and an exact location = /api/registrations in the manshoorplus.com HTTPS server. Permit POST only, limit request body to 12k, proxy to frontend:3000, overwrite Host/X-Forwarded-Host/X-Forwarded-Proto/X-Forwarded-For as in existing trusted config; retain noindex, no-store behavior and normal security headers. Do not expose FastAPI or open the general /api namespace. Verify actual config and use nginx -t before reload. This is a proposed activation configuration, not an installed change.

**Release blocker:** current FastAPI non-Vercel registration rate limiting hashes request.client.host. Behind Nitro this is normally the frontend container address, so the existing 30/hour IP bucket can be shared by all visitors. Keep the existing protection until a reviewed trusted-proxy-aware design or a suitable alternative is tested; never trust arbitrary client forwarding headers. Also review simultaneous duplicate requests, spam protection (OTP currently returns 501), staff access and ability to process real leads, consent/privacy text and retention. Do not enable public intake until these are resolved/accepted. No online payment is included.

## Tests
- Four targeted Node tests passed locally on Node 22.16.0 with exact Git blob hashes: normalization, invalid fields/consent, origin, receipt/flag/key.
- Docker smoke workflow enables the feature on disposable containers, seeds a synthetic course/session, verifies SSR form, rejects public HTTP preview writes and exercises Nitro to FastAPI to PostgreSQL via container loopback. Checks invalid inputs, same-key retry, duplicate request, session mode mismatch, one lead and history row, normalized phone, unchanged capacity and no-store.
- New CI, browser form interaction, HTTPS production gateway, rate limiting, concurrency and staff workflow remain release gates. Verify final GitHub Actions results.

## Rollout
Review PR #7. Verify CI, browser acceptance and the blockers above. Stage with an isolated database and HTTPS, verify end-to-end staff handling, back up live config/database, and explicitly approve activation. Keep flag off on rollback, restore reviewed Nginx config if changed and verify production health. No schema migration is required by these changes. The final README will summarize verified features.
