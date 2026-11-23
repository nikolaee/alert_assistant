from app.models import EnrichedAlert, LLMVerdict


def compute_verdict(alert: EnrichedAlert) -> LLMVerdict:
    verdict = LLMVerdict(verdict="needs_investigation", reasoning="Zaglushka")
    return verdict
