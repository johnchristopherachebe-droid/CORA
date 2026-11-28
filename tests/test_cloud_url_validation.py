import pytest
import main
from fastapi import HTTPException


def test_cloud_open_website_accepts_public_https_only(monkeypatch):
    monkeypatch.setattr(main, "CLOUD_MODE", True)
    result = main.execute_action(main.ExecuteRequest(action={"type":"open_website", "url":"example.com"}, confirmed=True))
    assert result["success"] is True
    assert result["url"] == "https://example.com"


@pytest.mark.parametrize("url", [
    "file:///etc/passwd",
    "http://127.0.0.1/admin",
    "http://10.0.0.2/",
    "https://user:pass@example.com/",
    "https://example.com:444/",
    "https://example.local/",
    "https://example.com:bad/",
])
def test_cloud_open_website_rejects_unsafe_or_invalid_urls(monkeypatch, url):
    monkeypatch.setattr(main, "CLOUD_MODE", True)
    with pytest.raises(HTTPException) as exc:
        main.execute_action(main.ExecuteRequest(action={"type":"open_website", "url":url}, confirmed=True))
    assert exc.value.status_code == 400

@pytest.mark.parametrize("url,expected", [
    ("https://example.com/article", True),
    ("http://example.com:80/path", True),
    ("https://127.0.0.1/private", False),
    ("http://192.168.1.2/", False),
    ("https://user@example.com/", False),
    ("file:///tmp/a", False),
    ("https://host.internal/", False),
    ("https://example.com:9000/", False),
])
def test_search_result_urls_are_safe_to_display(url, expected):
    assert main._cv_safe_public_url(url) is expected
