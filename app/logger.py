"""Logging helper for the webhook bridge.

Configures a logger that writes structured, single-line records to both
`logs/events.log` and stdout. Webhook events are also written as JSON lines so
they are easy to grep / parse later.
"""

import json
import logging
import os
from datetime import datetime, timezone

# logs/ lives at the project root (one level above this app/ package).
_LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
_LOG_FILE = os.path.join(_LOG_DIR, "events.log")

_LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"

# Ensure the logs directory exists before any handler tries to write to it.
os.makedirs(_LOG_DIR, exist_ok=True)

_configured = False


def _configure_root() -> None:
    """Attach file + stdout handlers once (idempotent)."""
    global _configured
    if _configured:
        return

    root = logging.getLogger()
    root.setLevel(logging.INFO)

    formatter = logging.Formatter(_LOG_FORMAT)

    file_handler = logging.FileHandler(_LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    root.addHandler(file_handler)
    root.addHandler(stream_handler)

    _configured = True


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger for the given module name."""
    _configure_root()
    return logging.getLogger(name)


def log_webhook_event(event: dict) -> None:
    """Log a webhook event as a single JSON line under the 'webhook' logger."""
    logger = get_logger("webhook")
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": "webhook_alert",
        "payload": event,
    }
    logger.info(json.dumps(record, ensure_ascii=False, sort_keys=True))
