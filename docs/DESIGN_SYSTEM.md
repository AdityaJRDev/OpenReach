# UX / design system

## Principles
Evidence first, minimal friction, calm readable interface; no deceptive growth claims or fabricated counters. Design original brand, no copied competitor assets. Desktop first with responsive accessible layout. Show data age, source permissions, missing coverage, AI uncertainty, estimated cost and whether an action is local or external.

Use React and TypeScript with Tailwind CSS. Add reviewed shadcn/ui components and Lucide icons only when a screen needs them. Bundle local assets for offline use. Lazy-load costly views.

## Visual tokens (proposed)
Geist or Inter local/system fallback; base 14–16px, headings 20–32px, 4px spacing grid, radius 8–12px. Light bg #F8FAFC, surface #FFFFFF, text #0F172A; dark bg #0B1220, surface #111827, text #E2E8F0; primary indigo #4F46E5 light / #818CF8 dark; semantic success/warning/error paired with text/icon, never color alone. Verify WCAG AA contrast; focus visible, keyboard access, reduced motion, labels and empty states. Avoid large animations and expensive charts.

## Navigation and screens
- Onboarding: local profile, storage and source status, manual mode always available; explicit optional Ollama connection, no forced key/account.
- Overview: project selector, useful recent evidence, source/AI status, job errors and next action. No invented conversions.
- Projects: create topic/idea/competitor/product, edit approved facts/keywords, duplicate or archive.
- Research workspace: tabs Problems, Idea Evidence, Competitors, Customers backed by same filtered records; source/date/filter toolbar; table/list with title, snippet, source, timestamp, label, score/method and evidence drawer.
- Evidence drawer: original URL, excerpt, matched terms, classification reasons, report membership, deletion status; distinguish source claim and AI interpretation.
- AI Reply Studio shows original context, verified facts, an editable draft, disclosure and copy/open actions. Editing invalidates approval. Manual editing remains available without AI. Never auto-send.
- Reports: supporting/contrary evidence, count scope, source mix, unknowns, export; stale evidence warnings.
- Jobs/Integrations/Settings: pause, progress, retry, per-source blocked status, capability and budget, retention, backup, model and hardware profile. Later CRM pipeline and analytics.
- Marketing page: accurate capabilities, free vs optional cost, install instructions, source coverage and GitHub link after release. No fake testimonials.

## Acceptance
Loading/empty/error/offline/permission denied states for every async view. Keyboard focus in dialogs, screen-reader names, no horizontal overflow at 360px except intentionally scrollable tables. Paginate 25 rows; avoid loading 10k records into browser. Demo mode explicitly labels synthetic data. Tests cover complete onboarding to export workflow.
