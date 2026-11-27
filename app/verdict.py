from app.critic import review_false_positive
from app.llm import ask_llm_with_fallback
from app.models import EnrichedAlert, LLMVerdict, EvidenceItem
from app.tools import ToolContext
from app.ports import HistoryStore
def compute_verdict(alert: EnrichedAlert, fingerprint: str, history: HistoryStore) -> LLMVerdict:
    """Pre-filter для очевидных случаев, LLM — только для серой зоны.

    В блоке 4 последняя ветка заменится на вызов LLM.
    """
    severity = (alert.severity or "").lower()
    alertname = (alert.alertname or "").lower()

    # Правило: critical SSH не требует модели, человек должен посмотреть.
    if severity == "critical" and "ssh" in alertname:
        return LLMVerdict(
            verdict="needs_investigation",
            reasoning="Rule: critical SSH alert requires manual review.",
            evidence=[]
        )

    # Правило: без severity и description гадать нельзя.
    if not alert.severity and not alert.description:
        return LLMVerdict(
            verdict="needs_investigation",
            reasoning="Rule: insufficient data (no severity and description).",
            evidence=[]
        )

    # Серая зона: здесь в блоке 4 будет ask_llm_safe(...).
    context = ToolContext(
        fingerprint=fingerprint,
        alertname=alert.alertname,
        instance=alert.instance,
        history=history,
        environment=alert.environment,
    )
    draft = ask_llm_with_fallback(alert.to_prompt_block(), context)
    if draft.verdict == "likely_false_positive":
        return review_false_positive(alert.to_prompt_block(), draft)
    return draft