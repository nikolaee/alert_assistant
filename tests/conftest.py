import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ.setdefault("SYS_PROMPT_TXT", str(ROOT / "system_prompt.txt"))
os.environ.setdefault("CRITIC_PROMPT_TXT", str(ROOT / "critic_prompt.txt"))
os.environ.setdefault("USE_MOCK", "1")
os.environ.setdefault("NOTIFY_ENABLED", "0")
os.environ.setdefault("DATA_DIR", "data")
