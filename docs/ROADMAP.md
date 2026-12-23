# Roadmap — ambitious vision, small vertical slices

No calendar deadlines assumed. Each milestone ends in a demonstrated working slice, passing tests and owner approval; do not parallelize everything on this laptop. Versions are proposed labels, not releases.

| Milestone | Version | Deliverable | Gate |
|---|---|---|---|
| M0 | planning | specs, read-only environment assessment, open decisions | owner approves foundation task |
| M1 | 0.1 | native setup, DB migration, health endpoint, React/Vite shell | reproducible dev and FastAPI static modes, API isolation, smoke tests, no paid deps |
| M2 | 0.2 | create project -> manual import -> dedupe -> evidence list -> rule score -> export | complete offline workflow and security tests |
| M3 | 0.3 | one approved live adapter (HN candidate), then Bluesky/RSS when allowed | relevant real results with source attribution, rate limit/deletion tests |
| M4 | 0.4 | Ollama optional classification/reply, validated evidence and fallback | quality benchmark, low-memory benchmark, no unsupported evidence |
| M5 | 0.5 | problem radar, idea validation, competitor/customer views and reports sharing pipeline | supporting/contrary evidence, useful founder feedback |
| M6 | 0.6 | reply approval and opportunity management, persistent scheduler, job UI, notifications | restart/cancel/retry/idempotency, no auto-post |
| M7 | 0.7 | BYOK configuration, cost gates and approved optional adapters | paid endpoints disabled by default, policy/credential review; skip blocked providers |
| M8 | 0.9 | beta: testing, performance, security, backups, documentation, Docker packaging (optional) | repeatable install, 10k dataset test, quality targets or documented limitations |
| M9 | 1.0 | public source release, static site, community contribution | name/license approved, license file, clean repo, docs, disclosure process; no secret/data leaks |
| M10 | later | semantic search, plugin SDK, browser capture, MCP, trend analysis, desktop/team/server | user demand, independent policy/security/performance gates |

## Validation strategy
Before complex features, test manual and one permitted source with relevant founder use cases. Recruit 10 willing testers, aim for 3 returning users, measure relevance and time saved. Benchmark 100 labeled cases, target >=80% precision among high-priority results (show recall and coverage too). If discovery weak, narrow audience/source or pivot to evidence research; do not solve by adding random integrations. If AI quality weak, default to rules and manual review. No popularity, revenue or GitHub star guarantees.

## Public release strategy
Public README with actual working screenshots, honest coverage and costs, installation guide, architecture and contribution docs, LICENSE after decision, SECURITY disclosure, code of conduct, issue templates, changelog and CI. Do not publicly release owner machine paths/diagnostics if unnecessary; redact secrets and personal information. Launch on GitHub first; Product Hunt/community announcement after usable beta. Maintain issue triage, tagged releases and migrations. No hosted SaaS cost assumed. Compare competitors on tested workflows, not feature count alone.
