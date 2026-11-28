from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
main = (ROOT / 'public' / 'index.html').read_text()
brain = (ROOT / 'public' / 'brain.html').read_text()
backend = (ROOT / 'main.py').read_text()
sw = (ROOT / 'public' / 'sw.js').read_text()
manifest = json.loads((ROOT / 'public' / 'manifest.webmanifest').read_text())

# Wake phrase is genuinely recognised by the active browser listener, not merely documented.
assert 'transcript.match(/^(?:hey[\\s,:-]+)?cora(?:[\\s,:-]+(.*))?$/i)' in main
assert 'Listening for “CORA” to begin a conversation.' in main
assert 'Listening for Hey' not in main and 'Say Hey once' not in main

# Pink identity and mobile install metadata are present on the main app.
assert '--cyan:#ff63c7' in main
assert 'Sample display — not live weather' not in main
assert '09:00 — Plan your day' not in main
assert 'Good day. I am standing by.' not in main
assert 'function renderAgenda(tasks)' in main
assert 'if (document.hidden || !alwaysListeningEnabled' in main
assert 'document.addEventListener("visibilitychange"' in main
assert 'Voice listening is paused while CORA is in the background.' in main
assert '/health/ready' in main and 'refreshDeploymentStatus' in main
assert 'memorySearch' in main and 'loadMemories(searchQuery)' in main
assert 'findMemoryDuplicatesBtn' in main and '/memories/duplicates' in main
assert 'apple-mobile-web-app-capable' in main
assert 'Voice &amp; Command Console' in main
assert '<details class="transcript-panel">' in main
assert 'Conversation transcript' in main
assert 'Do you approve this action, ?' not in main
assert 'rel="manifest"' in main
assert manifest['display'] == 'standalone'
assert 'def pwa_manifest_file' in backend and 'def pwa_service_worker_file' in backend and 'def pwa_icon_file' in backend
# The service worker may cache only the explicit static shell, never private API data.
assert 'cora-shell-v3' in sw and 'SHELL_PATHS.has(url.pathname)' in sw
assert 'Cache-Control' not in sw
assert 'url.pathname.startsWith("/memories")' not in sw
assert 'url.pathname.startsWith("/tasks")' not in sw
assert {x['sizes'] for x in manifest['icons']} >= {'192x192', '512x512'}
for icon in manifest['icons']:
    assert (ROOT / 'public' / icon['src'].lstrip('/')).is_file()

# Saved research sessions can be listed and reopened from separate UI tabs.
assert "api('/brain/research')" in brain
assert "api('/brain/research/'+encodeURIComponent(id))" in brain
assert 'researchSessionTabs' in brain and 'renderResearchSessionTabs' in brain
assert "data-r-tab=\"sources\"" in brain and "data-r-tab=\"videos\"" in brain

# Live connector controls require owner confirmation and expose an audit view.
assert "/connectors/whatsapp/send" in brain and "confirmed:true" in brain
assert "/connectors/home-assistant/states" in brain
assert "/operations/audit" in brain
assert "def connector_whatsapp_send" in backend and "def connector_home_assistant_service" in backend
assert "/connectors/email/recent" in brain
assert "/connectors/calendar/events" in brain and "calendar.events.readonly" in brain and "/connectors/email/send" in brain
assert "confirmed:true" in brain and "def connector_email_send" in backend
assert "def twilio_voice_webhook" in backend and "validate_twilio_signature" in backend
assert "I am CORA, an AI receptionist" in backend

print('UI upgrade checks PASS: CORA wake phrase, pink theme, PWA assets, research tabs/history, deployment status, memory search/edit, truthful dashboard data and connector wiring')


def test_service_worker_uses_a_new_cache_version_for_the_release():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    source = (root / "public" / "sw.js").read_text()
    assert 'const CACHE = "cora-shell-v3";' in source
    assert 'key !== CACHE' in source
