from fastapi import FastAPI

from app.adapters import build_enriched
from app.models import LLMVerdict, WebhookPayload
from app.verdict import compute_verdict

app = FastAPI(title="Alert triage")

_seen: set[str] = set()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/webhook")
def webhook(payload: WebhookPayload) -> dict[str, LLMVerdict]:
    results = {}
    alerts = payload.alerts
    for a in alerts:
        fp = a.fingerprint
        if a.status.lower() == "resolved":
            _seen.discard(fp)
            continue
        if fp in _seen:
            continue
        enriched = build_enriched(a, payload)
        verdict = compute_verdict(enriched)
        results[fp] = verdict
        _seen.add(fp)

    return results
