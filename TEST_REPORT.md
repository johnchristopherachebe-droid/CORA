# CORA Test Report — 28 November 2026

## Automated checks

| Check | Result |
|---|---|
| Python compilation (`python -m compileall -q .`) | PASS |
| Full pytest suite | PASS — 80 passed |
| Brain foundation | PASS — all 20 check groups |
| Phase 1 modules | PASS — memory ranking, atomic task leases, worker continuation and interrupted-planning recovery |
| Phase 1 integration | PASS — chat memory context, Brain context, model-assisted task routing, unique session tokens and cloud session fail-closed behaviour |
| Brain API | PASS |
| Extensions | PASS — 5 tests |
| Integrations and research | PASS |
| Command-first research | PASS |
| Connectors | PASS — 10 tests |
| UI upgrade | PASS — pink identity, wake phrase, foreground-only microphone listening, collapsible conversation transcript, memory controls, real task agenda, readiness panel and versioned static-only service-worker cache (v3) |
| Multi-model collaboration | PASS — agreement grouping, single-provider refusal and injection screening |
| Memory deduplication | PASS — high-confidence duplicate detection, contradiction preservation and review-only suggestions |
| Deployment readiness | PASS — environment blockers, DB probe, cloud/local mode and secret redaction |
| Provider router | PASS — Groq-to-Gemini HTTP failover, bearer headers, configured order, timeout, production model IDs, Gemini-first vision and Groq browser-search tool routing |
| Dynamic command replies | PASS — task/note/search/app/folder confirmations, cloud capability notices, completed-action responses and declined-action acknowledgements are generated from verified facts |
| Cron endpoint security | PASS — both scheduled endpoints reject missing/incorrect secrets; worker invocation is gated; real ASGI middleware-chain test passes |
| Cloud session signing | PASS — cloud login and protected routes fail closed without a dedicated 32+ character SESSION_SECRET; local compatibility retained |
| Cloud URL safety | PASS — rejects private/local hosts, credentials, invalid ports and non-web schemes |
| Google Calendar | PASS — read-only event listing, OAuth requirement, cancelled-event filtering and action audit |
| PostgreSQL pool | PASS — bounded pool size, connection timeout and database-target recreation |
| Packaging configuration | PASS — dependency manifest alignment, Python runtime, explicit FastAPI entrypoint, cron/function routes, and source archive secret/database/symlink exclusions and output-path safety |
| JavaScript syntax | PASS — all inline scripts in `public/index.html` and `public/brain.html`, plus `public/sw.js` |
| Configuration parsing | PASS — `vercel.json` JSON and `pyproject.toml` TOML |
| FastAPI smoke | PASS — local TestClient route and security-header checks |

## Changes covered

- Groq-first/Gemini-fallback default provider order.
- Dynamic model-generated command/action wording from verified facts; fixed text is retained for technical/security fallbacks rather than routine action conversation.
- Query-relevant local memory retrieval plus dashboard search/edit/category management.
- Independent multi-provider peer review on explicit cross-check requests. Provider agreement is not represented as factual proof.
- Request-goal faithfulness checks, strict task tool contracts and final deliverable synthesis.
- Read-only Google Calendar OAuth connector with separate scope/token configuration and action audit.
- Cloud URL safety validation for website-opening actions and search-result URLs.
- Atomic task leases, bounded worker continuation, stale planning recovery and sticky cancellation.
- Bounded per-instance PostgreSQL connection pooling with direct fallback marked as a readiness blocker.
- Current Groq/Gemini production model defaults and Gemini-first image routing.
- Protected cron worker, persistent login throttling, unique signed session tokens and security response headers.
- Deployment readiness probes and owner-only live AI provider connection checks.
- PDF, DOCX, XLSX and PPTX reader dependencies in both dependency manifests.
- Static-only service worker cache to prevent private API data from being stored in the app-shell cache.
- Voice listening pauses when the app is backgrounded and resumes only when the user returns; ElevenLabs errors no longer log raw exception text.
- Release packager and checklist: verifies required files and archive integrity while excluding `.env*` (except `.env.example`), local databases, backups and caches.

## Important limits of this report

- The sandbox runs Python 3.13 while this project is pinned to Python 3.12. The full tests passed on 3.13, but the release packager deliberately refuses to create an archive until the complete checks run under the target 3.12 runtime. The sandbox could not reach the package index and `psycopg` was not installed, so PostgreSQL was not exercised. The Groq SDK is not a runtime dependency (Groq uses the shared HTTPS adapter). The four document-reader modules were available locally, but a clean Vercel dependency installation was not performed.
- The strict release-packager CLI was tested to reject the wrong Python runtime before writing a certified release ZIP. A separate clean GitHub source-upload ZIP was created after the non-runtime checks passed; it is explicitly not production-certified. See `GITHUB_UPLOAD_NOTES.md`.
- The real FastAPI smoke used a local SQLite test database. It does not prove PostgreSQL schema compatibility against the user's production database.
- These checks do not establish live Groq/Gemini connectivity, external search reliability, Vercel Cron execution, Gmail OAuth, WhatsApp Business, Twilio, Home Assistant or a production Vercel deployment.
- Vercel deployment must be run with the required environment variables, and `/brain.html` → Deployment readiness must pass in the target project before the build is labelled deployment-ready.
- No GitHub push or production deployment was performed. Vercel was prepared by adding the protected `CRON_SECRET` variable for Production and Preview; its value remains stored in Vercel and is not included in this source archive. The new local source still requires upload to GitHub and a fresh Vercel build/live verification. The two standalone Phase 1 check scripts are named `phase1_modules_check.py` and `phase1_integration_check.py` so pytest does not import their deliberate dependency stubs into the unit-test process.
