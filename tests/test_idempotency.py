from app.idempotency import clear, mark_seen, seen


def test_seen_mark_clear_cycle():
    fp = "test-fingerprint-idempotency"

    clear(fp)
    assert seen(fp) is False

    mark_seen(fp)
    assert seen(fp) is True

    clear(fp)
    assert seen(fp) is False
