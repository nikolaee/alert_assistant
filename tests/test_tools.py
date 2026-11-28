from datetime import datetime, timezone

from app.ports import HistoryEvent
from app.tools import ToolContext, run_tool, tool_specs


class FakeHistory:
    def recent(self, fp, limit=20):
        events = [
            HistoryEvent(
                fingerprint=fp,
                verdict="likely_false_positive",
                occurred_at=datetime.now(timezone.utc),
                duration_sec=120,
                labeled_by="analyst",
            ),
            HistoryEvent(
                fingerprint=fp,
                verdict="needs_investigation",
                occurred_at=datetime.now(timezone.utc),
                duration_sec=300,
                labeled_by="model",
            ),
        ]
        return events[:limit]

    def append(self, event):
        pass


def make_ctx():
    return ToolContext(
        fingerprint="test-fp",
        history=FakeHistory(),
        alertname="TestAlert",
        instance="idp-01",
        environment="test",
    )


def test_known_tool_returns_facts():
    result = run_tool("get_alert_history", "{}", make_ctx())
    assert result.ok is True
    assert result.name == "get_alert_history"
    assert "2 firings" in result.summary
    assert "median" in result.summary


def test_unknown_tool_is_rejected():
    result = run_tool("rm_rf", "{}", make_ctx())
    assert result.ok is False
    assert result.content == "tool not allowed"


def test_invalid_extra_args_are_rejected():
    result = run_tool("get_alert_history", '{"x": 1}', make_ctx())
    assert result.ok is False
    assert result.content == "invalid arguments"


def test_broken_json_is_rejected():
    result = run_tool("get_alert_history", "not-json", make_ctx())
    assert result.ok is False
    assert result.content == "invalid arguments"


def test_tool_specs_match_registry():
    from app.tools import _TOOLS

    names = {spec["function"]["name"] for spec in tool_specs()}
    assert names == set(_TOOLS)
