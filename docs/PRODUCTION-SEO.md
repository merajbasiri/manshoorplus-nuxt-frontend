# Production SEO follow-up

Base: VPS release b529dd5. No schema migration, data deletion, API contract changes or live deploy.

- Canonical URLs omit query parameters and trailing slash; canonical origin is the established public domain.
- Keep the existing Nuxt global noindex response header. The deployed Nginx main-domain allowlist overrides it for public URLs, and preview retains it. Do not copy the repository's original preview-only configuration over the live gateway.
- The six approved staging paths receive HTML noindex in addition to the existing production Nginx noindex and sitemap exclusions. They remain in the database and catalog pending a separate publication review.
- Missing detail records return 404; upstream failures return 503 (or 429). Error pages are noindex.
- Metadata uses existing titles, excerpts, descriptions and validated images. Course and article JSON-LD omit unverified offers, instructors and other claims. No Course JSON-LD if real description is absent.
- Do not redirect old URLs without a verified equivalent. Search Console exports (Crawled, noindex, 404) are required to map individual URLs.
- Production deploy: preserve compose.yaml, compose.override.yaml, .env, PostgreSQL volume, active database, Nginx configs and server timers. Use a versioned frontend image only, after CI and smoke tests, with rollback image retained. Do not overwrite the live files with an offline bundle.
- Acceptance: existing public routes HTTP 200, canonical self, description, OG metadata; six demo routes noindex; nonexistent detail URLs HTTP 404; preview noindex; auth private; sitemap 28 URLs at current catalog count.
