from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class Alert(BaseModel):
    """Один алерт из вебхука Grafana.

    Входной контракт /webhook: известные поля типизированы, остальные разрешены.
    """

    status: str
    labels: dict[str, Any] = Field(default_factory=dict)
    annotations: dict[str, Any] = Field(default_factory=dict)
    fingerprint: str = Field(min_length=1)
    startsAt: str | None = None
    endsAt: str | None = None
    model_config = {"extra": "allow"}


# Единый словарь вердиктов: используется в LLMVerdict, HistoryEvent и VerdictRecord.
Verdict = Literal["needs_investigation",
                "likely_false_positive"]


class EvidenceItem(BaseModel):
    """Один факт от инструмента: источник и краткая выжимка.

    Прикрепляется к вердикту кодом; используется в ответе и критиком.
    """

    source: str = Field(min_length=1, max_length=32)
    summary: str = Field(min_length=1, max_length=200)
    observed_at: datetime | None = None


class WebhookPayload(BaseModel):
    """Тело POST /webhook от Grafana.

    Валидируется на границе; неизвестные поля разрешены через extra="allow".
    """

    status: str | None = None
    alerts: list[Alert]
    commonLabels: dict[str, Any] = Field(default_factory=dict)
    commonAnnotations: dict[str, Any] = Field(default_factory=dict)
    model_config = {"extra": "allow"}


class EnrichedAlert(BaseModel):
    """Промежуточная модель для промпта: только 8 значимых полей алерта.

    Собирается адаптером; в текст превращается методом to_prompt_block().
    """

    alertname: str | None = None
    severity: str | None = None
    instance: str | None = None
    description: str | None = None
    source_ip: str | None = None
    user: str | None = None
    mitre_tactic: str | None = None
    environment: str | None = None

    def to_prompt_block(self) -> str:
        lines = []
        for name, value in self.model_dump().items():
            text = " ".join(str(value).split()) if value is not None else ""
            lines.append(f"{name}: {text[:500] or 'unknown'}")
        return "\n".join(lines)


class LLMVerdict(BaseModel):
    """Строгий выход LLM: вердикт, обоснование и evidence.

    Возвращается из /webhook; evidence добавляет код после tool loop.
    """

    verdict: Verdict
    reasoning: str = Field(min_length=1, max_length=500)
    evidence: list[EvidenceItem] = Field(default_factory=list, max_length=5)

class CriticDecision(BaseModel):
    approve: bool
    reason: str = Field(min_length=1, max_length=300)
    