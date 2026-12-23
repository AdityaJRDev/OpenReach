# Security and privacy requirements

## Threat model
Untrusted websites/posts/feeds and CSVs; malicious prompt injection; localhost cross-origin/DNS rebinding; leaked credentials; costly API abuse; compromised dependency; unauthorized network exposure; deletion failures. Single-user trusted OS account does not mean arbitrary websites may access localhost services.

| Risk | Required control |
|---|---|
| Local API abuse | Loopback only, explicit Host/Origin allowlist by mode, restricted development proxy, per-install high-entropy secret, HttpOnly SameSite session cookie, CSRF on mutations and restrictive CORS. Never use wildcard credentials. |
| SSRF | only http/https public URLs; reject credentials in URL, local/private/link-local/reserved IPs including IPv6, cloud metadata and unsafe ports; validate DNS resolution and each redirect, prevent rebinding by pinning validated address or safe transport; bounded redirect/time/body limits; block if validation impossible |
| XSS / HTML | sanitize source HTML to plain text; React escaping; safe link scheme, no raw unsanitized HTML; CSP where applicable |
| CSV injection | escape formula-leading = + - @ and control chars in exports; bounded import, no macro execution |
| Prompt injection | structured untrusted input, no tools/shell/network/secrets exposed to LLM, validate outputs/evidence against DB, user approval; prompts alone not a security boundary |
| Credentials | OS keyring preferred; otherwise authenticated encryption with separate key outside repo/DB; no plaintext in source config, response, logs or backups; revoke/rotate; never store payment cards |
| SQL / isolation | parameterized ORM, scoped resource authorization, FK constraints and validation |
| Paid calls | explicit consent, policy gate, zero default budget, worst-case reservation, bounded retries, mock tests |
| Supply chain | lockfiles, dependency audit, verify downloads, minimal dependencies, no unreviewed install scripts; separate CI secrets |
| Data retention | collect minimum permitted public data, no personal enrichment, source deletion propagation and export notice; local user controls deletion and backup retention |

## M1.2 local API

The supported entry point binds IPv4 loopback only, disables forwarded headers, WebSockets and access logging, and validates the API Host plus one configured Origin. The API independently checks the peer. Use only under the trusted local OS account. A local program with that account's file access can also request pairing. Keep the data directory under private OS permissions. Loopback HTTP offers no transport encryption. Cookies are host scoped and shared across ports, so do not run untrusted services on the same host. No remote deployment.

An interactive command generates a short-lived 256-bit pairing secret and stores only its timestamp and SHA-256 verifier under the installation's ignored data directory. Issuing another code replaces the verifier. A successful exchange consumes it and creates a new random session cookie and separate CSRF token. Only the session digest, token and expiry are held in memory by one worker. GET health and POST pairing are the only public routes. Other registered operations require a live session and unsafe methods also require the CSRF header. Logs contain only generated IDs and status codes for requests. No raw URLs, exceptions or credentials. Revisit before changing the worker model or accepting request bodies.

## Frontend boundary (C01)

M1.3 stores only the appearance preference in localStorage. Pairing uses a masked input, a bodyless bearer exchange and a second session check. The HttpOnly session cookie is scoped to /api/v1. CSRF stays in memory. Active screens revalidate on visibility, focus and every 30 seconds while visible. Disconnection hides the workspace. Failed logout retains a retry path. Local HTTP cookies do not isolate ports. Only run trusted loopback services and protect the local account.

The dev server denies ambiguous paths, unexpected hosts, cross-origin calls, WebSockets and unapproved files before Vite handling. Only the exact Vite environment runtime file is exposed via /@fs. Local production allows known page paths with HTML Accept and specific built assets. It denies embedding and uses a same-origin CSP. The shell is public to the local browser. Private API data always requires server-side authorization.
Check Host at both listeners, including development WebSocket upgrades. Verify the browser Origin for mutations at the API even behind Vite. Restrict development proxying to the exact `/api/v1` path or its descendants at a fixed loopback destination. Reject ambiguous paths and prefix lookalikes. Deny unexpected hosts even when the dev server accepts IP literals by default. Do not expose the repository root, secrets, source data or provider keys through Vite or compiled assets.

In packaged mode expose only compiled public assets and the API through FastAPI. Test direct UI navigation, missing assets, forged Host/Origin, invalid session and CSRF, unknown API routes with HTML Accept headers, unsupported methods and unauthorized requests. No API response may fall through to index.html.

## Logging and storage
Safe error codes, request IDs, counts/timings only by default. Redact bearer tokens, URLs with secret query strings, prompts and post bodies. DB is not encrypted by default; document OS disk encryption options and access controls. Secrets separately stored. No mandatory telemetry; no automatic cloud inference. Export only permitted content; disclose local backup and shared export deletion limits.

## Public hosting gate (later)
Do not expose local dev server or Ollama port publicly. Before server/team mode: threat review, TLS reverse proxy, authentication (Argon2id for local passwords if used), session expiry, CSRF, workspace authorization, secure cookies, RBAC, rate limits, secrets management, backup restore and independent security tests. No multi-user claims before implementation.

## Security acceptance
Test blocked localhost/private URLs, redirects and IPv6, forged origins, oversized payloads, invalid IDs, prompt injection, CSV formulas, key redaction, deletion cascade, budget refusal and cancellation. Security failures block release. Publish disclosure instructions and SECURITY.md at repository root before public launch (this planning file is not a disclosure endpoint).
