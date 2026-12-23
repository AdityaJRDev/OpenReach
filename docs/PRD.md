# Product requirements — v2.0

## Problem and audience
Indie developers/founders spend time searching scattered conversations for real pain points, product demand and opportunities. Existing tools may cost money, depend on proprietary APIs or generate low-quality outreach. These are hypotheses, not a claim of proven superiority. Initial users are technical founders who can run a local app. Later: researchers, freelancers, product teams and agencies.

## Objectives and non-goals
Provide traceable, useful research without mandatory paid APIs; work on 8 GB Windows laptop; minimize setup; keep users in control. Do not promise market size, revenue, guaranteed customers, unlimited platform access, real-time coverage, or autonomous unsolicited outreach. Not a full CRM, ad platform, surveillance service, scraping service or hosted SaaS in MVP.

## Local dashboard delivery (C01)
All eight capabilities remain in scope. Problem Radar, Idea Validator, Competitor Intelligence and Customer Discovery share research data. AI Reply Studio, Research Reports, Automation Center and Opportunity CRM use the same local API. Normal local use must work with the compiled React dashboard and FastAPI on one loopback origin without a running Node server. Offline workflows remain available without AI.

## User stories / acceptance criteria
| ID | Story | Acceptance |
|---|---|---|
| P01 | As founder I create a project for a topic, idea, competitor or product | manual name, description, audience, facts, keywords and exclusions saved/editable; multiple projects isolated |
| P02 | I discover matching discussions | authorized HN/Bluesky/RSS adapters (gated), paste/CSV; source status and cursor, dedupe, cancellation, source link, timestamps; offline fixtures work |
| P03 | I identify problems | label pain point, feature request, complaint, recommendation, switching or other; each insight has source IDs, exact evidence excerpts, scope and freshness |
| P04 | I validate an idea | summarize supporting AND contradictory evidence, alternatives, sample limitations, unknowns and next interviews; no automatic go/no-go prediction |
| P05 | I compare competitors | group explicit competitor mentions, complaints, price/feature requests; distinguish claims from verified product facts; no sentiment speculation about individuals |
| P06 | I find possible buyers | hybrid score + reasons, filter by intent, date, source, project; no purchase probability or personal sensitive trait inference |
| P07 | I draft a useful reply | editable, concise, grounded in approved product facts and source, disclose affiliation; copy/open original post; no automatic publishing |
| P08 | I manage opportunities | save/dismiss/tag/note, status history, CSV export safe for spreadsheet use; manual engagement/conversion confirmation |
| P09 | I receive evidence-backed reports | counts of unique conversations, date range, source mix, evidence links, counterexamples, limitations; Markdown export; invalid/deleted evidence marked |
| P10 | I run repeated research | persistent jobs, pause/cancel, bounded retries, per-source quotas, restart recovery, local machine must be awake |
| P11 | I connect optional providers | explicit auth/permission attestation, scopes, capability gates, test connection only with consent, budgets default zero, revocation |
| P12 | I control data | no telemetry by default, local storage, retention, deletion cascade, backup/restore, no secrets in exports/logs |

## MVP vs vision
MVP = projects, manual import, one permitted live discovery source, keyword fallback, optional small local model, evidence list, simple issue grouping, explainable scores, reply draft/copy, basic Markdown/CSV export. Add Bluesky/RSS after first source gate. Problem/idea/competitor modes reuse query templates and labels; do not build separate engines. V1 adds persistent scheduler, richer reports, notifications, integrations UI and tested install. Later: approved BYOK adapters, browser capture extension (user initiated), local semantic search, trend comparison, custom source SDK, MCP read-only tools, team/server support, desktop installers, CRM integrations. No commitment to every optional feature.

## Validation / release gates
- 100 lawful/synthetic manually labeled examples, separated from prompt tuning; split by thread. Evaluate high-priority precision >=80% target; report numerator, denominator, recall, coverage and errors. Low evidence => abstain. If below target, keep model advisory and improve filters.
- Recruit 10 voluntary founder testers; target 3 return users; test time saved and actual decisions made, not vanity metrics. No fabricated adoption data.
- Validate automatic source discovery is useful without Reddit/X. If fewer than useful results for target niche, surface coverage and re-evaluate target market, not scrape more aggressively.
- Evidence links and quoted excerpts must resolve to stored permitted records; no unsupported report claims in acceptance fixtures. Test 10k synthetic records and low-memory mode on actual laptop; no throughput guarantees until measured.
- MVP is usable without Ollama, without credentials and without a network using manual fixtures. Public release requires name/license and data-use review, setup docs, passing tests, backup and deletion proof, and security review.
