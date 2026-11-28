import asyncio
import types

import main


class Request:
    def __init__(self, path, authorization=""):
        self.url = types.SimpleNamespace(path=path)
        self.headers = {"authorization": authorization}


async def _next(_request):
    return "NEXT"


def test_agent_worker_rejects_missing_and_wrong_cron_secrets(monkeypatch):
    monkeypatch.setenv("CRON_SECRET", "c" * 40)
    for header in ("", "Bearer wrong", "Basic " + "c" * 40):
        response = asyncio.run(main._x_extras_guard(Request("/cron/agent-worker", header), _next))
        assert response.status_code == 401


def test_agent_worker_runs_only_after_valid_cron_auth(monkeypatch):
    monkeypatch.setenv("CRON_SECRET", "c" * 40)
    monkeypatch.setattr(main, "_agent_ready", lambda: "deps")
    calls = []

    def run_pending(deps, limit):
        calls.append((deps, limit))
        return {"processed": 1}

    monkeypatch.setattr(main.cora_agent, "run_pending_tasks", run_pending)
    response = asyncio.run(main._x_extras_guard(
        Request("/cron/agent-worker", "Bearer " + "c" * 40), _next
    ))
    assert response.status_code == 200
    assert response.body == b'{"success":true,"processed":1}'
    assert calls == [("deps", 1)]


def test_digest_cron_requires_secret_and_runs_after_auth(monkeypatch):
    monkeypatch.setenv("CRON_SECRET", "d" * 40)
    calls = []
    monkeypatch.setattr(main, "build_and_store_digest", lambda: calls.append("digest"))

    denied = asyncio.run(main._x_extras_guard(Request("/cron/digest"), _next))
    assert denied.status_code == 401

    allowed = asyncio.run(main._x_extras_guard(
        Request("/cron/digest", "Bearer " + "d" * 40), _next
    ))
    assert allowed.status_code == 200
    assert calls == ["digest"]


def test_cloud_auth_middleware_exempts_cron_routes_for_their_own_guard(monkeypatch):
    monkeypatch.setattr(main, "CLOUD_MODE", True)
    monkeypatch.setattr(main, "SESSION_SECRET", "")
    monkeypatch.setattr(main, "ACCESS_PASSWORD", "")
    reached = []

    async def next_handler(_request):
        reached.append(True)
        return "cron-guard-handled"

    result = asyncio.run(main.protect_cloud_api(Request("/cron/agent-worker"), next_handler))
    assert result == "cron-guard-handled"
    assert reached == [True]


def test_real_asgi_middleware_chain_accepts_only_the_cron_secret(monkeypatch):
    from fastapi.testclient import TestClient

    monkeypatch.setattr(main, "CLOUD_MODE", True)
    monkeypatch.setattr(main, "ACCESS_PASSWORD", "")
    monkeypatch.setattr(main, "SESSION_SECRET", "")
    monkeypatch.setenv("CRON_SECRET", "z" * 40)
    monkeypatch.setattr(main, "_agent_ready", lambda: "deps")
    monkeypatch.setattr(main.cora_agent, "run_pending_tasks", lambda deps, limit: {"processed": 0})

    client = TestClient(main.app)
    denied = client.get("/cron/agent-worker")
    assert denied.status_code == 401
    accepted = client.get("/cron/agent-worker", headers={"Authorization": "Bearer " + "z" * 40})
    assert accepted.status_code == 200
    assert accepted.json() == {"success": True, "processed": 0}
