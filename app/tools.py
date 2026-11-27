
import json
import statistics
from collections import Counter
from dataclasses import dataclass

from typing import get_args

from pydantic import BaseModel, ConfigDict

from app.ports import HistoryStore
from app.models import Verdict


@dataclass(frozen=True)
class ToolContext:
    fingerprint: str
    history: HistoryStore
    alertname: str | None
    instance: str | None
    environment: str | None

@dataclass(frozen=True)
class ToolResult:
    name: str 
    content: str
    summary: str
    ok: bool = True
    
def _cut(text: str, limit: int) -> str:
    return " ".join(text.split())[:limit]


def get_alert_history(ctx: ToolContext) -> ToolResult:
    events = ctx.history.recent(ctx.fingerprint, limit=20)
    n_events = len(events)
    counts = Counter(event.verdict for event in events)
    durations = [e.duration_sec for e in events if e.duration_sec is not None]
    analyst_fp = sum(1 for e in events if e.labeled_by == "analyst" and e.verdict == "likely_false_positive")
    parts = []
    for verdict in get_args(Verdict):
        count = counts.get(verdict, 0)
        if count:
            parts.append(f"{count} {verdict}")
    verdict_text = ", ".join(parts) or "verdict details unavailable"
    median_text = (
        f"median {int(statistics.median(durations))}s" if durations else None
    )
    
    summary = f"{n_events} firings: {verdict_text}"
    if analyst_fp:
        summary += f" ({analyst_fp} analyst-confirmed false positives)"
    if median_text:
        summary += f"; {median_text}"
    
    lines = [
        f"prior firings: {n_events}",
        f"verdicts: {verdict_text}",
    ]
    if median_text:
        lines.append(median_text)
    content = "\n".join(lines)
    return ToolResult(name = "get_alert_history", 
                      content=content, 
                      summary=summary, 
                      ok=True)
        
class EmptyArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
_TOOLS = {
    "get_alert_history": (EmptyArgs, get_alert_history),
}

def run_tool(name: str, raw_args: str, ctx: ToolContext) -> ToolResult:
    entry = _TOOLS.get(name)
    if entry is None:
        return ToolResult(name, "tool not allowed", "tool not allowed", ok=False)

    args_model, func = entry
    try:
        data = json.loads(raw_args or "{}")
        if not isinstance(data, dict):
            raise ValueError
        args_model.model_validate(data)
    except Exception:
        return ToolResult(name, "invalid arguments", "invalid arguments", ok = False)
    
    try:
        result = func(ctx)
    except Exception:    
        return ToolResult(name, "tool failed", "tool failed", ok=False)
    
    return ToolResult(
        name = result.name,
        content=_cut(result.content, 500),
        summary=_cut(result.summary, 200),
        ok=result.ok,
    )
    
def tool_specs() -> list[dict]:
    return [{
        "type": "function",
        "function": {
            "name": "get_alert_history",
            "description": "Return prior firings and outcomes for the current alert fingerprint.",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    }]