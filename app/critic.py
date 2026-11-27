
from app.parser import _strip_markdown
from app.models import LLMVerdict, CriticDecision, EvidenceItem
from app.llm import _get_client
from app.prompts import CRITIC_PROMPT
import os
import json

def review_false_positive(alert_block, draft: LLMVerdict) -> LLMVerdict:
    critic_client = _get_client()
    if draft.evidence == []:
        draft.verdict = "needs_investigation"
        draft.reasoning = "Критик не получил evidence: требуется ручной разбор"
        return draft
    try: 
        messages=[
                {"role": "system", "content": CRITIC_PROMPT},
                {"role": "user", "content": 
                    f"<alert>\n{alert_block}\n</alert>\n\n"+
                    f"<draft>\n{draft.verdict}\n</draft>\n\n"+
                    f"<draft_reasoning>\n{draft.reasoning}\n</draft_reasoning>\n\n"+
                    f"<evidence>\n{"\n".join(f'{e.source}: {e.summary}' for e in draft.evidence)}\n</evidence>"
                    },
                
            ]
        raw = critic_client.chat.completions.create(
            model = os.getenv("CRITIC_MODEL", f"{os.getenv("OPENAI_MODEL")}"),
            messages=messages,
            temperature=0,
            max_tokens=1200,
            response_format={"type": "json_object"}
        )
        critic_content = raw.choices[0].message.content or ""
        decision = CriticDecision.model_validate(json.loads(_strip_markdown(critic_content)))
        if decision.approve:
            draft.evidence = draft.evidence[:4] + [EvidenceItem(source="critic", summary=f"approved: {decision.reason}"[:200])]
        
        else:
            draft.verdict = "needs_investigation"
            draft.reasoning = f"Критик отклонил false_positive: {decision.reason}"[:500]
            draft.evidence = draft.evidence[:4] + [EvidenceItem(source="critic", summary=f"rejected: {decision.reason}"[:200])]    
    except Exception as e:
        print(f"critic error: {e}")
        draft.verdict = "needs_investigation"
        draft.reasoning = "Критик недоступен; нужен ручной разбор."[:500]
        draft.evidence = draft.evidence[:4] + [EvidenceItem(source="critic", summary="unavailable")]
    return draft
    