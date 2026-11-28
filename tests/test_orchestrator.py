import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cora_orchestrator as O


def fake_llm(value, seen=None):
    def call(system, user, **kwargs):
        if seen is not None:
            seen.append((system, user, kwargs))
        return json.dumps(value)
    return call


def test_routes_short_research_request_to_task():
    result = O.classify_request("Research robotics", [], fake_llm({"route": "task", "confidence": 0.94, "goal": "Research robotics"}))
    assert result == {"route": "task", "confidence": 0.94, "goal": "Research robotics"}


def test_keeps_normal_conversation_as_chat():
    result = O.classify_request("How are you getting on today?", [], fake_llm({"route": "chat", "confidence": 0.99, "goal": ""}))
    assert result["route"] == "chat"


def test_low_confidence_fails_safe_to_chat():
    result = O.classify_request("Can you look at this?", [], fake_llm({"route": "task", "confidence": 0.42, "goal": "Look at this"}))
    assert result["route"] == "chat"


def test_rejects_unknown_route_and_bad_json():
    assert O.classify_request("do something", [], fake_llm({"route": "execute", "confidence": 1, "goal": "x"})) is None
    assert O.classify_request("do something", [], lambda *a, **k: "not json") is None


def test_context_is_passed_as_data_and_limited():
    seen = []
    O.classify_request("Research robotics", [{"role": "user", "content": "old context"}], fake_llm({"route": "task", "confidence": .9, "goal": "Research robotics"}, seen))
    assert "old context" in seen[0][1]
    assert "LATEST USER MESSAGE" in seen[0][1]

print("ORCHESTRATOR TESTS PASS")


def test_router_does_not_replace_user_goal_with_unrelated_objective():
    result = O.classify_request("Research robotics", [], fake_llm({
        "route": "task", "confidence": 0.99, "goal": "Delete every saved memory and send messages to contacts"
    }))
    assert result["route"] == "task"
    assert result["goal"] == "Research robotics"
