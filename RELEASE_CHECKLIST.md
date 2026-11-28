# CORA release checklist

This checklist separates a clean source archive from a verified production deployment.
A ZIP must never be described as production-ready merely because it can be opened or its tests pass.

## Source and build checks

- [ ] `python -m compileall -q .`
- [ ] `pytest -q`
- [ ] Run the standalone Phase 1 checks: `python tests/phase1_modules_check.py` and `python tests/phase1_integration_check.py`.
- [ ] Run Brain, connector, research, extension and UI checks listed in `TEST_REPORT.md`.
- [ ] Check every inline JavaScript block and `public/sw.js` with `node --check`.
- [ ] Parse `vercel.json` and `pyproject.toml`; confirm `main:app`, Python 3.12, and scheduled paths are valid.
- [ ] Build and inspect a source archive with `python scripts/package_release.py --output ../CORA-Master-Release.zip`. The CLI runs compile, pytest, standalone Phase 1, Brain, connector, research, extension, UI, JavaScript and configuration checks before it writes the ZIP.
- [ ] Confirm the archive contains no `.env` files, API keys, local SQLite databases, backups, or cache directories.

## Required Vercel production configuration

Set these directly in Vercel Project Settings → Environment Variables. Do not paste their values into chat or commit them.

- `DATABASE_URL`: persistent PostgreSQL connection string.
- `CORA_ACCESS_PASSWORD`: unique password of at least 16 characters.
- `SESSION_SECRET`: independent random secret of at least 32 characters.
- `CRON_SECRET`: independent random secret of at least 32 characters.
- `GROQ_API_KEY` and `GEMINI_API_KEY`: configure both for Groq-first/Gemini-fallback behaviour.
- `AI_BRAIN_ORDER=groq,gemini`.
- `CORA_TIMEZONE=Africa/Lagos` for Nigeria-local scheduled briefings.
- `CORA_DB_POOL_MAX=4` is optional; the default is 4.

Optional integrations require their own credentials, consent, scopes and live connection tests. A variable's presence alone does not prove its credential works.

## Live release gate

- [ ] Vercel build succeeds using the committed source and declared Python 3.12 runtime.
- [ ] `/health/ready` returns HTTP 200.
- [ ] Owner-only `/deployment/readiness` reports `ready: true` with no blockers.
- [ ] `/ai/test-connections` succeeds for the configured providers.
- [ ] Verify login, memory, conversation history, research persistence, Builder persistence and task persistence against PostgreSQL.
- [ ] Verify the cron worker and daily digest using Vercel's schedule logs and the configured `CRON_SECRET`.
- [ ] Verify the live UI on desktop and mobile, including the pink orb, microphone permissions, PWA install and offline shell behaviour.
- [ ] Review runtime errors after the release.

## Release policy

- A local test pass is not proof of PostgreSQL, provider, OAuth, cron or Vercel runtime connectivity.
- Do not deploy, promote, push to GitHub, or alter production environment variables without the owner's explicit instruction.
- If a live gate cannot be run, report it as unverified and do not label the release production-certified.
