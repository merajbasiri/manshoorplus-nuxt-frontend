# Public page reliability — product completion phase

This note records the fixes for the public page audit on the product-completion branch. The frontend baseline is commit `535d10d4cb02`. No production rollout or database migration is part of this phase.

## 1. Route collision and reserved slugs

Nuxt's `/courses/[slug]` page requests `/api/catalog/courses/<slug>`. The Nitro proxy maps this to FastAPI's `/api/v2/courses/<slug>`. FastAPI already defines the static `/api/v2/courses/catalog` endpoint before the dynamic detail endpoint. The catalog response contains a collection, not an individual course.

Before: `/courses/catalog` could treat the collection object as a detail record and render an incomplete page with HTTP 200.

After: the frontend's resource-aware slug guard rejects this reserved course route with HTTP 404. The public catalog API itself remains available, and article slugs are not unnecessarily restricted.

## 2. Validate the response contract at runtime

TypeScript's `useFetch<DetailResponse<T>>` describes the expected shape, but it does not validate JSON at runtime. Both detail pages now require a nonempty string ID, a nonempty title, and the requested slug before rendering. An unexpected successful upstream response is handled as HTTP 503 rather than presenting a blank detail page. Existing HTTP 404 and 429 mappings remain unchanged. SEO metadata also excludes the reserved course catalog path.

## 3. Blog pagination recovery

Previously the navigation controls were only visible when the latest result had more than one page. If the count shrank while a visitor was on a later page, the Previous button disappeared. The controls now remain available whenever the current page is greater than one. While a request is pending, the navigation buttons are disabled to avoid repeated rapid page changes.

## 4. Tests

- `cd frontend && node --test tests/seo.test.mjs`: 8/8 passed in an isolated local check using the exact Git blobs (SEO helper, image helper, test file).
- Two regression tests were added for reserved slugs and invalid detail records.
- The disposable Docker smoke workflow now checks five public pages for HTTP 200, five invalid/reserved detail paths for HTTP 404, and confirms that the collection API still returns a course array. These checks are new; verify the final workflow result in GitHub Actions before release.
- Browser navigation, pagination after a changing result count, hydration, responsive layouts, and actual production HTTP behavior still require acceptance testing. No full-browser test is claimed here.

## 5. Release boundary

Only the product-completion branch is changed. Review PR #7, check the final commit's CI, and verify browser behavior before promoting a frontend release. Do not overwrite the live Nginx configuration, deploy the backend, or run database migrations for these fixes. Update the main README after the product-completion roadmap is complete.
