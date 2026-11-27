import json
import os

from openai import OpenAI

from app.models import EvidenceItem, LLMVerdict
from app.parser import _strip_markdown
from app.prompts import SYSTEM_PROMPT
from app.tools import ToolContext, run_tool, tool_specs

USE_MOCK = os.getenv("USE_MOCK", "1") == "1"
MAX_STEPS = int(os.getenv("TOOL_MAX_STEPS", 3))
FALLBACK = LLMVerdict(
    verdict="needs_investigation",
    reasoning="LLM is unavailable, manual review required",
    evidence=[],
)
WITH_TOOLS = os.getenv("USE_TOOLS", "1") == "1"

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=os.environ["OPENAI_API_KEY"],
            base_url=os.getenv("OPENAI_BASE_URL"),
            timeout=float(os.getenv("OPENAI_TIMEOUT", "10")),
        )
    return _client


def ask_llm_with_fallback(prompt_block: str, context: ToolContext) -> LLMVerdict:
    try:
        if USE_MOCK:
            return _parse_llm_output(
                json.dumps({"verdict":
                    "needs_investigation", "reasoning":"MOCK"})
            )
        return _run_agent(prompt_block, context)
    except Exception as e:
        print(f"LLM error: {e}")
        return FALLBACK
    
def _run_agent(prompt_block: str, context: ToolContext) -> LLMVerdict:
    messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"<alert>\n{prompt_block}\n</alert>"},
        ]
    evidence: list[EvidenceItem] = []
    
    for _ in range(MAX_STEPS):
        response = _call_model(messages, with_tools=WITH_TOOLS)
        msg = response.choices[0].message
        if not msg.tool_calls:
            return _attach(_parse_llm_output(msg.content or ""), evidence)
        messages.append({
            "role":"assistant", 
            "content": msg.content,
            "tool_calls": [
                call.model_dump(exclude_none=True) for call in msg.tool_calls
            ],
        })
        for call in msg.tool_calls:
            result = run_tool(
                call.function.name,
                call.function.arguments,
                context,
            )
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result.content,
            })
            if result.ok:
                evidence.append(
                    EvidenceItem(source=result.name, summary=result.summary)
                )
    messages.append({
            "role": "user",
            "content": "Верни финальный JSON вердикт сейчас.",
    })
    response = _call_model(messages, with_tools=False)
    return _attach(
        _parse_llm_output(response.choices[0].message.content or ""), evidence,
    )
        
def _call_model(messages: list[dict], *, with_tools: bool, model = os.environ["OPENAI_MODEL"]):
    kwargs = {
        "model": model,
        "messages": messages,
        "temperature": 0,
        "max_tokens": 800,
        "timeout": float(os.getenv("OPENAI_TIMEOUT", "10")),
    }
    if with_tools:
        kwargs["tools"] = tool_specs()
        kwargs["tool_choice"] = "auto"
    
    else:
        kwargs["response_format"] = {"type": "json_object"}
    return _get_client().chat.completions.create(**kwargs)


def _attach(verdict: LLMVerdict, evidence: list[EvidenceItem]) -> LLMVerdict:
    return verdict.model_copy(update={"evidence": evidence[:5]})

def _parse_llm_output(raw: str) -> LLMVerdict:
    data = json.loads(_strip_markdown(raw))
    return LLMVerdict.model_validate(data)
