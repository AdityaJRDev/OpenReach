# Database contract — SQLite

Use UUID text primary keys for app rows, UTC ISO timestamps, integer bools/check constraints, FK enforcement, schema migrations via Alembic. Add created_at/updated_at where mutable; JSON validated by Pydantic. Single local workspace MVP; scope queries through workspace and project. IDs below are proposed logical contracts; migrations are implementation source of truth after review.

| Table | Important fields / constraints |
|---|---|
| workspaces | id, name, retention_days, profile |
| projects | id, workspace_id FK, kind (topic/idea/competitor/product), name, description, audience, approved_facts_json, language, archived_at |
| keywords | id, project_id FK, phrase, category, excluded, active; unique(project_id,phrase,category,excluded) |
| competitors | id, project_id FK, name, url, aliases_json |
| sources | id, workspace_id FK, type, label, enabled, config_json (no secrets), capability_json, policy_status, policy_checked_at, cursor_json, last_error_code |
| credentials | id, source_id nullable, provider, secret_ref or ciphertext, key_version; never plain secret |
| conversations | id, workspace_id FK, source_id FK, external_id, canonical_url, title, sanitized_body, published_at nullable, fetched_at, content_hash, deleted_at, retention_until; unique(workspace_id,source_id,external_id) |
| evidence | id, project_id FK, conversation_id FK, excerpt, start_offset, end_offset, content_hash, label, invalidated_at; offsets refer to normalized stored body/title format |
| opportunities | id, project_id FK, conversation_id FK, status, tags_json, notes, score nullable, score_method, updated_at; unique(project_id,conversation_id) |
| analyses | id, opportunity_id FK, model_id, model_digest nullable, prompt_version, scoring_version, content_hash, label, factors_json, reasons_json, evidence_ids_json, created_at; unique(opportunity_id,content_hash,model_id,prompt_version,scoring_version) |
| reply_drafts | id, opportunity_id FK, revision, body, state, model_id, prompt_version, facts_hash, approved_at; unique(opportunity_id,revision) |
| engagements | id, opportunity_id FK, draft_id nullable, action, confirmed_at, public_url nullable, notes; user-confirmed only in MVP |
| reports | id, project_id FK, date_from, date_to, filters_json, rendered_text, status, generated_at |
| report_evidence | report_id FK, evidence_id FK; composite PK |
| jobs | id, project_id nullable, type, source_id nullable, params_json, state, progress, dedupe_key, attempt_count, next_run_at, lease_until, cancel_requested, error_code |
| job_runs | id, job_id FK, started_at, finished_at, counts_json, error_code |
| ai_providers | id, workspace_id FK, type, endpoint, model, secret_ref nullable, enabled, config_json |
| settings | workspace_id FK, key, value_json; composite PK |
| audit_logs | id, workspace_id FK, action, object_type, object_id, timestamp, safe_metadata_json |
| notifications | id, workspace_id FK, type, safe_payload_json, read_at, created_at (later) |

## Implemented in M1.2

Revision 0001 creates only workspaces and Alembic metadata. No seeded workspace, customer data or retention policy. The SQLite file is openreach.sqlite3 in the configured local data directory. Startup uses a caller-owned connection and explicit transaction to migrate an empty database. It validates an existing revision and required workspace columns, failing closed on an unknown schema. Future upgrades to populated databases require a separate backup and migration plan.

Each connection sets foreign_keys=ON, WAL and busy_timeout (3000 ms by default). Use Database.transaction() for a scoped SQLAlchemy session with commit on normal exit and rollback on exceptions. Shutdown disposes the pool. Downgrade tests run only on disposable databases.

## Relationships and indexes
Workspace -> projects/sources/conversations; project -> keywords/competitors/opportunities/evidence/reports; opportunity -> analyses/drafts/engagements; report <-> evidence. Index project/status/score, conversation source/published_at, job state/next_run_at, evidence conversation_id. Cross-project evidence must be rejected. Normalize URL cautiously; preserve canonical source identity. Near-duplicate grouping later; never merge distinct sources based solely on identical text.

## Lifecycle
Opportunity statuses: new, saved, qualified, dismissed, archived, drafted, replied, converted. Status transitions audited; replied/converted require manual confirmation. Draft states: draft, approved, superseded, rejected; edits invalidate approval. Job states: queued, running, retry_wait, succeeded, failed, cancelled. Source deletion/retention: remove source text and derived excerpts, drafts/reports referencing it (invalidate or regenerate without deleted content); keep only permitted minimal non-content audit records. Project delete cascades project data; shared conversations kept only while permitted and referenced or within retention. Default suggested 30 days raw retention, source-specific shorter rules prevail; make configurable. Backup with SQLite backup API, not copying an active WAL file. Restore validates schema and avoids overwriting current DB without confirmation. Backups have retention too; don't claim immediate deletion from offline copies.
