# Authentication hardening and session management

## Existing architecture
Browser -> Nuxt Nitro BFF -> private FastAPI -> PostgreSQL auth_users / auth_sessions. JWT access tokens last 15 minutes; the refresh session defaults to seven days. The browser receives HttpOnly cookies (Secure and __Host- prefixed in production); JavaScript receives user data only. Password hashing remains Argon2. Backend refresh rotation, token validation and owner-scoped session deletion already exist. No authentication schema or Backend code changed in this phase.

## Bugs and changes
- A transient refresh error used to clear both cookies. The BFF now clears on HTTP 401, preserves cookies on network/server errors and 409/429; the UI distinguishes unavailable auth from unauthenticated. A refresh whose response is lost after rotation can still require reauthentication.
- Mutations require matching scheme and host Origin and reject cross-site fetch metadata. Login/register accept JSON only, limit raw body to 8192 bytes and allowlist exact fields. Existing Nginx must overwrite forwarding headers and direct upstream access must remain private.
- Login now accepts the backend's 1–128 character password contract; signup retains the existing 8–128 requirement, with a matching password confirmation that is not sent upstream.
- Redirects are restricted to local non-auth paths, including encoded path checks. Failed logout transport does not silently report successful logout or discard local state.
- Account session list, revoke another session, and logout-all are connected to the existing Backend endpoints. No device metadata is invented. Revocation and logout-all require explicit confirmation in the UI. JWTs remain server-only.

## API mappings
GET /api/auth/sessions -> GET /auth/sessions
DELETE /api/auth/sessions/:id -> DELETE /auth/sessions/:id
POST /api/auth/logout-all -> POST /auth/logout-all
Existing login/register/me/refresh/logout paths are retained.

The new session endpoints/UI default off via NUXT_PUBLIC_AUTH_SESSIONS_ENABLED; local Compose passes AUTH_SESSIONS_ENABLED. Existing authentication remains enabled. Production's current Nginx allowlist blocks new DELETE/POST routes. Review exact method-scoped HTTPS locations for the three paths, with no-store, rate limits and trusted forwarded headers; do not broaden the general /api namespace. Verify actual deployed Backend supports these endpoints before enabling.

## Verification
Four new pure-helper regression tests exercise origin, redirect, refresh error classification and session UUID validation. First full QA run 49271999511 passed. Docker integration on disposable PostgreSQL exercises actual BFF login and register, secure HttpOnly cookie attributes, no token exposure in response, unauthorized/cross-origin requests, two sessions, revoke, refresh and logout-all. Check final CI before release. Browser, real HTTPS, multi-tab refresh races, and Production acceptance remain open.

## Remaining security and product gates
Email verification, password recovery, SMS OTP and MFA are not implemented. Do not issue fake reset links or treat unverified email addresses as proof of ownership. Choose a verified transactional email delivery service and implement expiring single-use hashed reset tokens, enumeration-resistant responses, rate limits and session revocation when resetting passwords. Authenticated password change can be scoped separately. Review existing registration password policy and brute-force controls before release. Multi-worker refresh coordination and simultaneous logout/refresh require further testing; current in-flight deduplication is per Nitro worker. No live config, credentials, data or services changed.

The final README will summarize tested features. Do not merge or deploy before CI, browser acceptance and coordinated release review.
