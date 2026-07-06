"""Minimal Telegram sender.

Reads TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID from the environment at call
time. If either is missing or empty, the client runs in DRY-RUN mode: it logs
and prints what it would have sent and makes no network call.

The bot token is never logged.

Importing this module has no side effects.
"""

import os

import requests

from app.logger import get_logger

logger = get_logger(__name__)

_API_BASE = "https://api.telegram.org"
_REQUEST_TIMEOUT_SECONDS = 10


def send_telegram_message(message: str) -> bool:
    """Send `message` to Telegram, or dry-run if unconfigured.

    Returns:
        True  -> DRY-RUN (Telegram not configured, nothing sent over network).
        False -> a real send was attempted (regardless of whether it succeeded;
                 failures are logged, not raised).
    """
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

    if not token or not chat_id:
        # Never print the token; it is empty here anyway.
        logger.info("DRY-RUN (Telegram not configured). Would send:\n%s", message)
        return True

    url = f"{_API_BASE}/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message}

    try:
        response = requests.post(url, json=payload, timeout=_REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        logger.info("Telegram message sent to chat_id=%s", chat_id)
    except requests.RequestException as exc:
        # Log the failure without exposing the token (exc/url are not logged).
        logger.error("Telegram send failed: %s", type(exc).__name__)

    return False
