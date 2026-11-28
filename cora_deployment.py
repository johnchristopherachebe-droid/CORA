"""Deployment readiness checks for CORA.

This module never reads or returns secret values. It distinguishes a variable being
present from a dependency actually working, and is deliberately safe to expose via
health diagnostics.
"""
from __future__ import annotations

from typing import Callable, Mapping

_PROVIDER_KEYS = {
    "groq": "GROQ_API_KEY",
    "gemini": "GEMINI_API_KEY",
    "cerebras": "CEREBRAS_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
}


def inspect_readiness(
    env: Mapping[str, str],
    *,
    cloud_mode: bool,
    database_probe: Callable[[], bool] | None = None,
    document_modules: Mapping[str, bool] | None = None,
) -> dict:
    """Return checks, blockers and warnings without ever returning credentials."""
    order = [part.strip().lower() for part in env.get("AI_BRAIN_ORDER", "groq,gemini").split(",") if part.strip()]
    configured = [name for name in order if name in _PROVIDER_KEYS and env.get(_PROVIDER_KEYS[name], "").strip()]
    anthropic = bool(env.get("ANTHROPIC_API_KEY", "").strip() and any(x in {"anthropic", "claude"} for x in order))
    provider_ok = bool(configured or anthropic)
    db_configured = bool(env.get("DATABASE_URL", "").strip()) if cloud_mode else True
    db_ok = bool(database_probe()) if database_probe else False
    password_ok = len(env.get("CORA_ACCESS_PASSWORD", "").strip()) >= 16
    session_ok = len(env.get("SESSION_SECRET", "").strip()) >= 32
    cron_ok = len(env.get("CRON_SECRET", "").strip()) >= 32
    modules = dict(document_modules or {})
    docs_ok = all(modules.get(name, False) for name in ("pypdf", "docx", "openpyxl", "pptx")) if modules else True
    pool_ok = modules.get("psycopg_pool", not cloud_mode) if modules else True

    checks = {
        "ai_provider_configured": {"ok": provider_ok, "required": True, "detail": "At least one supported AI provider is configured." if provider_ok else "Configure GROQ_API_KEY, GEMINI_API_KEY, or another supported provider."},
        "database_configured": {"ok": db_configured, "required": cloud_mode, "detail": "Persistent database URL is present." if db_configured else "Set DATABASE_URL to a persistent PostgreSQL database."},
        "database_connection": {"ok": db_ok, "required": True, "detail": "The application database answered a test query." if db_ok else "The configured application database could not be verified."},
        "database_pool": {"ok": pool_ok if cloud_mode else True, "required": cloud_mode, "detail": "The PostgreSQL connection pool is available." if pool_ok else "Install psycopg with the pool extra so serverless requests can reuse bounded database connections."},
        "access_password": {"ok": password_ok if cloud_mode else True, "required": cloud_mode, "detail": "Cloud access password meets the minimum length." if password_ok else ("Set CORA_ACCESS_PASSWORD to at least 16 characters." if cloud_mode else "Not required for local mode.")},
        "session_secret": {"ok": session_ok if cloud_mode else True, "required": cloud_mode, "detail": "Dedicated session signing secret is configured." if session_ok else ("Set SESSION_SECRET to a random value of at least 32 characters." if cloud_mode else "Not required for local mode.")},
        "cron_secret": {"ok": cron_ok if cloud_mode else True, "required": cloud_mode, "detail": "Scheduled endpoints have a strong shared secret." if cron_ok else ("Set CRON_SECRET to a random value of at least 32 characters." if cloud_mode else "Not required for local mode.")},
        "document_readers": {"ok": docs_ok, "required": True, "detail": "PDF, Word, Excel and PowerPoint readers are available." if docs_ok else "Install all document readers: pypdf, python-docx, openpyxl and python-pptx."},
    }
    blockers = [name for name, item in checks.items() if item["required"] and not item["ok"]]
    warnings = []
    if provider_ok and len(configured) + int(anthropic) < 2:
        warnings.append("Only one AI provider is configured; automatic provider failover will be limited.")
    if cloud_mode and not env.get("CORA_TIMEZONE", "").strip():
        warnings.append("CORA_TIMEZONE is not set; scheduled briefings use UTC.")
    return {
        "ready": not blockers,
        "mode": "cloud" if cloud_mode else "local",
        "checks": checks,
        "blockers": blockers,
        "warnings": warnings,
        "configured_ai_providers": configured + ([name for name in order if name in {"anthropic", "claude"}] if anthropic else []),
    }
