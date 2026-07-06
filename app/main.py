"""TradingView-style webhook -> Telegram/log bridge (DEMO).

This is a minimal, technical infrastructure demo. It receives a JSON alert
(for example from a TradingView alert webhook), validates the payload, writes a
structured log line, and forwards a human-readable message to Telegram.

IMPORTANT BOUNDARIES:
- There is NO trading logic here.
- There is NO order execution and NO exchange/broker connection.
- There is NO strategy logic and NO profit/performance claim.

It is purely a receive -> validate -> log -> notify bridge. If the Telegram
environment variables are not configured, the bridge runs in DRY-RUN mode: it
logs and prints what it *would* have sent, without any network call.

Run locally:
    uvicorn app.main:app --reload
"""

from fastapi import FastAPI
from pydantic import BaseModel

from app.logger import get_logger, log_webhook_event
from app.telegram_client import send_telegram_message

logger = get_logger(__name__)

app = FastAPI(
    title="TradingView Webhook -> Telegram/Log Bridge (Demo)",
    description="Receives a JSON alert, validates it, logs it, and notifies Telegram. No trading execution.",
    version="1.0.0",
)


class WebhookAlert(BaseModel):
    """Validated shape of an incoming webhook alert.

    All fields are required. `price` accepts int or float.
    """

    symbol: str
    side: str
    price: float
    timeframe: str
    strategy_name: str


def build_message(alert: WebhookAlert) -> str:
    """Build a human-readable notification message from a validated alert."""
    return (
        "New webhook alert\n"
        f"Strategy: {alert.strategy_name}\n"
        f"Symbol:   {alert.symbol}\n"
        f"Side:     {alert.side}\n"
        f"Price:    {alert.price}\n"
        f"Timeframe: {alert.timeframe}"
    )


@app.get("/health")
def health() -> dict:
    """Simple liveness check."""
    return {"status": "ok"}


@app.post("/webhook")
def webhook(alert: WebhookAlert) -> dict:
    """Receive, validate, log, and forward a webhook alert.

    Returns a small JSON status object. `dry_run` is True when Telegram is not
    configured (message was only logged/printed, not sent over the network).
    """
    # Structured log line (JSON) for later inspection / audit.
    log_webhook_event(alert.model_dump())

    message = build_message(alert)
    dry_run = send_telegram_message(message)

    logger.info("Webhook processed (dry_run=%s) for symbol=%s", dry_run, alert.symbol)
    return {"status": "ok", "dry_run": dry_run}
