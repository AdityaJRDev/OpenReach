# OpenReach (working name)

Discover problems. Validate ideas. Understand markets. Find customers.

OpenReach is a proposed local-first, open-source market intelligence and customer discovery application for indie founders, developers and small businesses. It turns permitted public conversations and user-supplied research into traceable opportunities, market evidence and human-reviewed replies. This repository is a **planning pack, not a working application**.

## Modes
- Free: authorized public data sources, manual imports, deterministic analysis and optional local Ollama; no mandatory paid service.
- BYOK: optional user-provided credentials for authorized external integrations; charges and permissions remain the user's responsibility.
- Self-hosted: deployment choice, combinable with both modes; local Windows initially, documented Docker/server deployment later.

## Planned capabilities
Problem Radar, Idea Validator, Competitor Intelligence, Customer Discovery, AI Reply Studio, Research Reports, Automation Center and Opportunity CRM. All share ingestion, deduplication, evidence and classification. See docs/ROADMAP.md for release gates.

## Current workspace (M1.1)

The approved dashboard uses React, Vite, TypeScript, Tailwind, shadcn/ui and Lucide. Development uses a restricted Vite proxy on loopback. In normal local use FastAPI serves the built dashboard and REST API together on 127.0.0.1:8765. SQLAlchemy and Alembic manage SQLite. Optional local AI remains scheduled for M4.

Python setup is verified for standard CPython 3.14.11 on Windows x64. See the [hash-pinned lock](apps/api/requirements-win-py314.lock), [offline setup instructions](docs/M1_DEPENDENCIES.md#verified-python-setup) and [progress log](docs/PROGRESS.md). From the repository root, run `.\.venv\Scripts\python.exe -I -B -m unittest discover -s tests -v` for offline workspace checks. The owner paused npm installation pending a security review of the bundled tools. The web manifest and [.env.example](.env.example) are preparation only. No application server or UI exists yet.

## Documentation map
PRD: scope/acceptance; ARCHITECTURE: components/runtime; DATABASE: schema; API: contracts; DESIGN_SYSTEM: UX; AI_ENGINE: scoring/evaluation; INTEGRATIONS and PLATFORM_POLICIES: source capabilities/permissions; SECURITY: threat model; HARDWARE_CONSTRAINTS: limits; ROADMAP and TASKS: phased execution; PROGRESS and DECISIONS: living records.

## Budget and license
₹0 mandatory additional software/service expense target, excluding existing hardware, internet, electricity, current Codex access and optional third-party fees. Name and AGPL-3.0 license are provisional until owner checks and approves; do not claim repository is licensed or release code publicly until LICENSE is added. No affiliation with Replymer or other competitors. Third-party models and data have separate terms.
