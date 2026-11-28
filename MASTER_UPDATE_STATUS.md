# CORA Master Update — Delivery Status

This package builds on the supplied CORA project. It preserves the existing pink dashboard, Groq/Gemini provider routing, research workspace, memory, brain foundation, Builder workflows, and Vercel project configuration.

## Implemented in this build

- Command-first research with web, news, and video result tabs.
- Existing central agent, task planning/recovery, memory, knowledge review, brain version proposals, approval, evaluation, and rollback workflows.
- Groq provider integration (`GROQ_API_KEY`, `GROQ_MODEL`) and Gemini provider integration.
- Owner-authenticated, explicitly confirmed WhatsApp Business text sending.
- Owner-authenticated Home Assistant state reading and confirmed light/switch/scene controls over HTTPS.
- Gmail OAuth refresh-token flow for recent inbox metadata/snippets and owner-confirmed email sending. Full bodies and attachments are not downloaded.
- Twilio inbound voice receptionist endpoints with X-Twilio-Signature validation, clear AI disclosure, bounded speech turns, and no audio/transcript retention.
- Persistent action audit records that avoid storing email/message bodies and mask recipient identifiers.
- Integration status and dashboard controls for Gmail, WhatsApp, Home Assistant, and audit history.

## Required private configuration

Use Vercel Environment Variables or a private local `.env`; never commit secrets.

- AI: `GROQ_API_KEY`, optionally `GEMINI_API_KEY`, and `AI_BRAIN_ORDER=groq,gemini` (or your preferred order).
- Cloud persistence: `DATABASE_URL`, `CORA_ACCESS_PASSWORD`, and a random `SESSION_SECRET` of at least 32 characters.
- WhatsApp: `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`.
- Gmail: `EMAIL_OAUTH_CLIENT_ID`, `EMAIL_OAUTH_CLIENT_SECRET`, `EMAIL_OAUTH_REFRESH_TOKEN`; authorise only `gmail.readonly` and `gmail.send` scopes needed by the enabled features.
- Twilio: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`, `TWILIO_WEBHOOK_BASE_URL` (public HTTPS origin). Set the number's Voice webhook to `POST /webhooks/twilio/voice`.
- Home Assistant: `HOME_ASSISTANT_URL` (HTTPS) and `HOME_ASSISTANT_TOKEN`.

Credentials being present is not proof of live connectivity. Test each provider with a non-production account/number before enabling it for regular use. External sends and device changes require an authenticated owner session and explicit confirmation. Twilio call handling discloses AI identity and is not designed for emergencies.

## Platform capabilities that still require separate setup

- **iPhone:** native Shortcuts actions require creating/authorising Shortcuts on the iPhone and granting each iOS permission. A browser/PWA cannot bypass Apple's private app-data permissions.
- **Desktop:** a separately installed, paired local companion is required for local computer control. This package does not claim that a cloud-hosted web app can control an unpaired or powered-off computer.
- **Live services:** Gmail, Twilio, WhatsApp, Home Assistant, AI providers, PostgreSQL and Vercel production were not live-tested because private account credentials and deployment approval were not supplied in this build session.

## Verification performed

- `python -m py_compile main.py cora_*.py research_workspace.py` — passed.
- `tests/test_connectors.py` — 8 tests passed.
- `tests/phase1_modules_check.py` — passed.
- `tests/phase1_integration_check.py` — passed.
- `tests/test_brain_foundation.py` — 20 check groups passed.
- `tests/test_extensions.py` — 5 tests passed.
- `tests/test_brain_api.py` — passed.
- `tests/test_integrations_research.py` — passed.
- `tests/test_command_first_research.py` — passed.
- `tests/test_ui_upgrade.py` — passed.
- Inline JavaScript syntax checks for both dashboards — passed.
- At an early checkpoint, route registration was smoke-tested with a local Groq SDK stub. A later pass removed the SDK dependency entirely and repeated the real FastAPI smoke test without a provider SDK.

No GitHub push or Vercel deployment was performed. The supplied repository was not modified remotely.

## Master intelligence integration update — 28 November 2026

This continuation integrates the existing Brain, conversation and task systems more tightly rather than adding another standalone dashboard.

### Changes in this build

- Added `cora_orchestrator.py`, a model-assisted intent router. It classifies the current request using recent conversation context and routes tool-oriented work (including short natural-language requests such as “Research robotics”) into the existing bounded task runner. It does not execute tools or grant permissions.
- Kept the existing deterministic multi-step detector as a fast path; ambiguous or short requests use the model router. Invalid JSON, low confidence, unknown routes, or provider failures fail safely back to ordinary chat.
- Connected CORA's independent Brain to the normal `/chat` pathway. Deterministic skills and approved knowledge can now be supplied as verified reference context to the conversational model. Low-confidence, partial, unverified or unavailable brain results are not injected.
- Added dynamically generated, fact-constrained wording for memory save/list/suggestion/delete outcomes. The model is given verified operation facts and must return a structured response; a concise deterministic fallback remains for provider outages or malformed output so the UI can still report the operation honestly.
- Expanded recent conversational context passed to the normal chat model from 12 to 20 messages.
- Strengthened the personality instructions: no canned greetings, scripted emotional reactions or stock acknowledgements; responses should be generated from the live context, while remaining transparent that CORA is an AI.
- Preserved the existing pink orb, command-first research UI, Groq/Gemini provider router, connector approval boundaries and existing app structure.

### Verification performed in this build workspace

- Python compilation: PASS (`main.py`, root Brain modules, package modules, `research_workspace.py`).
- New request-router tests: PASS (5 cases covering short task routing, ordinary conversation, low-confidence fallback, malformed/unknown route rejection, and context passing).
- Brain foundation: PASS (20 check groups).
- Phase 1 modules: PASS.
- Phase 1 integration: PASS, including new checks that the deterministic Brain result is present in normal chat context and a short “Research robotics” request is routed into the task runner by model intent classification.
- Brain API: PASS.
- Extensions: PASS (5 tests).
- Integrations/research: PASS.
- Command-first research: PASS.
- Connectors: PASS (8 tests).
- UI upgrade: PASS.
- JavaScript inline syntax checks: PASS for `public/index.html` (4 scripts) and `public/brain.html` (1 script).

### Boundaries not represented as complete

- No new foundation model is trained; CORA orchestrates configured hosted/self-hosted models and her own structured knowledge/skills.
- Live Groq/Gemini API quality, external search quality, PostgreSQL, Gmail, Twilio, WhatsApp, Home Assistant and Vercel production were not tested with owner credentials in this workspace.
- Native iOS Shortcuts and a separately installed/paired desktop companion still require platform-specific setup and code beyond this web application.
- The initial request/resume-only limitation was addressed in the later areas 1–3 pass below with a bounded cron-backed worker; it is still not an always-on process and Vercel request time limits still apply.
- Code self-improvement remains a proposal/test/approval workflow, not autonomous production code modification or deployment.

No GitHub push or Vercel deployment was performed.

## Completion pass — 28 November 2026

### Corrections made against the newly supplied `Latest 2.zip`

- Reworked `_ensure_memory_schema()` to verify the schema on the active database connection rather than relying on a process-wide readiness flag. This prevents stale schema state when the configured database changes and keeps the migration idempotent.
- Corrected the CORA capability prompt. Gmail, WhatsApp Business, Home Assistant and Twilio are described as implemented connector code that still requires private credentials, permissions and live verification; they are no longer incorrectly described as wholly unbuilt. Native iPhone Shortcuts, a paired desktop companion, Google Calendar and native phone reminder synchronisation remained explicitly unbuilt at that earlier checkpoint; Google Calendar read-only support was added in the later completion pass.
- Corrected the integration test harness to bind its isolated test database consistently, initialise its schema, and avoid reusing a Brain instance bound to another test database.
- Restored the WhatsApp connector mock after the Brain API smoke test so it cannot leak into connector safety tests.
- Updated the WhatsApp connector tests to use isolated environment variables.
- Replaced deprecated naive UTC timestamp generation with timezone-aware UTC timestamps.

### Verification in this completion pass

- `python -m py_compile main.py cora_*.py research_workspace.py` — PASS.
- `pytest -q` — PASS, 22 passed.
- `python tests/test_brain_foundation.py` — PASS, all 20 check groups.
- `python tests/phase1_modules_check.py` — PASS, including task recovery, pause/resume and cancellation checks.
- `python tests/phase1_integration_check.py` — PASS, including legacy memory migration, chat/Brain integration, short task routing and REST endpoints.
- `python tests/test_brain_api.py` — PASS.

### Remaining work — not represented as complete

- Durable always-on workers and scheduled background execution beyond the current bounded request/resume task runner.
- Live Groq/Gemini, web search, PostgreSQL, Gmail, WhatsApp Business, Twilio, Home Assistant and production Vercel validation with owner-controlled credentials and deployment access.
- Native iPhone Shortcuts setup and a separately installed/paired desktop companion.
- Google Calendar event creation/modification, broader Contacts and cloud-storage integrations.
- A production-grade continuous voice loop with robust interruption and mobile background support.
- Broader autonomous multi-app workflows, richer source verification, and end-to-end monitoring.
- Full JARVIS interface redesign beyond the existing pink-orb dashboard; the current dashboard still contains conventional controls.
- A final real-device/mobile usability pass and production deployment review.

No GitHub push, Vercel deployment, external account connection, or production action was performed.


## Master upgrade areas 1–3 — integration completion pass — 28 November 2026

The following code-level work has now been integrated into the supplied repository. These are implementation updates, not a claim that every external service or hosted runtime has been live-tested.

### 1. Central intelligence and reasoning

- Groq remains first in the default provider order, with Gemini as the configured fallback when both credentials are present. An explicit `AI_BRAIN_ORDER` environment value continues to override the default.
- The request router now uses conversation context for short follow-ups while checking that a model-generated task goal remains faithful to the user's request. If the generated goal introduces an unrelated objective, CORA keeps the user's original wording.
- The task planner validates every proposed tool against an exact allow-list and per-tool input contract; unknown fields, nested payloads, missing required values and non-HTTPS page URLs are rejected before execution.
- Requests for comparisons, summaries, reports and other deliverables receive a final synthesis step, even if the planner omitted it.
- Existing independent Brain skill/approved-knowledge results remain connected to ordinary chat; low-confidence or unverified knowledge is not promoted as verified fact.

### 2. Autonomous task execution

- Task claiming is now atomic at the database level using a time-limited lease, preventing two concurrent requests from starting the same task under normal worker timing.
- Persisted `planned` and `paused` tasks can be resumed by a bounded background worker. The worker processes one task per invocation and reports progress without claiming the entire job is complete.
- Tasks interrupted after their initial planning row is stored can be detected after a two-minute stale threshold and replanned safely.
- Failed tasks remain in `needs_attention`; the worker does not silently retry them forever. The user must explicitly resume those tasks. Cancellation remains sticky.
- Added `/cron/agent-worker`, protected by `CRON_SECRET`, and a five-minute Vercel Cron schedule. Configure the same private `CRON_SECRET` in the deployment environment and keep `DATABASE_URL` persistent for durable task state.
- The worker remains bounded to fit the configured Vercel function time limit. It is durable scheduled continuation, not an always-on process or instant background execution.

### 3. Advanced memory

- Added local lexical relevance ranking using inverse-document-frequency weighting, query coverage, phrase matching, category relevance and a modest recency factor. It does not send private memories to an embedding provider.
- Normal chat and task planning now receive query-relevant memory context rather than relying exclusively on a newest-first or category-only dump. When no useful query match exists, CORA falls back to a compact grouped memory summary.
- Added `GET /memories/search?q=...` for ranked memory retrieval. Existing create, edit, list, suggestion and delete workflows remain available.
- Memory search returns matched terms and a relevance score to support inspection and testing. This is explainable lexical retrieval, not neural/vector semantic search.

### Verification for areas 1–3

- `python -m compileall -q .` — PASS.
- `pytest -q` — PASS, 23 tests (after this pass; rerun before packaging).
- `python tests/phase1_modules_check.py` — PASS, including relevant-memory ranking, atomic task leases, worker continuation and interrupted-planning recovery.
- `python tests/phase1_integration_check.py` — PASS, including ordinary chat context, Brain context and natural-language task routing.
- `python tests/test_brain_foundation.py` — PASS, all 20 check groups.
- `python tests/test_brain_api.py` — PASS.

### Dependencies and limits

- The background worker requires `CRON_SECRET`, persistent `DATABASE_URL` in cloud deployment, and a functioning Vercel Cron configuration. It has not been exercised on the user's live Vercel project.
- Groq/Gemini failover is code-configured; live provider failover and model quality require valid private keys and runtime testing.
- Memory retrieval remains local lexical ranking; embedding-based semantic retrieval and broad meaning-level paraphrase deduplication remain future work. High-confidence token-level duplicate prevention and a review-only duplicate panel were added in the later completion pass; no automatic merge is performed.
- A bounded, explicit multi-provider peer-review flow is now integrated into chat. It compares independent configured-provider answers and highlights disagreement; model consensus is not proof and independent primary-source fact-checking is not claimed.

No GitHub push, Vercel deployment, credential change or production action was performed.


## Master completion and deployment-hardening pass — 28 November 2026

This pass continues the remaining master upgrade areas by completing and integrating missing foundations, correcting deployment blockers, and strengthening the existing systems. It does not claim that external accounts are connected or that a live production deployment has been exercised.

### Intelligence, research and collaboration

- Added `cora_collaboration.py` and connected explicit cross-check / second-opinion requests in normal chat to independent configured model providers. Suspicious provider output is screened, agreement and numeric conflicts are surfaced, and a synthesis is produced. The result explicitly states that model agreement is not independent fact-checking.
- Kept the existing provider-independent cited research engine, web/news/video workspace, public-page reader, and Brain research history as the research/browser foundation.
- Added an owner-only live AI provider connection test endpoint. It makes a short test call to configured teacher providers and reports provider name, success, latency and safe error metadata only.

### Memory and user interface

- Added ranked memory search, edit, categorisation, deletion and review-only near-duplicate suggestions to the main dashboard. Very close reordered duplicates are prevented from being saved twice; contradictory statements are retained, and no suggested pair is automatically merged or deleted.
- Replaced sample weather and invented agenda entries with actual runtime information and saved tasks. The runtime panel explicitly distinguishes cloud-server metrics from the user's phone or computer.
- Fixed local dashboard sign-in gating: local mode no longer displays an unusable cloud password gate when no local owner password is configured; when a local owner password is configured, the sign-in gate is available for owner-only Brain controls.
- Corrected the service worker cache bug. It now caches only a small explicit list of static shell files, never API responses or private memory/task/history data. The cache version was bumped so older caches are replaced.

### Security and deployment

- Added a low-detail public `/health/ready` probe and an owner-only `/deployment/readiness` report. Checks cover AI provider configuration, database connectivity, cloud authentication secrets, cron secret, and document-reader availability. Secret values are never returned.
- Added per-login unique nonces to signed session tokens; legacy timestamp-only tokens are rejected. The cloud readiness gate requires a dedicated `SESSION_SECRET`.
- Added database-persisted failed-login rate limiting using a one-way hash of the client IP, with an in-memory fallback if the database is temporarily unavailable.
- Added security response headers and `Cache-Control: no-store` for API responses.
- Added PDF, DOCX, XLSX and PPTX readers to both dependency manifests so the advertised document formats are installed during deployment. Added the psycopg pool extra and a bounded per-instance PostgreSQL connection pool, with a direct-connection fallback that is explicitly reported as a readiness blocker.
- Made the FastAPI entrypoint explicit as `main:app` in `pyproject.toml`; aligned the Python dependency manifests; excluded test, docs, SQLite and bytecode artifacts from the Vercel function bundle.
- Changed the agent worker cron cadence to every 15 minutes, which avoids the five-minute cadence that is not compatible with Vercel Hobby cron frequency limits.
- Removed the hard dependency on the Groq Python SDK. Groq, Gemini and the other OpenAI-compatible providers now use the shared bounded HTTPS adapter, so a Gemini-only configuration does not fail at import time because the Groq SDK is absent.
- Added public URL validation for cloud website-opening actions and filtered unsafe schemes, credentials, local/private literal addresses and unusual ports from web search output.
- Added Africa/Lagos as the example timezone for scheduled briefings; deployments can override `CORA_TIMEZONE`.

### Verification performed

- `python -m compileall -q .` — PASS.
- `pytest -q` — PASS, 59 tests.
- Phase 1 modules and integration scripts — PASS.
- Brain foundation — PASS, all 20 check groups.
- Brain API, extensions, integrations/research, command-first research, connectors and UI checks — PASS.
- Inline JavaScript syntax checks for all main dashboard and Brain dashboard scripts — PASS.
- JSON and TOML parsing for `vercel.json` and `pyproject.toml` — PASS.
- Real FastAPI `TestClient` smoke checks — PASS without a provider SDK for static dashboard delivery, health, task/memory/system endpoints, login, owner-only readiness and provider-test routes. The sandbox did not have `psycopg` available, so live PostgreSQL was not exercised. The Groq SDK is no longer a runtime dependency; provider calls use the shared OpenAI-compatible HTTPS adapter. The four document-reader modules were available in the sandbox.
- HTTP security smoke checks — PASS for security headers, API no-store headers and database-backed hashed login throttling.

### Remaining external validation / deployment conditions

- The final Vercel environment must contain persistent PostgreSQL `DATABASE_URL`, `CORA_ACCESS_PASSWORD` (16+ characters), `SESSION_SECRET` (32+ characters), `CRON_SECRET` (32+ characters), and at least one provider key. For Groq-first/Gemini-fallback behaviour, configure both provider keys and `AI_BRAIN_ORDER=groq,gemini`.
- Vercel must install dependencies from the checked-in manifests. This workspace could not install external wheels because package-index networking was unavailable; document reader packages are declared but were not imported in this sandbox.
- Live Groq/Gemini API calls, PostgreSQL connectivity, Vercel Cron execution, Gmail OAuth, WhatsApp Business, Twilio and Home Assistant still require owner-controlled credentials and live tests.
- Google Calendar event creation/modification and native phone reminder synchronisation remain unimplemented. Native iOS Shortcuts and a separately installed/paired desktop companion remain platform-specific work.
- The bounded cron worker is scheduled continuation, not an always-on process. Browser voice still depends on browser support and foreground microphone permissions.
- No GitHub push, Vercel deployment, production migration or external account action was performed.

A deployment ZIP is intentionally not produced in this pass. The release readiness panel must pass in the target Vercel environment, and the live deployment must be smoke-tested before a package is labelled deployment-ready.


### Additional personal integration — Google Calendar read-only

- Added a separate Google OAuth refresh-token connector for the narrow `calendar.events.readonly` scope. It returns a bounded 1–30 day window of primary-calendar event summaries and excludes cancelled events.
- Added owner-authenticated `GET /connectors/calendar/events`, an action-audit record, integration readiness reporting, `.env.example` settings, and an Integrations panel in the Brain Control Centre.
- The connector cannot create, edit or delete calendar events. Calendar access still requires the owner to authorise the OAuth scope and configure the three private environment variables.
- Connector tests cover missing OAuth credentials, bounded event listing, cancelled-event filtering, and safe readiness reporting.


### Final security and connector verification additions

- Added Google Calendar read-only tests and an owner-authenticated API/audit test.
- Added URL validation tests for public website opening and search-result links; private/local addresses, userinfo, invalid ports and non-web schemes are rejected.
- Added Groq-to-Gemini HTTP failover tests that verify endpoint order, bearer headers and timeout configuration without making network calls.
- Added packaging manifest tests to ensure `requirements.txt` and `pyproject.toml` stay aligned, the explicit `main:app` entrypoint is set, document readers and PostgreSQL pool adapter are declared, and Vercel cron/function settings match the protected routes.
- The full pytest suite now reports 59 passing tests.


### Additional memory safeguards

- Added conservative near-identical memory deduplication using local token overlap only; contradictory or materially different statements are not auto-merged.
- Added `GET /memories/duplicates` and a dashboard review panel. It only suggests similar pairs and explicitly leaves all records untouched until the owner decides what to do.
- Added tests proving reworded duplicates are not stored twice, contradictions remain distinct, and review suggestions do not mutate stored memories.


### Serverless database connection management

- Added a bounded per-instance `psycopg_pool.ConnectionPool` for PostgreSQL requests, default maximum 4 connections and configurable through `CORA_DB_POOL_MAX` (1–10).
- The pool is keyed to the active `DATABASE_URL` and is recreated if the target changes. Transactions commit or roll back through the pool context.
- If `psycopg_pool` is missing, CORA falls back to direct connections for compatibility but the cloud readiness check fails until the pool dependency is installed. This avoids silently labelling an unpooled deployment ready.
- Updated both dependency manifests to `psycopg[pool,binary]` and added a bounded-pool unit test.


### Current provider model compatibility pass

- Updated the default Groq model from deprecated `llama-3.3-70b-versatile` to production `openai/gpt-oss-120b`.
- Updated Gemini defaults from legacy `gemini-2.5-flash` to stable `gemini-3.8-flash`.
- Image requests now prefer Gemini. Groq is skipped for images unless the owner explicitly configures `GROQ_VISION_MODEL`; the Qwen 3.8 27B option is documented as preview-only, not the production default.
- Repaired the legacy Groq browser-search route to keep using the documented Chat Completions `browser_search` tool interface with GPT-OSS, rather than requiring an unsupported provider path.
- Verified these model identifiers against the current official provider catalogues and changelog.


### Release hardening continuation — 28 November 2026

- Cloud session signing now fails closed if the dedicated `SESSION_SECRET` is absent or shorter than 32 characters. Cloud login returns a clear configuration error; protected API and Brain routes return service-unavailable rather than signing sessions with the access password. Local-mode password fallback remains for compatibility.
- Added regression tests for cloud login, API middleware and token signing with a missing session secret, plus successful cloud login when a dedicated secret is configured.
- Bumped the service-worker app-shell cache to `cora-shell-v3` so deployed clients do not retain an older shell cache after this release. The worker still caches only explicitly listed static shell assets, never private API responses.
- Full pytest suite: **64 passed**. Python compilation and all inline JavaScript syntax checks passed after these changes.
- Release is still not certified against the target Vercel project: no Vercel CLI/project binding, production PostgreSQL connection, provider credentials or live cron execution were available in this workspace. No deployment or GitHub push was made.


### Scheduled-worker authentication verification — 28 November 2026

- Added automated tests for both scheduled endpoints: missing, malformed and incorrect bearer credentials are rejected; valid `CRON_SECRET` authorises the bounded agent worker and digest handler.
- Added a real FastAPI/ASGI middleware-chain test proving the cloud session middleware correctly leaves cron paths to their dedicated cron-secret guard.
- Renamed the two standalone Phase 1 check scripts so pytest no longer imports their deliberate third-party dependency stubs into the shared test process. The scripts remain directly executable and their README/test-report references were updated.
- Full pytest suite: **69 passed**.


### Release packaging safeguards — 28 November 2026

- Hardened `.gitignore` to exclude all local `.env.*` files except `.env.example`, local databases, database sidecars/backups, Python caches, Vercel state and logs.
- Added `scripts/package_release.py`. It checks required release files, excludes secrets and local user databases, builds a deterministic source-only ZIP, skips symlinks, rejects output paths inside the source tree, and verifies archive integrity. It explicitly states that archive validity is not deployment certification.
- Added `RELEASE_CHECKLIST.md` separating source tests from live Vercel, PostgreSQL, provider, cron and device verification.
- Added packager exclusion and archive-verification tests. Full pytest suite: **72 passed**.


### Dynamic action conversation pass — 28 November 2026

- Converted local command confirmations and status replies (task/note creation, web search, app/folder opening, file search and system status) to model-generated wording grounded in explicit action facts.
- Added distinct response stages for completed, awaiting-confirmation, unavailable, failed and cancelled actions so CORA does not describe a proposed action as already executed.
- Converted post-execution action acknowledgements to dynamic wording based on the verified result. Added `/command/declined` so declining a confirmation also receives a model-generated acknowledgement; the endpoint explicitly records `executed: false` and performs no action.
- Added tests covering dynamic confirmation, missing task detail handoff to normal chat, cloud capability limits, completion wording and decline acknowledgement. Full pytest suite: **77 passed**.
- Fixed technical/security messages remain deterministic when a provider is unavailable or an operation is rejected; routine command conversation no longer relies on canned confirmation/decline sentences.


### Voice privacy and lifecycle hardening — 28 November 2026

- Browser microphone recognition now refuses to start while the page is hidden, stops the active recogniser on `visibilitychange` to background, and resumes only after the user returns to the foreground. The voice session preference remains intact, but the microphone is not deliberately kept active in the background.
- ElevenLabs failure logging now records only the exception type instead of raw exception text, reducing the chance of provider response/request fragments appearing in logs.
- UI regression assertions cover the foreground-only microphone lifecycle. Full pytest suite remains **79 passed**.


### Target-runtime release gate — 28 November 2026

- The source package is pinned to Python 3.12 (`requires-python = ">=3.12,<3.13"`). The current workspace only has Python 3.13.5, and outbound package-index access is unavailable, so I cannot install or run the exact target interpreter here.
- The release packager now refuses to write a ZIP unless it is running under Python 3.12 and all local test/JavaScript/configuration checks pass. A test proves the wrong-runtime refusal occurs before an archive is written.
- The packager was invoked in this workspace and correctly refused to produce an archive; no new ZIP was created. The 80-test suite still passes under Python 3.13, but this is not substituted for target-runtime verification.


### Voice-first interface refinement — 28 November 2026

- Reframed the main assistant area as a Voice & Command Console while preserving the pink CORA orb and existing holographic HUD panels.
- Moved the text transcript into a collapsed-by-default disclosure panel so the live core, voice controls and command dock remain primary; transcript history remains available and the existing JavaScript chat-log binding is preserved.
- Removed a duplicated hard-coded confirmation question from the browser prompt. CORA's model-generated confirmation is now the complete approval prompt.
- UI regression tests cover the transcript panel and absence of the duplicated canned question. Full pytest suite: **80 passed**.
