import re


def _strip_markdown(raw: str) -> str:
    _FENCE_RE = re.compile(r"^\s*```(?:json)?\s*|\s*```\s*$", re.IGNORECASE)
    return _FENCE_RE.sub("", raw).strip()
