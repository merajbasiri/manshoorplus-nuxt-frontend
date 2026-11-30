# Manshoor Plus: Course catalog, category filters and chatbot

## Confirmed source data
The manifest at fixtures/manshoor_course_catalog.json has exactly 23 requested course titles. No durations, prices, schedules, teachers or media have been invented. Old Staging demo rows remain untouched.

## Categories are stored in PostgreSQL
The existing courses.category VARCHAR(100) is the DB source of truth; no new taxonomy table is needed for this version. GET /api/v2/courses/filters reads distinct categories from ACTIVE course rows. Categories are returned with name, slug, id=null, label and value.

GET /api/v2/courses?category=all&per_page=100 shows all published course titles. No category parameter also means all. The UI-only data.all={value:all,label:تمامی دوره‌ها} is NOT persisted as a real category.

GET /api/v2/catalog returns all up to 100 current public courses plus their categories in one payload for navigation; for growth use the normal paginated course endpoint.

## Missing details
All 23 new titles are catalog entries with duration_hours=null, starting_price=null, next_start_date=null, image_url=null and no available sessions. Registration is not open unless the admin supplies actual sessions. Do not invent fees, start dates or instructors.

## Database
Alembic 20261123_05 changes courses.duration_hours from NOT NULL to nullable, preserving existing data. Apply this ONLY to the verified Neon Staging DB BEFORE deploying new app code. A downgrade requires real duration values; never backfill fake values.

## Chatbot
POST /api/v1/chatbot/ask with JSON question. Retrieval uses the verified public course catalog and returns answer, sources and mode. The default extractive fallback works without API keys and never invents course facts. Optional OpenAI Responses API RAG requires OPENAI_API_KEY, CHATBOT_MODEL and CHATBOT_LLM_ENABLED=1, plus WAF/shared rate limiting before public paid usage. Chat messages are not stored.

## Production safety
Backup Staging, test migration, merge code, verify Vercel success, seed only verified Staging, rerun live HTTP tests. Do not touch the separate Academy database or manshoorplus.com.


## Deployment API details

GET /api/v2/courses/catalog returns a finite combined response:
{
  "success": true,
  "data": {
    "all": {"value": "all", "label": "تمامی دوره‌ها"},
    "categories": [],
    "courses": []
  },
  "meta": {"total": 0, "truncated": false}
}

POST /api/v1/chatbot/ask is retrieval-grounded. A request:
{"question":"دوره پایتون مقدماتی دارید؟"}
returns data.answer, data.mode, data.sources and data.total_sources.
mode=extractive is the fully working no-key demonstration.
mode=rag_llm requires an OpenAI API secret, chosen model and explicit enablement in protected server environment. This implementation has no cross-instance request quota; DO NOT activate billable mode publicly without shared rate limits/WAF and budget controls. GET or POST chat history persistence is not implemented.

Use the Nuxt/Nitro bridge with server-side credentials, and do not expose the OpenAI key to a browser. New typed composables are in integrations/nuxt4/app/composables.

WARNING: the automatic backend router provides server-side API endpoints only; a standalone chat widget/front-end page is not included in this PR.

## Nuxt/Nitro BFF allowlist
The BFF at integrations/nuxt4/server/api/mp/[...path].ts forwards:
- GET /api/mp/v2/courses?category=<category|all>
- GET /api/mp/v2/courses/filters
- GET /api/mp/v2/courses/catalog
- POST /api/mp/chatbot/ask (same-origin protection, JSON max 2 KB, question max 300 characters)
No arbitrary URL or upstream host can be supplied.
