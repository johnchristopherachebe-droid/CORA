import asyncio
import types

import pytest
from fastapi import HTTPException

import main


class Request:
    def __init__(self, path="/chat", token=""):
        self.url = types.SimpleNamespace(path=path)
        self.headers = {"authorization": f"Bearer {token}" if token else ""}
        self.client = types.SimpleNamespace(host="127.0.0.1")


@pytest.fixture
def cloud_auth(monkeypatch):
    monkeypatch.setattr(main, "CLOUD_MODE", True)
    monkeypatch.setattr(main, "ACCESS_PASSWORD", "p" * 24)
    monkeypatch.setattr(main, "SESSION_SECRET", "")


def test_cloud_login_fails_closed_without_dedicated_session_secret(cloud_auth):
    with pytest.raises(HTTPException) as exc:
        main.auth_login(main.AuthLoginRequest(password="p" * 24))
    assert exc.value.status_code == 503
    assert "SESSION_SECRET" in exc.value.detail


def test_cloud_middleware_fails_closed_without_dedicated_session_secret(cloud_auth):
    async def next_handler(_request):
        return "should not be reached"

    response = asyncio.run(main.protect_cloud_api(Request(), next_handler))
    assert response.status_code == 503
    assert "SESSION_SECRET" in response.body.decode()


def test_cloud_session_tokens_are_not_signed_with_access_password(cloud_auth):
    assert main._session_key() == b""
    assert main._verify_session_token("1700000000.some_nonce_1234567890.signature") is False
    with pytest.raises(RuntimeError):
        main._issue_session_token()


def test_cloud_login_works_with_dedicated_session_secret(monkeypatch):
    monkeypatch.setattr(main, "CLOUD_MODE", True)
    monkeypatch.setattr(main, "ACCESS_PASSWORD", "p" * 24)
    monkeypatch.setattr(main, "SESSION_SECRET", "s" * 48)
    token = main.auth_login(main.AuthLoginRequest(password="p" * 24))["token"]
    assert main._verify_session_token(token) is True
