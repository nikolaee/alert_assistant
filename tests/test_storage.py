from datetime import datetime

from app.storage.local import JsonHistoryStore


def test_recent_returns_typed_sorted_events():
    events = JsonHistoryStore().recent("1122334455667788", limit=3)

    assert len(events) == 3
    assert all(isinstance(event.occurred_at, datetime) for event in events)
    assert events == sorted(events, key=lambda event: event.occurred_at, reverse=True)
    assert all(event.fingerprint == "1122334455667788" for event in events)


def test_unknown_fingerprint_returns_empty_list():
    assert JsonHistoryStore().recent("no-such-fingerprint", limit=10) == []
