from fastapi import FastAPI

from app.adapters import build_enriched
from app.idempotency import clear, mark_seen, seen
from app.models import LLMVerdict, WebhookPayload
from app.verdict import compute_verdict
from app.storage.local import JsonHistoryStore

app = FastAPI(title="Alert triage")

history = JsonHistoryStore()
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/webhook")
def webhook(payload: WebhookPayload) -> dict[str, LLMVerdict]:
    results: dict[str, LLMVerdict] = {}

    for alert in payload.alerts:
        fingerprint = alert.fingerprint

        if alert.status.lower() == "resolved":
            clear(fingerprint)
            continue

        if seen(fingerprint):
            continue

        # Сначала решение, потом фиксация: при сбое LLM алерт не потеряется.
        results[fingerprint] = compute_verdict(
            build_enriched(alert, payload),
            fingerprint=fingerprint,
            history=history,
        )
        mark_seen(fingerprint)

    return results
