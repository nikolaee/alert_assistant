from app.models import EnrichedAlert, LLMVerdict


def compute_verdict(alert: EnrichedAlert) -> LLMVerdict:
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
        )

    # Правило: без severity и description гадать нельзя.
    if not alert.severity and not alert.description:
        return LLMVerdict(
            verdict="needs_investigation",
            reasoning="Rule: insufficient data (no severity and description).",
        )

    # Серая зона: здесь в блоке 4 будет ask_llm_safe(...).
    return LLMVerdict(
        verdict="needs_investigation",
        reasoning="Stage 2 stub: gray zone, LLM not connected yet.",
    )
