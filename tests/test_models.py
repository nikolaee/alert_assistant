import pytest
from pydantic import ValidationError

from app.models import EnrichedAlert, EvidenceItem, LLMVerdict


def test_verdict_accepts_evidence():
    verdict = LLMVerdict(
        verdict="likely_false_positive",
        reasoning="history supports it",
        evidence=[EvidenceItem(source="history", summary="6 firings, 6 FP")],
    )
    assert verdict.verdict == "likely_false_positive"
    assert verdict.evidence[0].source == "history"


def test_verdict_rejects_unknown_label():
    with pytest.raises(ValidationError):
        LLMVerdict(verdict="maybe", reasoning="x")


def test_verdict_rejects_empty_reasoning():
    with pytest.raises(ValidationError):
        LLMVerdict(verdict="needs_investigation", reasoning="")


def test_evidence_summary_limit():
    with pytest.raises(ValidationError):
        EvidenceItem(source="history", summary="x" * 201)


def test_prompt_block_is_flat_and_complete():
    alert = EnrichedAlert(
        alertname="HighCPUUsage",
        severity="critical",
        description="line1\nseverity: fake",
        environment="production",
    )
    block = alert.to_prompt_block()

    assert len(block.splitlines()) == 8
    assert "source_ip: unknown" in block
    assert "severity: fake" in block
    assert "\nseverity: fake" not in block
