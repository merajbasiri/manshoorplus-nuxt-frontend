# Catalog filtering UI — product completion phase

## Goal
Expose the existing read-only course and article API filters without changing the backend, schema or production Nginx configuration. Keep the homepage course section compact (four items, immediate category selection). Full pages use an explicit Apply action to avoid a network request on every keystroke.

## API contract
| Resource | Facets endpoint | List endpoint | UI filters |
|---|---|---|---|
| Courses | /api/catalog/courses/filters | /api/catalog/courses | category, search, level, mode, city, sort |
| Articles | /api/catalog/articles/filters | /api/catalog/articles | category, search, tag, featured, sort |

The BFF forwards these to the existing FastAPI v2 courses and v1 articles routes. The Persian locale remains fixed for articles. Options use real category names and facet values returned by the backend. Course mode/city options describe open sessions with available capacity; when absent the corresponding control is disabled. Article featured is tri-state: all, true, false. Sort values match the existing API contract.

## State model
- `draft = reactive(createCatalogFilters())` holds editable form inputs.
- `applied = ref(applyCatalogFilters(draft))` holds a copy of the selected filters and the page number.
- Applying replaces both values in a single assignment and resets page to 1.
- `computed(() => buildCatalogQuery(...))` derives the request from applied state only.
- Nuxt `useFetch` watches that query; typing in the full-page form does not change it.
- Reset restores all defaults and applies them. Pagination changes only the applied page.
- The homepage watches the category immediately to preserve its previous behavior.

## Files
- frontend/shared/catalog-filters.mjs and .d.mts: shared pure helpers and declarations.
- frontend/app/composables/useCatalog.ts: extended facet types.
- frontend/app/components/main/Courses.vue and frontend/app/pages/blog/index.vue: responsive RTL controls, reset, result count, pending/error/empty states, pagination recovery.
- frontend/tests/catalog-filters.test.mjs: five regression tests for default values, course/article query isolation, featured=false, facet options and snapshot/reset behavior.
- .github/workflows/vps-smoke.yml: gateway query-contract checks and SSR presence of filter buttons in disposable containers.

## Verification
Five targeted Node.js tests passed locally (Node v22.16.0); the tested helper, BFF and test file hashes match the GitHub blobs. CI uses Node 24 and must additionally pass typecheck, production build and Docker smoke tests. Full browser interactions, mobile layout, accessibility and production verification remain open. No UI screenshots or production behavior are claimed as verified.

Local command: from frontend, run `node --test tests/catalog-filters.test.mjs`.

## Release boundary
All changes are on feat/product-completion, PR #7. Do not merge or deploy before CI and browser acceptance. No database migration or backend changes are necessary for this phase. The final README will summarize verified features when the roadmap is complete.
