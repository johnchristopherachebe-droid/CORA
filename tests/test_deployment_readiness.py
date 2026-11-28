import cora_deployment


def _modules(value=True):
    return {"pypdf": value, "docx": value, "openpyxl": value, "pptx": value, "psycopg_pool": value}


def _cloud_env():
    return {
        "AI_BRAIN_ORDER": "groq,gemini",
        "GROQ_API_KEY": "configured-but-never-returned",
        "GEMINI_API_KEY": "configured-but-never-returned",
        "DATABASE_URL": "postgresql://redacted",
        "CORA_ACCESS_PASSWORD": "a" * 24,
        "SESSION_SECRET": "b" * 48,
        "CRON_SECRET": "c" * 48,
    }


def test_cloud_readiness_requires_live_db_probe_and_strong_secrets():
    env = _cloud_env()
    report = cora_deployment.inspect_readiness(env, cloud_mode=True,
        database_probe=lambda: True, document_modules=_modules())
    assert report["ready"] is True
    assert report["blockers"] == []
    assert report["configured_ai_providers"] == ["groq", "gemini"]
    assert "configured-but-never-returned" not in repr(report)


def test_cloud_readiness_reports_missing_requirements_without_secret_values():
    report = cora_deployment.inspect_readiness({}, cloud_mode=True,
        database_probe=lambda: False, document_modules=_modules(False))
    assert report["ready"] is False
    assert set(report["blockers"]) == {
        "ai_provider_configured", "database_configured", "database_connection", "database_pool",
        "access_password", "session_secret", "cron_secret", "document_readers"
    }
    assert "" not in report["blockers"]


def test_local_mode_does_not_require_cloud_auth_or_cron_secrets():
    report = cora_deployment.inspect_readiness(
        {"GEMINI_API_KEY": "x"}, cloud_mode=False,
        database_probe=lambda: True, document_modules=_modules())
    assert report["ready"] is True
    assert report["blockers"] == []


def test_anthropic_only_counts_when_selected_in_provider_order():
    env = {"ANTHROPIC_API_KEY": "x", "AI_BRAIN_ORDER": "anthropic"}
    good = cora_deployment.inspect_readiness(env, cloud_mode=False,
        database_probe=lambda: True, document_modules=_modules())
    assert good["checks"]["ai_provider_configured"]["ok"] is True
    env["AI_BRAIN_ORDER"] = "groq"
    ignored = cora_deployment.inspect_readiness(env, cloud_mode=False,
        database_probe=lambda: True, document_modules=_modules())
    assert ignored["checks"]["ai_provider_configured"]["ok"] is False


def test_provider_key_not_in_configured_order_does_not_count_as_ready():
    env = {"AI_BRAIN_ORDER": "gemini", "GROQ_API_KEY": "present-but-not-selected"}
    report = cora_deployment.inspect_readiness(env, cloud_mode=False,
        database_probe=lambda: True, document_modules=_modules())
    assert report["checks"]["ai_provider_configured"]["ok"] is False
    assert report["configured_ai_providers"] == []
