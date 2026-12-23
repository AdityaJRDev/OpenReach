# OpenReach (working name)

Discover problems. Validate ideas. Understand markets. Find customers.

OpenReach is a local-first market intelligence and customer discovery project for indie founders, developers and small businesses. The planned product turns permitted public conversations and user-supplied research into traceable opportunities, market evidence and human-reviewed replies. **M1.3 provides local pairing, a dashboard with live system status, settings and navigation.** All eight research tools remain planned.

## Modes
- Free: authorized public data sources, manual imports, deterministic analysis and optional local Ollama; no mandatory paid service.
- BYOK: optional user-provided credentials for authorized external integrations; charges and permissions remain the user's responsibility.
- Self-hosted: deployment choice, combinable with both modes; local Windows initially, documented Docker/server deployment later.

## Planned capabilities
Problem Radar, Idea Validator, Competitor Intelligence, Customer Discovery, AI Reply Studio, Research Reports, Automation Center and Opportunity CRM. All share ingestion, deduplication, evidence and classification. See docs/ROADMAP.md for release gates.

## Developer environment (owner snapshot, 2026-12-19)
Windows, ASUS TUF, 8 GB RAM, RTX 2050 4096 MiB VRAM; C: 14.2 GB free and D: 68.5 GB free at earlier screenshot. Project `D:\OpenReach`. Git 2.47.1, Node 22.20.0, npm 10.9.3, Python 3.13.7, driver 592.00 confirmed in screenshot. pnpm, uv and Ollama were absent at that check. See the current workspace below for the verified setup.

## Current workspace (M1.3)

The approved dashboard uses React, Vite, TypeScript, Tailwind, shadcn/ui and Lucide. Development uses a restricted Vite proxy on loopback. In normal local use FastAPI serves the built dashboard and REST API together on 127.0.0.1:8765. SQLAlchemy and Alembic manage SQLite. Optional local AI remains scheduled for M4.

Use the verified Windows x64 CPython 3.14.11 project environment. See the [hash-pinned lock](apps/api/requirements-win-py314.lock), [offline reproduction instructions](docs/M1_DEPENDENCIES.md#verified-python-setup) and [progress log](docs/PROGRESS.md). M1.1 tooling is verified. Use [standalone pnpm and portable Node](docs/M1_DEPENDENCIES.md#verified-web-setup) for web development. The built app needs only the Python environment.

### Open the dashboard

In PowerShell from the repository root with the existing .venv, run

```powershell
Set-Location apps/api
..\..\.venv\Scripts\python.exe -B -m app serve
```

Leave the terminal open and visit [OpenReach](http://127.0.0.1:8765/). If only [local health](http://127.0.0.1:8765/api/v1/health) works, check that the production build exists. Use Ctrl+C to shut down. An empty database initializes automatically. For an unknown database or revision, startup fails. Preserve the database for review. Use one process and one worker.

For authentication, open another terminal in apps/api with the same settings and run `..\..\.venv\Scripts\python.exe -B -m app pair`. Paste the code into the pairing screen. Keep the single-use code private. It expires in five minutes. Follow the [session exchange contract](docs/API.md#local-session-and-health-m12). Never put codes in URLs or command history.

The API reads process environment variables directly. [.env.example](.env.example) is a reference file, with no automatic dotenv loading. Local mode uses 127.0.0.1:8765. Only set OPENREACH_MODE=development when using the trusted Vite proxy. OPENREACH_DATA_DIR defaults to the ignored data directory at the repository root. Keep it private, local and outside any web assets.

### Build and test the frontend

With verified dependencies installed, start at the repository root. Set the Node path to the approved portable executable. Run one step at a time. Stop on failure and check resource headroom before the next step.

```powershell
$node = 'D:\DevTools\Node\node-v22.24.0-win-x64\node.exe'
$env:RAYON_NUM_THREADS = '1'
$env:UV_THREADPOOL_SIZE = '1'
Set-Location apps/web
& $node node_modules/typescript/bin/tsc --noEmit
& $node --experimental-strip-types --test --test-concurrency=1 tests/client.test.ts tests/views.test.mjs
& $node node_modules/vite/bin/vite.js build
Set-Location ../..
```

For development only, start the API as above with `$env:OPENREACH_MODE = 'development'` in its shell. From apps/web run `& $node node_modules/vite/bin/vite.js` in a separate shell with the same Node path. Use [the development UI](http://127.0.0.1:3000/) and pair in this mode. HMR is disabled. Refresh after edits. Stop both servers with Ctrl+C before the integration checks. Use a fresh terminal for normal local mode.

### Check the workspace

Run these commands sequentially from the repository root. The smoke test needs port 8765 free. It creates a temporary SQLite database under .cache, checks the real HTTP listener and shuts it down.

```powershell
New-Item -ItemType Directory -Force .cache/tmp | Out-Null
$env:TEMP = (Resolve-Path .cache/tmp).Path
$env:TMP = $env:TEMP
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$scratch = Join-Path $env:TEMP ([guid]::NewGuid().ToString('N'))
.\.venv\Scripts\python.exe -I -B -m pytest -q -p no:cacheprovider --basetemp=$scratch apps/api/tests tests
.\.venv\Scripts\python.exe -I -B apps/api/tests/smoke_local.py
# With the production build present, both ports free and $node set as above
$env:OPENREACH_TEST_NODE = $node
.\.venv\Scripts\python.exe -I -B apps/api/tests/smoke_web.py
```

## Original M0 assessment instructions (completed)
1. Extract this pack into the existing project directory, preserving `.git` and any nonempty files you have edited. Open `D:\OpenReach` using `code .` from CMD.
2. In Codex paste:

> Read AGENTS.md, README.md and all docs/*.md. Perform the read-only M0 environment assessment described in AGENTS.md. Compare the current machine and repository to the documented constraints. Report installed versions, missing prerequisites, compatibility risks, disk/RAM headroom, specification conflicts, and a task-by-task M1 plan. Do not install dependencies, download models, edit files, make paid API calls, or start implementation. Wait for my explicit approval of M1.

3. Review the assessment. Approve only the next task; use TASKS.md and PROGRESS.md to track verified results.

## Documentation map
PRD: scope/acceptance; ARCHITECTURE: components/runtime; DATABASE: schema; API: contracts; DESIGN_SYSTEM: UX; AI_ENGINE: scoring/evaluation; INTEGRATIONS and PLATFORM_POLICIES: source capabilities/permissions; SECURITY: threat model; HARDWARE_CONSTRAINTS: limits; ROADMAP and TASKS: phased execution; PROGRESS and DECISIONS: living records.

## Budget and license
₹0 mandatory additional software/service expense target, excluding existing hardware, internet, electricity, current Codex access and optional third-party fees. Name and AGPL-3.0 license are provisional until owner checks and approves; do not claim repository is licensed or release code publicly until LICENSE is added. No affiliation with Replymer or other competitors. Third-party models and data have separate terms.
