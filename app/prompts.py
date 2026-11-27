import os
from pathlib import Path

raw = os.getenv("SYS_PROMPT_TXT")
critic_raw = os.getenv("CRITIC_PROMPT_TXT")

if not raw:
    raise RuntimeError(f"System prompt {os.getenv('SYS_PROMPT_TXT')} not found!")

if not critic_raw:
    raise RuntimeError(f"Critic prompt {os.getenv('CRITIC_PROMPT_TXT')} not found!")

_PROMPT_PATH = Path(raw).expanduser().resolve()
_CRITIC_PROMPT_PATH = Path(critic_raw).expanduser().resolve()
SYSTEM_PROMPT = _PROMPT_PATH.read_text("utf-8").strip()
CRITIC_PROMPT = _CRITIC_PROMPT_PATH.read_text("utf-8").strip()
if not SYSTEM_PROMPT:
    raise RuntimeError(f"System prompt is empty: {_PROMPT_PATH}")
if not CRITIC_PROMPT:
    raise RuntimeError(f"Critic prompt is empty: {_CRITIC_PROMPT_PATH}")