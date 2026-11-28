import sqlite3
from contextlib import contextmanager

import cora_memory


def _db():
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE memories (id INTEGER PRIMARY KEY AUTOINCREMENT, content TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP, category TEXT DEFAULT 'general', updated_at TEXT)")
    @contextmanager
    def get_connection():
        yield connection
    return connection, get_connection


def test_near_identical_rewording_is_not_saved_twice_but_contradiction_is_preserved():
    connection, get_connection = _db()
    first_id, category, duplicate = cora_memory.add(get_connection, "User prefers concise responses for technical questions", "preference")
    second_id, second_category, duplicate = cora_memory.add(get_connection, "For technical questions, user prefers concise responses", "general")
    assert second_id == first_id and duplicate is True and second_category == category
    opposite_id, _, opposite_duplicate = cora_memory.add(get_connection, "User does not prefer concise responses for technical questions", "preference")
    assert opposite_id != first_id and opposite_duplicate is False
    assert connection.execute("SELECT COUNT(*) FROM memories").fetchone()[0] == 2


def test_duplicate_report_is_review_only_and_never_merges_records():
    connection, get_connection = _db()
    cora_memory.add(get_connection, "The user prefers concise responses for technical questions and project updates", "preference")
    cora_memory.add(get_connection, "The user prefers concise responses for technical topics and project updates", "preference")
    matches = cora_memory.duplicate_groups(get_connection, threshold=0.75)
    assert len(matches) == 1
    assert matches[0]["similarity"] >= 0.75
    assert connection.execute("SELECT COUNT(*) FROM memories").fetchone()[0] == 2
