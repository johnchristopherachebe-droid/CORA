import io
import json
from urllib.error import HTTPError

import main


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self):
        return json.dumps(self.payload).encode()


def _payload(text):
    return {"choices": [{"message": {"content": text}}], "usage": {"total_tokens": 9}}


def test_provider_router_uses_groq_then_falls_back_to_gemini(monkeypatch):
    monkeypatch.setenv("AI_BRAIN_ORDER", "groq,gemini")
    monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
    calls = []
    def fake_urlopen(request, timeout=0):
        calls.append((request.full_url, request.get_header("Authorization"), timeout))
        if "api.groq.com" in request.full_url:
            raise HTTPError(request.full_url, 429, "rate limited", {}, io.BytesIO(b"quota"))
        return FakeResponse(_payload("Gemini fallback answer"))
    monkeypatch.setattr(main, "urlopen", fake_urlopen)
    result = main._x_router_create(main._CompletionRouter(), model="cora-test", messages=[{"role":"user","content":"hello"}])
    assert result.choices[0].message.content == "Gemini fallback answer"
    assert len(calls) == 2
    assert "api.groq.com" in calls[0][0]
    assert "generativelanguage.googleapis.com" in calls[1][0]
    assert calls[0][1] == "Bearer test-groq-key"
    assert calls[1][1] == "Bearer test-gemini-key"
    assert all(3 <= call[2] <= 25 for call in calls)
    assert sum(call[2] for call in calls) <= 50


def test_default_provider_order_is_groq_then_gemini(monkeypatch):
    monkeypatch.delenv("AI_BRAIN_ORDER", raising=False)
    monkeypatch.setenv("GROQ_API_KEY", "g")
    monkeypatch.setenv("GEMINI_API_KEY", "m")
    assert main.configured_ai_providers() == ["groq", "gemini"]



def test_groq_browser_search_uses_chat_completions_with_supported_tool(monkeypatch):
    monkeypatch.setenv("AI_BRAIN_ORDER", "groq,gemini")
    monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
    calls = []
    def fake_urlopen(request, timeout=0):
        calls.append((request.full_url, json.loads(request.data.decode()), timeout))
        return FakeResponse(_payload("Research answer with source references."))
    monkeypatch.setattr(main, "urlopen", fake_urlopen)
    result = main._x_router_create(main._CompletionRouter(), model="openai/gpt-oss-120b",
        messages=[{"role":"system","content":"Research carefully."},{"role":"user","content":"Find current sources."}],
        tools=[{"type":"browser_search"}], tool_choice="required", max_completion_tokens=300, request_timeout=10)
    assert result.choices[0].message.content == "Research answer with source references."
    assert len(calls) == 1
    assert calls[0][0].endswith("/chat/completions")
    assert calls[0][1]["tools"] == [{"type":"browser_search"}]
    assert calls[0][1]["tool_choice"] == "required"
    assert calls[0][1]["max_completion_tokens"] == 300


def test_vision_prefers_gemini_and_skips_groq_text_model(monkeypatch):
    monkeypatch.setenv("AI_BRAIN_ORDER", "groq,gemini")
    monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.delenv("GROQ_VISION_MODEL", raising=False)
    calls = []
    def fake_urlopen(request, timeout=0):
        calls.append((request.full_url, json.loads(request.data.decode())))
        return FakeResponse(_payload("Gemini vision result"))
    monkeypatch.setattr(main, "urlopen", fake_urlopen)
    messages = [{"role":"user", "content":[{"type":"text", "text":"Describe this picture."}, {"type":"image_url", "image_url":{"url":"data:image/png;base64,AAAA"}}]}]
    result = main._x_router_create(main._CompletionRouter(), model="openai/gpt-oss-120b", messages=messages, request_timeout=10)
    assert result.choices[0].message.content == "Gemini vision result"
    assert len(calls) == 1
    assert "generativelanguage.googleapis.com" in calls[0][0]
    assert calls[0][1]["model"] == "gemini-3.8-flash"


def test_production_model_defaults_are_current_and_multimodal_fallback_is_explicit():
    assert main.PROVIDER_CONFIG["groq"]["default_model"] == "openai/gpt-oss-120b"
    assert main.PROVIDER_CONFIG["gemini"]["default_model"] == "gemini-3.8-flash"
    assert main.PROVIDER_CONFIG["groq"]["default_model"] != "llama-3.3-70b-versatile"
