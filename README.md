# CORA Cloud — Vercel deployment with Automatic AI Brain

This release preserves the Vercel FastAPI backend, dashboard, British/Deep/Calm browser voice, PostgreSQL memory, tasks, cloud Builder and login. It adds an automatic multi-provider AI router.

## What Automatic mode does

CORA checks the provider keys you configure and tries providers in the order in `AI_BRAIN_ORDER`. If a provider returns an error (for example, a rate limit, unavailable model or temporary outage), CORA tries the next configured provider. Provider keys are kept on the server; they are never sent to the dashboard.

**If `AI_BRAIN_ORDER` is not set, CORA tries Groq first and Gemini second.** Providers without a key are skipped. Set an explicit order such as `groq,gemini,cerebras,openrouter` to customise routing. Free quotas and model availability vary by provider and can change; automatic failover does not create unlimited free usage.

### Add provider keys in Vercel

Open **Vercel → CORA project → Settings → Environment Variables**. Add whichever keys you have:

- `GEMINI_API_KEY` — Google AI Studio: https://aistudio.google.com/app/apikey
- `GROQ_API_KEY` — Groq: https://console.groq.com/keys
- `CEREBRAS_API_KEY` — Cerebras: https://cloud.cerebras.ai/
- `OPENROUTER_API_KEY` — OpenRouter: https://openrouter.ai/keys

At least one provider key is required. To get automatic failover, configure two or more providers.

Optional routing settings:

- `AI_BRAIN_ORDER=groq,gemini,cerebras,openrouter`
- `GEMINI_CHAT_MODEL=gemini-3.8-flash`
- `GEMINI_BUILDER_MODEL=gemini-3.8-flash`
- `GEMINI_VISION_MODEL=gemini-3.8-flash`
- `GROQ_MODEL=openai/gpt-oss-120b`
- `GROQ_BUILDER_MODEL=openai/gpt-oss-120b`
- Groq image fallback is disabled unless you explicitly set `GROQ_VISION_MODEL` to a Groq multimodal model; Qwen 3.8 27B is preview-only and is not the production default.
- `CEREBRAS_MODEL=gpt-oss-120b`
- `OPENROUTER_MODEL=openai/gpt-oss-120b:free`

Model IDs are defaults, not guarantees. Check the [Groq supported-model catalogue](https://console.groq.com/docs/models), [Groq model changelog](https://console.groq.com/docs/changelog) and [Gemini API model catalogue](https://ai.google.dev/gemini-api/docs/models) before pinning future models. You can override task-specific models with variables such as `CEREBRAS_BUILDER_MODEL` or `OPENROUTER_VISION_MODEL`.

**Research note:** CORA's cited research engine uses provider-independent web search and page reading, then asks the configured model router to synthesise the collected sources. The older provider-specific browser tool remains an optional route, not a requirement for the main research workspace.

## Deploy or update on Vercel

1. Extract this ZIP.
2. Replace the files in your existing private GitHub repository with these files. Keep the directory structure intact.
3. Do not upload `.env`, `jarvis_memory.db`, database backups or API keys.
4. In Vercel, add the required environment variables from `.env.example`: persistent, preferably pooled PostgreSQL `DATABASE_URL` and `CORA_DB_POOL_MAX` (default 4), `CORA_ACCESS_PASSWORD` (16+ characters), `SESSION_SECRET` (32+ random characters), `CRON_SECRET` (32+ random characters), and at least one AI provider key. For the intended Groq-first/Gemini-fallback setup, configure both `GROQ_API_KEY` and `GEMINI_API_KEY`.
5. Set `AI_BRAIN_ORDER=groq,gemini` unless you have a reason to change it. Set `CORA_TIMEZONE` to the timezone used for scheduled briefings.
6. Ensure the Vercel project uses Python 3.12 and redeploy from the project root so `requirements.txt`, `pyproject.toml`, `main.py`, `public/` and `vercel.json` are included.
7. After deployment, sign in, open `/brain.html`, run **Deployment readiness**, and run **Test AI provider connections**. Do not treat a successful build as proof that the database, AI providers or third-party connectors are live.


## Phase 1 upgrade: intelligence foundation

**Personality.** CORA speaks in the first person in natural British English, never calls you "Sir", is honest about what she cannot do yet, and applies this everywhere (chat, research, morning briefing, skills). Routine command confirmations and action acknowledgements are generated from verified operation facts rather than fixed conversational templates; deterministic wording is reserved for technical and security fallbacks.

**Structured memory.** Memories now have categories: project, preference, decision, person, fact, general. Existing memories are kept (they become "general").
- Chat: `remember project: ...`, `remember that I prefer ...` (category is guessed if you do not give one), `what do you remember`, `what should you remember` (she suggests; you decide), `forget memory 12`.
- API: `GET /memories?category=project`, `POST /memories`, `PATCH /memories/{id}`, `GET /memories/suggest`, `DELETE /memories/{id}`.
- Passwords, API keys and card numbers are refused. Nothing is saved without you asking.

**Plan, act, verify, report.** Ask in plain language, for example *"Research five AI companies, compare their services and prepare a report."* CORA plans up to 8 steps, runs them with her tools, checks each result, tries one different approach if a step fails, and reports honestly.
- Tools: web research (cited), web search, read a public page, recall memory, list/add tasks, save a note, draft text. She cannot send messages, spend money, delete anything or touch a device.
- Verification: tasks and notes are checked by reading them back from the database; research and drafts get a second model check, and are marked "unchecked" if that check is unavailable.
- Safety: the plan is made once from your request only. Text found on web pages or documents is treated as data and can never add steps.
- Say `how's my task going`, `continue my task`, or `stop` in chat. API: `POST /agent/tasks`, `GET /agent/tasks`, `GET /agent/tasks/{id}`, `POST /agent/tasks/{id}/run|resume|cancel`, and `POST /agent/stop-all` (emergency stop).
- Vercel stops a request at the configured function limit. Long jobs persist their progress and can continue through the protected, scheduled `/cron/agent-worker` endpoint when `DATABASE_URL` and `CRON_SECRET` are configured. This is scheduled continuation, not an always-on worker.

**Security.** Cloud login tokens use a dedicated `SESSION_SECRET` and a unique nonce per login. Cloud login and protected routes fail closed unless this dedicated secret is at least 32 characters; the access password is never used as a cloud session-signing fallback. Cloud readiness checks enforce this requirement. Failed-login rate limiting is persisted in the database when it is reachable, with an in-memory fallback for database outages.

**Code layout.** Shared logic is separated into focused modules such as `cora_persona.py`, `cora_memory.py`, `cora_agent.py`, `cora_collaboration.py`, `cora_deployment.py`, the Brain modules and `research_workspace.py`. `main.py` remains the FastAPI composition layer and still contains some legacy application routes that can be modularised in a later refactor.

**Tests.** `python tests/phase1_modules_check.py` and `python tests/phase1_integration_check.py` (see `TEST_REPORT.md` for what they do and do not prove).

## Existing services preserved

- FastAPI cloud API and dashboard in one Vercel project.
- Groq integration retained as one provider.
- British English / deep / calm browser voice UI and CORA / Hey CORA wake-word flow.
- PostgreSQL persistence for chat history, memories, tasks, notes and Builder files.
- Private password login and expiring session token.
- Builder preview/apply/test/fix workflows.
- Document analysis for TXT, Markdown, CSV, JSON, PDF, DOCX, XLSX and PPTX (the corresponding reader packages are included in the deployment dependencies), vision and cited research.

## Important limitations

- Browser voice depends on the browser and device. iOS may suspend listening when Safari is backgrounded or the phone is locked.
- Vercel functions are request-based, not a permanently running desktop process.
- CORA cannot directly control a laptop that is switched off. Local device control requires a separately running, explicitly paired local agent.
- AI provider quotas, model names, feature support and free tiers can change. A provider may be skipped for a task it does not support.

## Local testing

Install Python 3.12 and dependencies:

```bash
py -m pip install -r requirements.txt
```

Create a private `.env` from `.env.example`, add at least one API key and your database settings, then run:

```bash
py -m uvicorn main:app --reload --port 8001
```

Open `http://127.0.0.1:8001/`.

Do not commit `.env` to GitHub.

## Brain Control Centre (integrated)

Open `/brain.html` after signing in to the main dashboard. It provides the integrated Brain overview, independent-answer mode, source/video research tabs, knowledge review, learning runs, proposal testing/approval, version history/rollback and evaluation.

The Brain API is protected by the same signed CORA session and requires `CORA_ACCESS_PASSWORD` (16+ characters) and `SESSION_SECRET` (32+ characters):

- `GET /brain/overview`, `POST /brain/answer`
- `POST /brain/learn`, `POST /brain/teach`
- `GET /brain/knowledge`, `GET /brain/knowledge/{id}`
- `GET /brain/proposals`, `POST /brain/proposals/{id}/test|approve|reject`
- `GET /brain/versions`, `POST /brain/versions/{id}/rollback`
- `GET|POST /brain/evaluation/questions`, `POST /brain/evaluation/run`
- `GET /brain/audit`, `POST /brain/consolidate/preview|apply`
- `GET|POST /brain/research`, `GET /brain/research/{session_id}`

The Brain Foundation is a versioned knowledge system, not a trained replacement language model. It can use configured providers as teachers, but their responses remain untrusted candidates until reviewed and promoted. Its independent reasoning and benchmark scoring are heuristic/lexical, not equivalent to a frontier model. Research sessions use the configured PostgreSQL database when `DATABASE_URL` is set; local installs use SQLite. A Vercel deployment without `DATABASE_URL` is not ready: core persistent endpoints return service-unavailable responses. The research workspace has an ephemeral `/tmp` fallback for limited local operation, but that data is not durable across serverless instance replacement. The Research tab lists saved sessions and lets you reopen them; each session separates overview, sources and videos. Video discovery is a YouTube-filtered public search result, not a guaranteed video transcript or quality check.

### Self-upgrade safety

The `upgrade_manager.py` module is included as an isolated-workspace proposal framework. It is deliberately **not connected to a production-code apply endpoint**. CORA can be extended to prepare diffs and run sandboxed tests, but production code must not be overwritten by a model response or by a client-supplied `approved=true` flag. This release does not claim autonomous self-modification or deployment.

### Tests

Run from the project root:

```bash
python -m py_compile main.py cora_*.py research_workspace.py
python tests/phase1_modules_check.py
python tests/phase1_integration_check.py
python tests/test_brain_foundation.py
python tests/test_extensions.py
python tests/test_brain_api.py
```


## Integrated upgrade additions (November 2026)

- **Voice wake phrase:** the browser voice standby now activates on “CORA” (and accepts “Hey CORA”). Listening remains opt-in; browser/device support and microphone permission are required.
- **First-person UI copy:** user-facing dashboard responses and confirmation prompts no longer address the user as “Sir”; CORA's visible status copy uses first-person language.
- **Research persistence:** research sessions use the configured PostgreSQL database when `DATABASE_URL` is present. Local installs continue to use a local SQLite file. A Vercel deployment without `DATABASE_URL` is not ready; the research workspace may use an ephemeral `/tmp` fallback, but it is not durable and core persistent endpoints remain unavailable.
- **Integration readiness centre:** `/brain.html` includes an Integrations tab and authenticated `GET /integrations/status`. It reports setup requirements without exposing secrets. Gmail, read-only Google Calendar, WhatsApp Business, Home Assistant and Twilio have permission-gated connector code; each still needs provider credentials, consent and live testing. Desktop companion and native iPhone actions remain platform setup items.
- **Security:** readiness reporting never returns credential values. Existing approval boundaries for Builder actions and brain knowledge changes remain in place.

Optional integration environment-variable names are listed in `.env.example`. Adding credentials alone does not activate an integration or prove that a provider connection works. Do not add secrets to source control.

### Tests added

Run `python tests/test_integrations_research.py` to check credential redaction, readiness status, research-session persistence across workspace restart, and filtering of unsafe source URLs.


## Mobile app shell and CORA voice wake phrase

The main dashboard now uses CORA's dark pink visual identity and includes a Progressive Web App manifest, icons and a conservative service worker for the static app shell. On supported browsers, use the browser's install/add-to-home-screen option. On iPhone, use Safari's Share → Add to Home Screen. This does not grant native iOS access to messages, contacts, calendar, microphone in the background, or other private app data.

Voice standby is opt-in. With microphone permission and a supported browser, the listener recognises “CORA” and “Hey CORA” to begin a session. Browser speech recognition is not a dedicated offline wake-word engine and may stop when the browser is backgrounded or the device is locked. The user can stop the session from the dashboard.


## Command-first research workspace

CORA can now start a combined search directly from ordinary chat text or the search field. Phrases such as “search the web for…”, “look up…”, “research…”, “google…” and “find videos about…” are routed to a unified search endpoint without requiring a separate Search or Research button. The endpoint requests web pages, news and YouTube results concurrently. CORA presents them in Overview, Web, News and Videos tabs; supported YouTube links are embedded using the privacy-enhanced youtube-nocookie player, with an external link retained.

The main chat form can be submitted by pressing Enter, and the separate search action buttons are removed from the research panel. Essential controls remain for sign-in, voice permissions/session management and stopping speech. This is an in-app tabbed research workspace; it does not silently open uncontrolled browser tabs or bypass browser popup protections.

Run `python tests/test_command_first_research.py` for static checks covering the concurrent endpoint wiring, automatic search intent routing, tabbed result views and video embedding.

## Owner-confirmed connectors and action audit

The latest update adds two live, explicitly confirmed connector adapters:

- **WhatsApp Business Cloud API:** `POST /connectors/whatsapp/send` sends a text message only when the authenticated owner supplies `confirmed: true`. Configure `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, and optionally `WHATSAPP_GRAPH_API_VERSION`.
- **Home Assistant:** `GET /connectors/home-assistant/states` reads a limited list of entity states. `POST /connectors/home-assistant/service` supports only `light`, `switch`, and `scene` services on matching entity IDs, and requires `confirmed: true`. Configure `HOME_ASSISTANT_URL` (HTTPS) and `HOME_ASSISTANT_TOKEN`.
- **Action audit:** `GET /operations/audit` shows recent connector actions. WhatsApp message bodies are deliberately not stored; phone numbers are masked in the audit.

These endpoints require an authenticated CORA owner session, including local deployments. A model response or natural-language plan cannot trigger these external actions by itself. Each action needs an explicit owner confirmation. Credentials must be stored in deployment environment variables, never in source code or chat. The integration status endpoint reports configuration, not verified connectivity.

## Provider naming

CORA uses **Groq** (`GROQ_API_KEY`, `GROQ_MODEL`) and Gemini. Both are called through their OpenAI-compatible HTTPS endpoints, so a provider-specific Python SDK is not required.

## Remaining external setup

Twilio receptionist webhooks and email/calendar OAuth still require provider-specific credentials and consent. Native iOS Shortcuts actions and a separately paired desktop companion require platform-specific setup and installation. The web app cannot independently access private iPhone data or control a desktop that has not installed and paired a local companion.


## Gmail and Twilio receptionist connectors

### Gmail

Configure `EMAIL_OAUTH_CLIENT_ID`, `EMAIL_OAUTH_CLIENT_SECRET`, and `EMAIL_OAUTH_REFRESH_TOKEN` from a Google OAuth client authorised by the mailbox owner. Grant only the Gmail scopes required for the selected operations (`gmail.readonly` for recent inbox metadata and `gmail.send` for sending). The refresh token must be stored in private environment settings, never committed.

### Google Calendar (read-only)

Configure `CALENDAR_OAUTH_CLIENT_ID`, `CALENDAR_OAUTH_CLIENT_SECRET`, and `CALENDAR_OAUTH_REFRESH_TOKEN` using a separately authorised Google OAuth grant with the narrow `https://www.googleapis.com/auth/calendar.events.readonly` scope. `GET /connectors/calendar/events?days=7&limit=40` returns bounded event summaries from the primary calendar. The connector cannot create, edit or delete events. Calendar access is owner-session protected and reads are recorded in the action audit.

- `GET /connectors/email/recent?limit=10` returns sender, subject, date, unread state and a short provider snippet. It does not fetch full message bodies or attachments.
- `POST /connectors/email/send` requires an authenticated owner session and JSON `{"to":"person@example.com","subject":"...","body":"...","confirmed":true}`. Without `confirmed: true`, it returns HTTP 428.

### Twilio AI receptionist

Configure `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`, and `TWILIO_WEBHOOK_BASE_URL` (the public HTTPS origin, without a trailing slash). Set the Twilio phone number's Voice webhook to `POST https://your-domain/webhooks/twilio/voice`. CORA validates `X-Twilio-Signature` on both webhook routes. The first message clearly identifies CORA as an AI receptionist; speech turns are limited, responses are short, and call audio/transcripts are not retained. The flow does not make bookings, send messages, or perform transactions. It is a basic conversational receptionist, not a replacement for a staffed emergency or support line.

Twilio webhook signatures are validated against the configured public URL. If the public hostname or path differs from `TWILIO_WEBHOOK_BASE_URL`, the provider request is rejected. Test with a Twilio test number before forwarding a production number. Calls and speech processing may incur provider charges.

### What still needs external setup

The code does not grant CORA native iOS permissions or remote desktop control. iPhone actions still require Apple Shortcuts and user-granted permissions. Desktop control requires a separately installed and paired local companion; no always-on remote desktop daemon is included. No external service can be live-tested without the owner's provider credentials, consent and endpoint configuration. Do not paste API secrets into chat or commit them to Git.

## Durable agent continuation (areas 1–3 upgrade)

CORA can persist a task plan and continue paused work through the protected `/cron/agent-worker` endpoint. In Vercel, configure:

- `DATABASE_URL` pointing to a persistent PostgreSQL database (use the provider's pooled connection URL where available).
- `CORA_DB_POOL_MAX` between 1 and 10; the default per-instance pool size is 4.
- `CRON_SECRET` as a long random secret. Vercel Cron sends it as `Authorization: Bearer <CRON_SECRET>`.
- Keep the `/cron/agent-worker` entry in `vercel.json`; the current schedule runs every 15 minutes and processes one task chunk per invocation. This cadence is compatible with Vercel Hobby cron frequency limits; check your plan's current limits before changing it.

The worker automatically continues only `planned` and `paused` tasks. A task that fails verification moves to `needs_attention` and requires an explicit user resume. Cancellation is sticky. This is scheduled durable continuation, not a permanently running background process; it depends on Vercel Cron and persistent database availability.

## Query-relevant memory

`GET /memories/search?q=<text>&limit=12` returns ranked memories with relevance scores and matched terms. The ranking is local lexical retrieval (IDF, query coverage, phrase and recency signals); it does not transmit private memory content to an embedding provider. Normal chat and task planning use relevant memories when a query is available, with a compact grouped fallback when no match is found.


## Release readiness and final verification

See `RELEASE_CHECKLIST.md` for the complete source, Vercel configuration, live verification and release gates. Use `python scripts/package_release.py --output ../CORA-Master-Release.zip` only after the checks are complete; the packager runs the local release checks first and excludes environment secrets and local database files.

The owner-only **Deployment readiness** panel in `/brain.html` checks:

- At least one configured AI provider (and warns when only one is available).
- A reachable application database and the bounded `psycopg_pool` connection pool; cloud deployments require persistent PostgreSQL through `DATABASE_URL`.
- Cloud access password, dedicated session signing secret and cron secret lengths.
- The PDF, Word, Excel and PowerPoint document reader packages.

`GET /health/ready` is a low-detail platform health probe. `GET /deployment/readiness` returns detailed checks only after owner authentication. `POST /ai/test-connections` performs explicit, small test requests to configured learning providers; it does not expose keys or provider response content.

Before production release, run the complete checks listed in `TEST_REPORT.md`, then run the readiness panel after deployment. A green code test cannot prove that an external account is authorised or that a third-party API will remain available. Configure credentials directly in Vercel; never paste them into chat or commit them.

## Multi-model review and memory management

- Ask CORA to **cross-check this** or **get a second opinion from multiple models** to request an independent Groq/Gemini (and other configured teacher) comparison. CORA screens suspicious provider output, compares agreement and conflicts, then synthesises the results. Model agreement is explicitly not presented as proof and is not a substitute for primary-source fact-checking.
- The main dashboard memory panel supports ranked search, editing, categorisation, deletion and review-only near-duplicate suggestions; CORA does not merge or delete similar memories automatically. `/memories/search` uses explainable local lexical ranking and does not send private memory text to an embedding provider.
- The main dashboard no longer displays sample weather or invented agenda entries. Runtime metrics and agenda items are drawn from the actual CORA server and saved tasks.
