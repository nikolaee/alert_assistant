
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from app.ports import HistoryEvent

_DATA_DIR = Path(__file__).resolve().parents[2] / os.getenv("DATA_DIR", "data")
_HISTORY_PATH = _DATA_DIR / "alert_history.json"
_ALLOWED_VERDICTS = {"needs_investigation", "likely_false_positive"}
_ALLOWED_LABELS = {"analyst", "model", "system"}


class JsonHistoryStore:
    def recent(self, fp: str, limit: int = 20) -> list[HistoryEvent]:
        try:
            data = json.loads(_HISTORY_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []

        raw_events = data.get(fp, []) if isinstance(data, dict) else []
        if not isinstance(raw_events, list):
            return []

        events: list[HistoryEvent] = []
        for raw in raw_events:
            if not isinstance(raw, dict):
                continue
            verdict = raw.get("verdict")
            if verdict not in _ALLOWED_VERDICTS:
                continue

            duration = raw.get("duration_sec")
            if not isinstance(duration, int):
                duration = None

            labeled_by = raw.get("labeled_by")
            if labeled_by not in _ALLOWED_LABELS:
                labeled_by = "model"

            events.append(HistoryEvent(
                fingerprint=fp,
                verdict=verdict,
                occurred_at=self._parse_dt(raw.get("occurred_at")),
                duration_sec=duration,
                labeled_by=labeled_by,
            ))

        events.sort(
            key=lambda e: e.occurred_at or datetime.min.replace(tzinfo=timezone.utc),
            reverse=True,
        )
        return events[:limit]

    def append(self, event: HistoryEvent) -> None:
        raise NotImplementedError("history write path is not implemented yet")

    @staticmethod
    def _parse_dt(value):
        if not isinstance(value, str):
            return None
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None