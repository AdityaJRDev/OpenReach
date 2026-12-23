# API v1 — proposed implementation contract

Base `/api/v1`. JSON UTF-8; UUID string IDs, UTC timestamps. Same-origin browser access; authenticated local session and CSRF for mutations; health response contains no secrets. Request schemas reject unexpected fields, constrain length and pagination. OpenAPI generated and checked. Common error `{ "error": { "code": "VALIDATION_ERROR", "message": "...", "request_id": "..." } }`; 400 invalid, 401/403 session/policy, 404 scoped resource, 409 state/version conflict, 422 validation, 429 quota, 503 provider unavailable. No raw stack traces.

Development requests use the browser origin on 127.0.0.1:3000 and the restricted Vite proxy. Local production uses 127.0.0.1:8765 directly. Reserve `/api` and descendants for FastAPI in both modes. Unknown API paths must return JSON errors even when the client accepts HTML. Preserve method errors and authorization failures. Never serve the SPA shell for an API request.

| Method / path | Input / result |
|---|---|
| GET /health | version, db status; no external call |
| GET /system/capabilities | profiles, local config, available/disabled integrations; no secret values |
| GET /projects | paginated list |
| POST /projects | kind,name,description,audience,approved_facts,language -> 201 project |
| GET/PATCH/DELETE /projects/{id} | view/edit/delete; explicit delete confirmation and cascade |
| GET/POST /projects/{id}/keywords | list/add phrase,category,excluded,active |
| PATCH/DELETE /keywords/{id} | update/remove |
| POST /projects/{id}/analyze-website | url -> 202 job; safe public URL only |
| POST /projects/{id}/keywords/generate | -> 202 job; proposals require review |
| GET/POST /sources | list/create config; no returned secrets |
| PATCH/DELETE /sources/{id} | edit, revoke, disable/delete |
| POST /sources/{id}/test | explicit approved connection check, no paid call by default |
| POST /projects/{id}/imports | text or CSV with source attribution/permission; -> job or validation summary |
| POST /projects/{id}/discovery | source_ids, keyword_ids, max_items, date_from -> 202 job |
| GET /projects/{id}/opportunities | filter status, source, label, min_score, date, cursor, limit (default 25 max 100) |
| GET/PATCH /opportunities/{id} | detail, evidence, reasons; status/tags/notes edits |
| POST /opportunities/{id}/analyze | -> 202 job; explicit AI optional |
| POST /opportunities/{id}/replies | tone, language, length -> 202 job |
| PATCH /replies/{id} | body, expected_revision -> new unapproved revision |
| POST /replies/{id}/approve | expected_revision -> approved; no publishing side effect |
| POST /opportunities/{id}/engagements | manual action, confirmed, public_url optional |
| POST /projects/{id}/reports | date range, filters, kind -> 202 job |
| GET /reports/{id} | report, evidence IDs, stale state |
| GET /projects/{id}/exports | format csv/md, filters; local download |
| GET /jobs/{id} | state, progress, counts, safe_error, timestamps |
| POST /jobs/{id}/cancel | request cancellation; idempotent |
| GET/PATCH /settings | profile, retention, AI defaults; no plaintext keys |
| GET /ai/models | local configured model metadata; explicit provider refresh |

## Example discovery response
`202 {"job_id":"<uuid>","state":"queued"}`. Job poll interval 2–5s with backoff, stop when terminal. Job create accepts `Idempotency-Key` scoped to workspace/operation and request hash; mismatch returns 409. Jobs may be partial success with per-source errors and counts; never disguise blocked sources as empty results. No publishing endpoint in MVP. Analytics and schedule endpoints added with later tasks and contract tests. Document exact max payloads and scopes in OpenAPI as implemented.
