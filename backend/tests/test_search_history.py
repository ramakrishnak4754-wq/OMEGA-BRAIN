import asyncio
from datetime import timedelta

from app import database
from app.routes.api import record_search


class FakeSearchHistoryCollection:
    def __init__(self):
        self.inserted = []
        self.deleted_filter = None
        self.index_calls = []

    async def insert_one(self, document):
        self.inserted.append(document)
        return type("InsertResult", (), {"inserted_id": len(self.inserted)})()

    async def delete_many(self, query):
        self.deleted_filter = query
        return type("DeleteResult", (), {"deleted_count": 0})()

    async def create_index(self, field, **kwargs):
        self.index_calls.append((field, kwargs))
        return field


class FakeDatabase:
    def __init__(self):
        self.search_history = FakeSearchHistoryCollection()


def test_search_history_uses_mock_db_and_expires_after_30_minutes(monkeypatch):
    # Explicitly define/inject db before any route code uses it; no MongoDB needed.
    fake_db = FakeDatabase()
    monkeypatch.setattr(database, "db", fake_db)

    asyncio.run(record_search("  Pendulum  ", 3))

    assert len(fake_db.search_history.inserted) == 1
    saved = fake_db.search_history.inserted[0]
    assert saved["query"] == "  Pendulum  "
    assert saved["normalized_query"] == "pendulum"
    assert saved["expires_at"] - saved["created_at"] == timedelta(minutes=30)


def test_search_history_ttl_index_is_configured_without_mongodb(monkeypatch):
    fake_db = FakeDatabase()
    monkeypatch.setattr(database.settings, "mongodb_uri", "")

    # The TTL setup helper is tested against an in-memory collection, not a server.
    asyncio.run(database.configure_search_history_ttl(fake_db))

    assert fake_db.search_history.deleted_filter is not None
    assert fake_db.search_history.index_calls == [("expires_at", {"expireAfterSeconds": 0})]


def test_connect_db_skips_mongodb_when_uri_is_not_configured(monkeypatch):
    monkeypatch.setattr(database.settings, "mongodb_uri", "")
    monkeypatch.setattr(database, "db", None)

    asyncio.run(database.connect_db())

    assert database.db is None
