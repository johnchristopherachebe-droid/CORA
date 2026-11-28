import sys
import types

import main


class FakePool:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.closed = False
    def close(self):
        self.closed = True


def test_cloud_postgres_pool_is_bounded_and_recreated_for_database_switch(monkeypatch):
    monkeypatch.setattr(main, "CLOUD_MODE", True)
    monkeypatch.setattr(main, "DATABASE_URL", "postgresql://first")
    monkeypatch.setattr(main, "_PG_POOL", None)
    monkeypatch.setattr(main, "_PG_POOL_KEY", None)
    monkeypatch.setenv("CORA_DB_POOL_MAX", "2")
    monkeypatch.setitem(sys.modules, "psycopg_pool", types.SimpleNamespace(ConnectionPool=FakePool))
    first = main._get_postgres_pool()
    assert first.kwargs["min_size"] == 1
    assert first.kwargs["max_size"] == 2
    assert first.kwargs["timeout"] == 10
    assert first.kwargs["kwargs"] == {"connect_timeout": 8}
    monkeypatch.setattr(main, "DATABASE_URL", "postgresql://second")
    second = main._get_postgres_pool()
    assert first.closed is True
    assert second is not first
    assert second.kwargs["conninfo"] == "postgresql://second"
