# Implementation tasks and acceptance gates

Statuses: [ ] pending, [x] verified done. Do not mark complete based on generated code alone. See PROGRESS.md for commands and evidence. One task at a time. All installations and live requests need owner approval.

## M0 — preparation
- [x] M0.1 Establish project directory, empty docs and Git (owner screenshots).
- [x] M0.2 Capture tool and GPU snapshot (owner screenshots).
- [x] M0.3 Draft v2 planning files (verified during M0.4).
- [x] M0.4 Extract pack and open VS Code; read-only Codex audit of environment, Git status, disk and model state; list dependencies and conflicts. Exception to no-write target recorded in PROGRESS.md. VS Code generated a diagnostic, removed under A09. No installs.
- [x] M0.5 Owner reviewed assessment and approved A01–A10 for M1.1 only. License/name remain provisional.

## M1 — foundation
- [x] M1.1 Add workspace directories, safe .env.example, ignore data/secrets and versioned configs; lock dependencies after approval. Test pnpm/Node/Python compatibility and record installation sizes.
  - [x] M1.1.1 Verify existing main, preserve Git metadata and remove confirmed diagnostic only.
  - [x] M1.1.2 Prepare minimal directories, private npm workspace and Python inputs.
  - [x] M1.1.3 Prepare safe example and test ignore boundaries, proposed defaults and direct pins. Runtime validation belongs to M1.2/M1.3.
  - [x] M1.1.4 Review candidate registry metadata, wheels, scripts, advisory coverage, licenses and estimated sizes. See [dependency review](M1_DEPENDENCIES.md).
  - [x] M1.1.5 [Revised inventory and commands](M1_DEPENDENCIES.md) approved under B01–B07 and C01–C02. The npm hold was superseded by F02–F03 for standalone pnpm.
    - [x] Verify portable Node 22.24.0 and CPython 3.14.11 x64 on D:. Check npm bundle advisories before use.
    - [x] Verify and lock Python wheels. Install in isolation, check imports and inventory, reproduce offline, run tests and measure sizes.
    - [x] Verify standalone pnpm, review both lock sections, install frozen, reproduce offline and measure. Bundled npm remains unused.
  - [x] E01 Record Python foundation checkpoint 6aa5a1e after review. M1.1 remains open.
  - [x] E02 Compare package managers without installing them. See [findings](PACKAGE_MANAGERS.md).
  - [x] M1.1.6 Verified 43 installed Windows packages, fresh offline reproduction, type check and production build.
- [x] M1.2 Authorized independently under E03 after E04 resource checks. FastAPI factory, typed config, pairing, session and CSRF enforcement, loopback guards, structured errors, offline health, SQLite transactions, WAL, FK enforcement and initial Alembic migration tested. See [progress evidence](PROGRESS.md).
- [x] M1.3 React + TypeScript shell, Tailwind, selective shadcn/ui and Lucide. Vite development proxy limited to /api/v1 and descendants. Accessible sidebar, theme, error/empty states. Verify type checking, build and health in both modes. FastAPI serves compiled UI without Node. Test deep links, missing assets, API errors, proxy boundaries and absence of client secrets. See the [verification log](PROGRESS.md) for scope and remaining visual QA.
- [ ] M1.4 Native scripts and dev instructions, CI baseline, test commands. Acceptance: reproducible startup/shutdown, no duplicate services; record resource usage.

## M2 — offline vertical slice
- [ ] M2.1 Project CRUD + approved facts + keywords; validation/scoped access tests.
- [ ] M2.2 Manual/CSV import preview, safe normalization, unique keys, attribution. Acceptance: duplicate and malformed rows handled without corruption; CSV security tests.
- [ ] M2.3 Deterministic filter/label/score + evidence view and user tags/status. Acceptance: fixtures show reasons and unknown states, no LLM required.
- [ ] M2.4 Markdown/CSV export, retention/deletion, backup and restore tests. Acceptance: evidence removed from derived views on deletion, formula injection safe.
- [ ] M2.5 End-to-end demo from blank install using only synthetic fixture. Gate: no credentials, network or AI required.

## M3 — authorized discovery
- [ ] M3.1 Adapter interface, mock pages, timeout/rate-limit/error handling, cursor and capability gate. Acceptance: blocked adapters cannot issue requests; cancellation and duplicate tests.
- [ ] M3.2 Review HN technical/terms scope; implement and explicitly smoke-test if approved. If not, record blocker and select permitted source.
- [ ] M3.3 Review and add Bluesky, then RSS individually; safe URL fetch with SSRF tests; per-source limits/deletion. Acceptance: source status, attribution and coverage shown; no scraping fallback.
- [ ] M3.4 Collect representative lawful/synthetic benchmark and review discovery usefulness with testers.

## M4 — optional local AI
- [ ] M4.1 Ollama provider health/schema adapter, no model auto-download, local-only default. Verify model location and inference using approved 1.5B model.
- [ ] M4.2 Classification schema, exact excerpts and uncertainty; bounded retry and deterministic fallback. Acceptance: invalid JSON, injected text and invented quotes rejected.
- [ ] M4.3 Reply generation from approved facts, human edit/copy/approval. Acceptance: no invented claims, affiliation, no publish endpoint.
- [ ] M4.4 Benchmark rule-only vs model, 100 examples, latency and RAM/VRAM. Record precision/recall/coverage and failure modes; keep model optional if quality insufficient.

## M5 — research intelligence
- [ ] M5.1 Group pain points and features, deduped counts with source links.
- [ ] M5.2 Idea validation view with contradictory evidence, coverage and interview questions.
- [ ] M5.3 Competitor and customer views from same records; no personal profiling.
- [ ] M5.4 Evidence-backed report export and stale/deletion invalidation; 10 founder tester outreach (voluntary, manual), feedback gate.
- [ ] M5.5 Optional safe website analyzer and keyword proposals; manual fallback and SSRF tests.

## M6 — workflow and automation
- [ ] M6.1 Durable job queue with lease, cancellation, bounded retries and restart recovery.
- [ ] M6.2 Scheduled discovery, pause, quotas, missed-run coalescing, local notification UI; sleep/shutdown limitation documented.
- [ ] M6.3 Opportunity CRM notes/tags/status, manual engagement tracking, basic count analytics. No inferred conversions.

## M7 — BYOK
- [ ] M7.1 Credential vault, scopes, activation gate, cost reservations and usage display; no plaintext in logs/export.
- [ ] M7.2 Review Reddit approval path, record decision; implement only if actually authorized, otherwise keep disabled.
- [ ] M7.3 Review X policy/pricing and budget, implement optional read adapter only after approval; mock tests no charges.
- [ ] M7.4 Optional cloud AI adapter after consent, provider cost gate and data permission review; default local remains.

## M8–M10 — beta, release, expansion
- [ ] M8.1 10k synthetic dataset, performance and security regression suite, backup restore; record actual laptop results.
- [ ] M8.2 Native installation guide, optional Docker Compose (test elsewhere or after owner approval), migration/upgrade docs and beta feedback.
- [ ] M9.1 Confirm name and license, add LICENSE/contribution/security disclosure, dependency licenses, clean secrets/data and private diagnostics.
- [ ] M9.2 Owner approves publishing; release tested code and static documentation; collect opt-in feedback.
- [ ] M10.1 Prioritize optional features by actual user demand; separate specs before implementation.
