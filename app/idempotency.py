"""Идемпотентность в памяти процесса.

Храним только fingerprint'ы, без содержимого алертов.
При переходе на несколько воркеров или в прод — заменить тело функций
на Redis, интерфейс seen/mark_seen/clear остаётся прежним.
"""

_seen: set[str] = set()


def seen(fingerprint: str) -> bool:
    return fingerprint in _seen


def mark_seen(fingerprint: str) -> None:
    _seen.add(fingerprint)


def clear(fingerprint: str) -> None:
    _seen.discard(fingerprint)
