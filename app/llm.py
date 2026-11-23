import json, re, os
from app.models import LLMVerdict
from openai import OpenAI
USE_MOCK = os.getenv("USE_MOCK", "1") == "1"

FALLBACK = LLMVerdict(
    
)
{"verdict": "needs_investigation", 
            "reasoning": "LLM is unavailable, manual review required"}

client = OpenAI(
    api_key = os.getenv("LLM_API_KEY"),
    base_url = os.getenv("BASE_URL"),
)

def ask_llm_with_fallback(enriched: dict) -> dict:
    try:
        raw = _ask_llm(enriched)
        parsed = _parse(raw)
        return parsed or FALLBACK
    except Exception as e:
        print(f"LLM error: {e}")
        return FALLBACK

def _ask_llm(enriched: dict) -> str:
    if USE_MOCK:
        return json.dumps({"verdict": "needs_investigation", 
                           "reasoning": "MOCK"})
    
    resp = client.chat.completions.create(
        model="deepseek-flash-free"
        messages = [""]
    )

