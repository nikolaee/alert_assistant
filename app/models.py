from typing import Any, Literal

from pydantic import BaseModel, Field


class Alert(BaseModel):
    status: str
    labels: dict[str, Any] = Field(default_factory=dict)
    annotations: dict[str, Any] = Field(default_factory=dict)
    fingerprint: str = Field(min_length=1)
    startsAt: str | None = None
    endsAt: str | None = None
    model_config = {"extra": "allow"}


class WebhookPayload(BaseModel):
    status: str | None = None
    alerts: list[Alert]
    commonLabels: dict[str, Any] = Field(default_factory=dict)
    commonAnnotations: dict[str, Any] = Field(default_factory=dict)
    model_config = {"extra": "allow"}


class EnrichedAlert(BaseModel):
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
    verdict: Literal["needs_investigation", "likely_false_positive"]
    reasoning: str = Field(min_length=1, max_length=500)
