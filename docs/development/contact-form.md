# Contact form — private inbox

## Scope
The old form did not call an API. ContactMethods included placeholder email/phone and a misleading chat link. This phase preserves the original form layout, removes unverified methods from the contact page, and stores messages separately from courses and public CMS. Confirm the footer phone and actual contact details with the owner before release. Email is optional; a valid Iranian mobile number and explicit consent are required.

## Architecture
Browser → Nitro POST /api/contact → private FastAPI POST /api/v1/contact → contact_messages. Public receipt contains only the UUID. The existing admin ACL protects GET /api/v1/admin/contact-messages, a paginated read-only inbox. No email delivery, public tracking lookup, chat service or staff-facing UI is implemented.

## Schema and migration
Revision 20261214_06 follows 20261123_05. The migration adds a separate contact_messages table, unique idempotency hash, and phone/time and creation-time indexes. No old table is modified. The backend accepts only affirmative consent; the current table does not separately record a consent version or field. Review consent evidence and retention requirements before activation. Downgrade refuses to drop a nonempty inbox; rollback application code while retaining the additive table when data exists. Back up the database and verify the actual installed revision before a controlled release.

## Validation and security
Browser and Nitro normalize digits and validate fields, and Pydantic independently validates input. Same-origin checks, request body limits, no-store, UUID idempotency keys and response minimization are enforced. The PostgreSQL advisory transaction lock serializes the small contact write path and rate checks. Three accepted messages per phone/hour and 60 globally/hour are conservative initial limits; a shared global quota may be exhausted, so trusted edge throttling and anti-spam controls are still required. Render all message text as escaped plain text in the future inbox UI.

## Testing
The first CI frontend job and PostgreSQL regression job passed. Backend coverage was 88.56%; 63 tests passed, two skipped, and one existing migration assertion failed because it expected the previous head. The assertion was updated to check the new revision and schema and an upgrade-preservation regression was added. Check the latest CI before release. Contact-specific PostgreSQL integration, concurrency/load, browser/mobile and HTTPS acceptance remain to be verified.

## Activation
NUXT_PUBLIC_CONTACT_FORM_ENABLED defaults false. Compose supports CONTACT_FORM_ENABLED. Do not enable until the new backend and migration are deployed in a controlled release, the exact HTTPS Nginx route and rate limits are reviewed, real contact details and privacy policy are approved, and administrators can process the messages. Preserve public HTTP preview write restrictions. No production config, data, or deployment was changed. The final project README will summarize verified features.
