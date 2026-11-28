"""Временный Telegram-вывод вердиктов для демо.

Best-effort: ошибки отправки логируются и не ломают вебхук.
Включается через NOTIFY_ENABLED=1 и переменные TELEGRAM_*.
"""

import logging
import os

import httpx

from app.models import EnrichedAlert, LLMVerdict

logger = logging.getLogger(__name__)

# httpx на INFO печатает полный URL, включая токен бота.
logging.getLogger("httpx").setLevel(logging.WARNING)

_API_URL = "https://api.telegram.org/bot{token}/sendMessage"


def notify_enabled() -> bool:
    return os.getenv("NOTIFY_ENABLED", "0") == "1"


def format_message(
    alert: EnrichedAlert,
    verdict: LLMVerdict,
    fingerprint: str,
) -> str:
    icon = "✅" if verdict.verdict == "likely_false_positive" else "🔍"

    lines = [
        f"🚨 {alert.alertname or 'unknown alert'} · {alert.severity or 'unknown severity'}",
        f"📍 {alert.instance or 'unknown'} · {alert.environment or 'unknown'}",
        "",
        f"{icon} {verdict.verdict}",
        verdict.reasoning,
    ]

    if verdict.evidence:
        lines.append("")
        lines.append("Evidence:")
        for item in verdict.evidence:
            lines.append(f"• {item.source}: {item.summary}")

    lines.extend(["", f"fp: {fingerprint}"])
    return "\n".join(lines)[:4096]


def send_message(text: str) -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()

    if not token or not chat_id:
        logger.warning("Telegram is enabled, but token or chat_id is empty")
        return

    proxy = os.getenv("TELEGRAM_PROXY") or None

    try:
        with httpx.Client(proxy=proxy, timeout=5.0, trust_env=False) as client:
            response = client.post(
                _API_URL.format(token=token),
                json={
                    "chat_id": chat_id,
                    "text": text[:4096],
                    "disable_web_page_preview": True,
                },
            )
            response.raise_for_status()
            payload = response.json()
            if not payload.get("ok"):
                logger.warning("Telegram API error: %s", payload.get("description"))
    except httpx.HTTPStatusError as exc:
        try:
            description = exc.response.json().get("description")
        except Exception:
            description = None
        logger.warning(
            "Telegram send failed: HTTP %s %s",
            exc.response.status_code,
            description or "",
        )
    except Exception as exc:
        logger.warning("Telegram send failed: %s", type(exc).__name__)


def notify_verdict(
    alert: EnrichedAlert,
    verdict: LLMVerdict,
    fingerprint: str,
) -> None:
    if not notify_enabled():
        return
    send_message(format_message(alert, verdict, fingerprint))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    send_message("✅ Alert triage: Telegram подключён")
