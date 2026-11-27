from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Protocol

from app.models import EvidenceItem, Verdict


@dataclass(frozen=True, slots=True)
class HistoryEvent:
    """Одно прошлое срабатывание алерта.

    Возвращается HistoryStore.recent() и используется инструментом get_alert_history.
    """

    fingerprint: str
    verdict: Literal["needs_investigation", "likely_false_positive"]
    occurred_at: datetime | None
    duration_sec: int | None
    labeled_by: Literal["analyst", "model", "system"]


@dataclass(frozen=True, slots=True)
class Asset:
    """Контекст хоста или сервиса из CMDB/инвентаря.

    Возвращается AssetStore.get() и используется инструментом get_asset_context.
    """

    instance: str
    environment: str | None
    criticality: Literal["low", "medium", "high", "critical"] | None
    owner: str | None
    role: str | None


@dataclass(frozen=True, slots=True)
class VerdictRecord:
    """Запись аудита об одном решении системы.

    Пишется через VerdictLog.append(); из неё же строится история для агента.
    """

    record_id: str
    fingerprint: str
    occurred_at: datetime
    enriched: dict[str, str | None]
    verdict: Verdict
    reasoning: str
    evidence: list[EvidenceItem]
    path: Literal["rule", "llm", "fallback"]
    model: str | None
    prompt_version: str | None
    latency_ms: int
    tools: list[str] | None
    tokens_in: int | None
    tokens_out: int | None


class SeenStore(Protocol):
    """Порт идемпотентности: какие fingerprint'ы уже обработаны.

    Сейчас in-memory, позже Redis; интерфейс при этом не меняется.
    """

    def is_seen(self, fp: str) -> bool: ...

    def mark_seen(self, fp: str) -> None: ...

    def clear(self, fp: str) -> None: ...


class HistoryStore(Protocol):
    """Порт истории срабатываний по fingerprint.

    Сейчас JSON-фикстура, позже Redis/БД; читается инструментом истории.
    """

    def recent(self, fp: str, limit: int) -> list[HistoryEvent]: ...

    def append(self, event: HistoryEvent) -> None: ...


class AssetStore(Protocol):
    """Порт контекста ассетов по instance.

    Сейчас JSON, позже CMDB/cloud inventory; используется инструментом ассетов.
    """

    def get(self, instance: str) -> Asset | None: ...


class VerdictLog(Protocol):
    """Порт append-only аудита решений.

    Сейчас JSONL, позже Postgres/очередь; нужен для eval и разбора инцидентов.
    """

    def append(self, record: VerdictRecord) -> None: ...
