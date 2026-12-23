# OpenReach (working name)

Discover problems. Validate ideas. Understand markets. Find customers.

OpenReach is a local-first market intelligence and customer discovery project for indie founders, developers and small businesses. The planned product turns permitted public conversations and user-supplied research into traceable opportunities, market evidence and human-reviewed replies. **M1.2 provides the local API foundation.** The dashboard and research workflows are still planned.

## Modes
- Free: authorized public data sources, manual imports, deterministic analysis and optional local Ollama; no mandatory paid service.
- BYOK: optional user-provided credentials for authorized external integrations; charges and permissions remain the user's responsibility.
- Self-hosted: deployment choice, combinable with both modes; local Windows initially, documented Docker/server deployment later.

## Planned capabilities
Problem Radar, Idea Validator, Competitor Intelligence, Customer Discovery, AI Reply Studio, Research Reports, Automation Center and Opportunity CRM. All share ingestion, deduplication, evidence and classification. See docs/ROADMAP.md for release gates.

## Current workspace (M1.2)

The approved dashboard uses React, Vite, TypeScript, Tailwind, shadcn/ui and Lucide. Development uses a restricted Vite proxy on loopback. In normal local use FastAPI serves the built dashboard and REST API together on 127.0.0.1:8765. SQLAlchemy and Alembic manage SQLite. Optional local AI remains scheduled for M4.

Use the verified Windows x64 CPython 3.14.11 project environment. See the [hash-pinned lock](apps/api/requirements-win-py314.lock), [offline reproduction instructions](docs/M1_DEPENDENCIES.md#verified-python-setup) and [progress log](docs/PROGRESS.md). M1.1 remains open while [frontend package tooling](docs/PACKAGE_MANAGERS.md) is deferred.

### Run the backend

In PowerShell from the repository root with the existing .venv, run

```powershell
Set-Location apps/api
..\..\.venv\Scripts\python.exe -B -m app serve
```

Leave the terminal open and visit [local health](http://127.0.0.1:8765/api/v1/health). Use Ctrl+C to shut down. There is no dashboard yet. An empty database initializes automatically. For an unknown database or revision, startup fails. Preserve the database for review. Use one process and one worker on this computer.

For authentication, open another terminal in apps/api with the same settings and run `..\..\.venv\Scripts\python.exe -B -m app pair`. Keep the single-use code private. It expires in five minutes. Follow the [session exchange contract](docs/API.md#local-session-and-health-m12). Never put codes in URLs or command history.

The API reads process environment variables directly. [.env.example](.env.example) is a reference file, with no automatic dotenv loading. Local mode uses 127.0.0.1:8765. Only set OPENREACH_MODE=development when using the future trusted Vite proxy. OPENREACH_DATA_DIR defaults to the ignored data directory at the repository root. Keep it private, local and outside any web assets.

### Check the workspace

Run these commands sequentially from the repository root. The smoke test needs port 8765 free. It creates a temporary SQLite database under .cache, checks the real HTTP listener and shuts it down.

```powershell
New-Item -ItemType Directory -Force .cache/tmp | Out-Null
$env:TEMP = (Resolve-Path .cache/tmp).Path
$env:TMP = $env:TEMP
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
.\.venv\Scripts\python.exe -I -B -m pytest -q -p no:cacheprovider apps/api/tests tests
.\.venv\Scripts\python.exe -I -B apps/api/tests/smoke_local.py
```

## Documentation map
PRD: scope/acceptance; ARCHITECTURE: components/runtime; DATABASE: schema; API: contracts; DESIGN_SYSTEM: UX; AI_ENGINE: scoring/evaluation; INTEGRATIONS and PLATFORM_POLICIES: source capabilities/permissions; SECURITY: threat model; HARDWARE_CONSTRAINTS: limits; ROADMAP and TASKS: phased execution; PROGRESS and DECISIONS: living records.

## Budget and license
₹0 mandatory additional software/service expense target, excluding existing hardware, internet, electricity, current Codex access and optional third-party fees. Name and AGPL-3.0 license are provisional until owner checks and approves; do not claim repository is licensed or release code publicly until LICENSE is added. No affiliation with Replymer or other competitors. Third-party models and data have separate terms.
