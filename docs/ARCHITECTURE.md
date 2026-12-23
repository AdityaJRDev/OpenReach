# Architecture — local-first modular monolith

## Stack
React, Vite and TypeScript with Tailwind CSS, selective shadcn/ui components and Lucide. Add charts only when useful. FastAPI/Pydantic, SQLAlchemy 2, Alembic, SQLite WAL and HTTPX share the research pipeline. Use standalone pnpm 12.30.1 and Python venv/pip. Defer feed parsing, scheduling, optional Ollama over HTTP (M4), Vitest and Playwright until needed. Verify versions and locks before implementation.

## Topology
```mermaid
flowchart TD
  UI[Vite dev :3000] -->|restricted /api/v1 proxy| API[FastAPI :8765]
  Local[Local production browser] -->|built SPA and REST| API
  API --> S[Project / research / opportunity services]
  S --> DB[(SQLite)]
  S --> J[Durable job table]
  J --> W[Single bounded worker]
  W --> A[Authorized source adapters]
  W --> F[Normalize / dedupe / keyword filter]
  F --> L[Optional Ollama :11434]
  F --> E[Evidence / deterministic scoring]
  L --> E
  E --> DB
```
**Development.** Vite serves the React SPA and forwards only the exact `/api/v1` path and slash-delimited descendants to the configured FastAPI endpoint. Keep the original browser Origin for validation. Bind strictly to loopback and fail on port conflicts. Use relative API URLs. Disable unnecessary cross-origin access and restrict dev file serving to frontend files. HMR and WebSockets are off. Only Vite's exact installed env module is allowed through the filesystem URL prefix. The application reads relative API URLs, with no client environment injection. Refresh after editing.

**Local production.** Type-check first, then run the Vite build separately. Package only the public `apps/web/dist` output alongside the API. FastAPI serves both on the API port. No persistent Node server, Vite preview, SSR or production proxy. Reserve the entire `/api` namespace before SPA routing, including unknown endpoints and unsupported methods. Only HTML navigations to UI routes may receive the shell. Missing assets must return 404. The API runs independently when dist is absent. A fixed page allowlist matches the History API routes. Public output consists of the HTML shell, compiled JavaScript and CSS, and license notices. The session check gates the dashboard. Future data must always be authorized by FastAPI.

All listeners bind to loopback. Remote hosting requires independent approval and threat review. FastAPI owns sessions, authorization, provider credentials and database writes. Client rendering changes none of the evidence, jobs or AI contracts.

## Local configuration contract (A02–A08 as refined by C01–C02)

The approved configurable defaults are `127.0.0.1:3000` for web, `127.0.0.1:8765` for the API and `127.0.0.1:11434` for optional Ollama starting in M4. Reject non-loopback binds, invalid or conflicting ports and occupied endpoints. Never stop another service. Restrict proxy destinations to the configured API and explicitly allowed routes. Validate the browser Host and Origin, protect local sessions and enforce CSRF on mutations. Keep upstream authorization in the API as well.

The future launcher supplies only validated settings needed by each process from the root configuration. Resolve `OPENREACH_DATA_DIR` from the repository root. Keep secrets out of version control, Vite client variables and static output. Disable telemetry. External integrations, AI and spending default to off. M1.1 ships no runtime enforcement or service.

Add migrations incrementally beginning in M1.2. Keep the database contract as a design target. Run heavy tasks sequentially with one test worker in Lite mode.

## Repository layout (create only as needed)
```
apps/web/{src,components,hooks,lib,tests}
apps/api/app/{api/v1,core,models,schemas,repositories,services,integrations,ai,workers,db}
apps/api/{migrations,tests,requirements.in,requirements-dev.in}
docs/ scripts/ tests/e2e/ .github/workflows/
data/  # ignored, local only
```
The private pnpm workspace covers `apps/web`. Python uses one ignored root `.venv`. See [M1.1 dependency review](M1_DEPENDENCIES.md) for the verified pins and frozen installation. Shared types generated from OpenAPI later; avoid duplicated models. No separate vector service, Redis, message broker or microservices. Source SDK deferred until interfaces stabilize.

## Data flow
Project + queries -> source search/page -> normalize sanitized text + canonical identity -> dedupe -> deterministic keyword/exclusion filter -> optional bounded LLM classification -> validated evidence -> project-scoped opportunity score -> list/group/report -> user-reviewed reply -> manual engagement status. Ingest raw data only when permitted; deletion propagates through derivations and exports are user responsibility.

## Background execution
Single worker/AI slot initially. API writes job request transaction and returns 202. Worker claims with lease/attempt count, checkpoints cursor, yields progress, checks cancellation between batches. On startup reclaim expired jobs, capped retries; idempotent inserts and unique keys prevent duplicate analysis. Rate-limit wait is persisted, not busy loop. Scheduler only submits due jobs; coalesce missed runs and don't create catch-up storms. No API reload worker duplication; use a distinct worker process or single explicit lifespan owner with tested lock. Pause discovery during builds/AI pressure.

## Error handling and reliability
Bounded HTTP timeouts/body sizes, retries for transient idempotent reads only, exponential backoff/jitter and Retry-After; no retry on auth/policy failures; source-specific status visible. AI failures fall back to rules, mark unavailable or unknown, never invent success. SQLite short transactions, foreign keys on every connection, WAL/busy timeout, no network-share DB. Migration backup and restore tested. Structured logs with correlation IDs and secret redaction.

## Test strategy
Unit scoring/normalization/schema validators; fixture adapters with rate-limit/errors/deletion; integration SQLite migration + API isolation; E2E create project -> import -> evidence -> score -> reply/export; security origin/SSRF/CSV/prompt injection tests; laptop benchmark documented. CI offline except dependency install; live smoke tests explicitly approved, no paid calls. Release only tested functionality.
