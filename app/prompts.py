import os
from pathlib import Path

raw = os.getenv("SYS_PROMPT_TXT")

if not raw:
    raise RuntimeError(f"System prompt {os.getenv('SYS_PROMPT_TXT')} not found!")

_PROMPT_PATH = Path(raw).expanduser().resolve()

SYSTEM_PROMPT = _PROMPT_PATH.read_text("utf-8").strip()

if not SYSTEM_PROMPT:
    raise RuntimeError(f"System prompt is empty: {_PROMPT_PATH}")
