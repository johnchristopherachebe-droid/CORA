import main


def test_local_action_confirmation_uses_model_generated_wording(monkeypatch):
    calls = []

    def dynamic(operation, facts, fallback, *, stage="completed"):
        calls.append((operation, facts, stage))
        return "I have prepared that task; would you like me to save it?"

    monkeypatch.setattr(main, "_dynamic_operation_reply", dynamic)
    monkeypatch.setattr(main, "CLOUD_MODE", False)
    result = main.plan_local_command("Add task: Prepare the project outline")

    assert result["handled"] is True
    assert result["confirmation_required"] is True
    assert result["reply"] == "I have prepared that task; would you like me to save it?"
    assert result["action"] == {"type": "create_task", "title": "Prepare the project outline"}
    assert calls[0][0] == "create_task"
    assert calls[0][2] == "awaiting_confirmation"


def test_incomplete_task_command_is_left_for_dynamic_chat(monkeypatch):
    monkeypatch.setattr(main, "_dynamic_operation_reply", lambda *a, **k: "not used")
    result = main.plan_local_command("Add task")
    assert result == {"handled": False}


def test_cloud_device_action_uses_dynamic_unavailable_response(monkeypatch):
    calls = []

    def dynamic(operation, facts, fallback, *, stage="completed"):
        calls.append((operation, facts, stage))
        return "I cannot open that local folder from the cloud workspace."

    monkeypatch.setattr(main, "_dynamic_operation_reply", dynamic)
    monkeypatch.setattr(main, "CLOUD_MODE", True)
    result = main.plan_local_command("Open my Documents folder")

    assert result["handled"] is True
    assert "cannot open" in result["reply"]
    assert "action" not in result
    assert calls[0][0] == "open_folder"
    assert calls[0][2] == "unavailable"


def test_confirmed_cloud_website_action_uses_dynamic_completion_wording(monkeypatch):
    calls = []

    def dynamic(operation, facts, fallback, *, stage="completed"):
        calls.append((operation, facts, stage))
        return "I have prepared the public website link for you."

    monkeypatch.setattr(main, "_dynamic_operation_reply", dynamic)
    monkeypatch.setattr(main, "CLOUD_MODE", True)
    result = main.execute_action(main.ExecuteRequest(
        action={"type": "open_website", "url": "https://example.com"}, confirmed=True
    ))

    assert result["success"] is True
    assert result["url"] == "https://example.com"
    assert result["reply"] == "I have prepared the public website link for you."
    assert calls[0][0] == "open_website"
    assert calls[0][2] == "completed"


def test_declined_action_acknowledgement_is_generated_dynamically(monkeypatch):
    calls = []
    monkeypatch.setattr(main, "_dynamic_operation_reply",
        lambda operation, facts, fallback, *, stage="completed": calls.append((operation, facts, stage)) or "No action was taken; I have left everything unchanged.")
    monkeypatch.setattr(main, "save_history", lambda role, content: None)
    result = main.command_declined(main.ActionDeclinedRequest(
        action={"type": "create_task", "title": "Prepare the outline"}
    ))
    assert result["success"] is True and result["executed"] is False
    assert result["reply"] == "No action was taken; I have left everything unchanged."
    assert calls[0][0] == "action_declined"
    assert calls[0][1]["executed"] is False
    assert calls[0][2] == "cancelled"


def test_dynamic_decline_prompt_does_not_pressure_user(monkeypatch):
    captured = {}

    def fake_llm(system, user, **kwargs):
        captured["system"] = system
        captured["user"] = user
        return '{"reply":"No changes were made."}'

    monkeypatch.setattr(main, "has_ai_provider", lambda: True)
    monkeypatch.setattr(main, "_x_llm", fake_llm)
    reply = main._dynamic_operation_reply("action_declined", {"executed": False},
        "No action was taken.", stage="cancelled")
    assert reply == "No changes were made."
    assert "Do not pressure the user" in captured["system"]
    assert '"stage": "cancelled"' in captured["user"]
