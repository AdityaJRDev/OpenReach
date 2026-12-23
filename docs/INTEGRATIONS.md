# Integrations and capability contracts

## Source matrix
| Source | Discovery approach | Status / gate |
|---|---|---|
| Manual paste | user-provided text + original link + date | MVP first; user must have rights to process; no server fetch by default |
| CSV | local UTF-8 import: source, external_id optional, url optional, title, body, published_at optional | MVP; preview/errors, row/size limits, no secret columns |
| Hacker News | Algolia documented search for query, official HN API for item verification | first live candidate; review both providers' terms and use before enabling |
| Bluesky | documented AppView search/read endpoints, authenticated only if required | second candidate; verify actual search endpoint/access/rate limits and terms |
| RSS/Atom | explicit user-approved public feeds, ETag/If-Modified-Since | candidate after safe fetch, publisher permission and retention review |
| Reddit | permitted manual input; authorized Developer Platform/API only if actual approval covers intended use | blocked by default; approval may be unavailable, BYOK insufficient |
| X | permitted manual input; paid official API with approved use | optional disabled; no purchases or calls by default |
| Mastodon | instance-specific API and policies | later, review instance by instance |
| GitHub/Discourse | authorized APIs, public or user-authorized discussions | later; no private data without scope |

Public availability alone is not commercial or AI processing permission. Review policies before enabling each live adapter and again before release. Record scope, retention, AI inference, redisplay/export, deletion and monetization restrictions in PLATFORM_POLICIES.md. If unclear, keep disabled and use fixtures.

## Adapter contract
`capabilities() -> {search, read, incremental, delete_sync, publish, auth_required, cost_type}`; `validate_config()` local-only; `test_connection()` explicit consent; `search(query, cursor, limit, date_from) -> Page(items,next_cursor,rate_limit,partial)`; `fetch_item(external_id)` where authorized; `reconcile_deletions(cursor)` where supported. No publish implementation in MVP. Normalized item: source/external_id, canonical_url, title, sanitized_body, published_at, fetched_at, content_hash, permitted_metadata, retention_until. Never fetch user profiles/contact details unnecessarily.

## Limits and failure handling
Lite defaults: maximum 100 items per source per run, max 500 normalized items/day across sources, network concurrency 2, one discovery job at a time, 60 minute default schedule (later), pagination stops at budget/cap; tune within provider rules. Respect Retry-After, provider quotas and deletion updates; no hidden endpoints/proxy bypass. Auth failure -> disable until reviewed; 429 -> backoff; terms revoked -> stop and purge as required. Cursor persisted only after durable transaction. CSV max suggested 5 MB/1000 rows, reject invalid encoding and oversized body; show skipped/invalid rows.

## BYOK and pricing
Credential setup separate from activation; provider auth scope, explicit permission evidence and paid consent required. App-side hard stop budget initially zero, reserve worst-case charge before each call, record actual/estimated usage; provider-side spending cap recommended. Never send keys to frontend or log. External price changes must be checked in official console. X pay-per-use pricing source: https://docs.x.com/x-api/getting-started/pricing . No promise of free recurring X access or approved Reddit access.

## Reference endpoints / docs checked 2026-12-19
HN https://github.com/HackerNews/API and https://hn.algolia.com/api ; Bluesky https://endpoints.bsky.app/ and https://github.com/bluesky-social/bsky-docs/blob/main/docs/advanced-guides/rate-limits.md ; Reddit https://support.reddithelp.com/hc/en-us/articles/14945211791892-Developer-Platform-Accessing-Reddit-Data . Docs show technical interfaces, not authorization of our particular use.
