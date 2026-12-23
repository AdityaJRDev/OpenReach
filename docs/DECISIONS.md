# Architecture and product decision log

2026-12-19 — planning baseline. Accepted direction is inferred from owner's explicit agreement to expanded, larger open-source vision optimized for their laptop. Specific engineering choices below are proposed defaults, not a claim of owner sign-off on every detail.

| ID | Decision / status | Rationale / revisit trigger |
|---|---|---|
| D01 | Accepted direction: evidence-first market intelligence + customer discovery, broader than lead generation | Useful before and after launch; test real user value before expansion |
| D02 | Accepted direction: free + optional BYOK, self-hosted as independent deployment mode | no mandatory API bill; actual access restricted |
| D03 | Constraint: ₹0 mandatory incremental software/service cost, existing hardware | no cloud fallback; existing Codex and electricity excluded |
| D04 | Constraint: Windows D:\OpenReach, 8 GB RAM / 4 GB VRAM | optimize native dev; portable paths for other users |
| D05 | Proposed: modular monolith Next.js/FastAPI/SQLite | simplest shared pipeline; reconsider only with measured bottleneck |
| D06 | Proposed: npm + venv/pip instead of pnpm/uv initially | installed tools reduce setup; verify lock/reproducibility and dependency compatibility |
| D07 | Proposed: one small Ollama model optional; keyword-only fallback | 1.5B candidate, not quality guarantee; benchmark before final model |
| D08 | Proposed: manual-first MVP then one authorized live source | validates value early; no dependence on Reddit/X approval |
| D09 | Constraint: no automatic public publishing in MVP; disclosure and review | prevent spam and false endorsements; later only explicitly authorized workflows |
| D10 | Proposed: conservative Lite caps, 30-day retention default | hardware/policy constraints; source-specific shorter retention wins |
| D11 | Proposed: scoring weights 35/35/15/10/5 | explainability; tune on benchmark, not guess |
| D12 | Open: project name OpenReach and trademark/repo availability | working name; check before release |
| D13 | Open: AGPL-3.0 vs MIT (AGPL preferred in prior discussion) | owner decides; review third-party licenses and obligations, add LICENSE before release |
| D14 | Open: actual source permissions, user demand, AI quality | review per adapter, validate 100 labels and 10 willing testers |
| D15 | Proposed: no Docker/WSL initially, optional packaging later | conserve RAM; test actual install before advertising |
| D16 | Proposed: single local user, server/team mode future | smaller security surface; separate threat review before public exposure |

## M0.5 owner authorization (2026-12-19)

The owner approved the following choices for M1.1. These entries supersede the proposal status above only where stated. The remaining decisions, including retention, model, source permissions, name and license, stay open or proposed.

| ID | Approved scope | Consequence and evidence |
|---|---|---|
| A01 | Preserve existing Git history and use local main | M1.1 found an unborn main with zero objects. Initialization and recovery were unnecessary. No publishing. |
| A02 | Accept D05, a local modular monolith with Next.js, React, TypeScript, FastAPI, SQLAlchemy, Alembic and SQLite | Share the research pipeline. Revisit if measured resource use requires changes. |
| A03 | Accept D06, existing npm and Python venv/pip | Pin direct dependencies. Review before installation and lock for reproducibility. Tool upgrades require approval. |
| A04 | Configurable loopback endpoints | Default to 127.0.0.1 on 3000 for web, 8765 for API and 11434 for optional future Ollama. Existing services occupy 8000/8001. Never terminate them. |
| A05 | Use D:\OpenReach and favor D: storage | Resolve paths from the project root. Keep large files and approved caches on D: where practical. |
| A06 | Incremental database schema | Start with migration infrastructure in M1.2. Add domain tables as features require. |
| A07 | Lite development profile | One test worker and sequential heavy tasks. Measure headroom again before installation. D10 retention and quotas remain proposals. |
| A08 | Accept D16 for the single-user local MVP | Loopback, secure sessions, Host and Origin checks, CSRF and a restricted proxy. Telemetry disabled. No server deployment. |
| A09 | Remove only the verified M0.4 diagnostic | File identity checked and removal confirmed. No general cleanup authorized. |
| A10 | M1.1 preparation and read-only dependency research | No installs until separate approval. No M1.2 without subsequent authorization. Initial Docker/WSL exclusion stands. Ollama deferred to M4. |

## Restored owner approvals and refinements (recorded 2026-12-20)

These decisions apply to M1.1 preparation. C01 supersedes only the frontend framework and normal local serving topology in D05/A02. A04 and A08 retain the two loopback endpoints and restricted proxy for development. C02 governs B06 and refines A07. Other earlier decisions remain in force where applicable.

| ID | Approved scope | Conditions |
|---|---|---|
| B01 | Conditional dependency approval | Present the revised Vite inventory before installation and obtain installation approval. Verify compatibility, security, licenses and locks before using dependencies. |
| B02 | Portable security-patched supported Node.js with bundled npm if needed | Verify official checksums. Use `D:\DevTools\Node`, preserving global Node and PATH. No setup at this gate. |
| B03 | Read-only review of patched Python releases | Require official Windows x64 installers and compatible binary wheels. A new interpreter or replacement requires separate approval. |
| B04 | Verified patched pip | Project venv only. Preserve global pip. |
| B05 | D: storage | Keep project caches, temporary files, dependencies and venv local. Application configuration stays portable. |
| B06 | Resource monitoring under C02 | No automatic process termination, disk cleanup, Windows or pagefile changes. |
| B07 | Local baseline commit | Only after successful M1.1 and staged-file review. No remote creation or publishing. |
| C01 | React + Vite + TypeScript replaces Next.js | Local dashboard requires no SSR. Retain Tailwind, shadcn/ui, Lucide, FastAPI, SQLAlchemy, Alembic, SQLite and optional Ollama at M4. Preserve all eight capabilities. Development uses a restricted /api/v1 proxy. FastAPI serves static assets and REST on one local origin in production without a Node server. Keep secure sessions, Host, Origin, CSRF and API route isolation. |
| C02 | Lite workflow, 3 GiB available RAM desirable | Allow lightweight sequential work while RAM and commit are stable. Use one test worker. Recheck memory, commit and disk before costly work. Suspend intensive tasks under severe pressure, sustained paging or instability. Monitor rundll32 growth. |

See [architecture](ARCHITECTURE.md), [hardware policy](HARDWARE_CONSTRAINTS.md) and [installation gate](M1_DEPENDENCIES.md). M1.2 requires separate authorization.

## M1.1.5 owner follow-up (2026-12-20, recorded 2026-12-21)

- B01 and B03 received explicit approval for the revised 17 direct pins and a separate standard CPython 3.14.11 x64 on D:. B04 covers pip 26.3.1 inside project environments only. The platform lock targets this interpreter. Preserve global executables and PATH.
- B02 portable Node 22.24.0 with npm 10.9.9 was verified and extracted. A follow-up advisory review identified affected versions of tar, glob and minimatch in the npm bundle. The owner subsequently deferred npm installation and limited remaining work to Python. This supersedes permission to install the web subset. Do not resolve the web lock or install packages until the owner reopens that work. See [findings](M1_DEPENDENCIES.md#toolchain-status).
- B07 remains conditional on completion of both dependency sets and staged review. M1.2 is still gated.

## 2026-12-23 — controlled milestone revision

| ID | Owner authorization | Effect |
|---|---|---|
| E01 | Partial foundation checkpoint before backend work | Exception to B07 for this local checkpoint only. E01 records the verified Python setup without declaring M1.1 complete. Machine diagnostics and private paths excluded. |
| E02 | Read-only package manager review | [Comparison](PACKAGE_MANAGERS.md) recommends evaluating the standalone pnpm release. No package manager switch, install or frontend resolution approved. C01 unchanged. |
| E03 | Proceed independently with M1.2 | Supersedes the earlier sequencing gate. Implement the loopback backend now. M1.3 requires approval. |
| E04 | Read-only stability investigation | Monitor memory, commit, paging, free disk and process growth. Only lightweight sequential work while growth continues. |

M1.2 implementation choices under E03 are documented for review. Health is public only behind loopback, Host and Origin checks. Interactive one-use pairing establishes one eight-hour session, invalidated on restart or replacement. One worker owns the session. The empty-database migration creates only the workspace root and revision table. Retention stays unset pending D10. Revisit the session contract before multi-user or remote operation.

## 2026-12-23 — owner authorizations F01–F05

- F01 accepted M1.2. The local backend checkpoint is `f90ee347c4d06ebf3920627237a404599573c031`. No web commit or publication authorized.
- F02 replaces npm for web work with the verified standalone Windows x64 pnpm 12.30.1 and retained portable Node 22.24.0. Existing global tools stay unchanged. No automatic manager or runtime switching.
- F03 approved the reviewed web inventory and selected UI additions subject to lock verification. Use Lucide React 1.94.0 to respect the release-age gate and locally adapted shadcn/ui Input and Skeleton. No CLI, extra router or new test framework. [Verification](M1_DEPENDENCIES.md#verified-web-setup).
- F04 continues read-only stability checks. The NVIDIA service recovery loop remains unresolved. No process, driver or Windows changes authorized.
- F05 approved M1.3 after tooling verification. Use relative requests, in-memory CSRF and a browser theme preference. Serve local production through FastAPI. Research modules remain planned. Stop before M1.4.

## Decision record template
ID, date, status (proposed/accepted/rejected/superseded), context, alternatives, chosen approach, consequences, evidence, owner approval, revisit condition. Never silently overwrite prior decisions; supersede with a new record.
