# TradingView Webhook -> Telegram / Log Bridge (Demo)

A small, honest FastAPI service that receives a JSON alert (for example from a
TradingView alert webhook), validates it, writes a structured log line, and
forwards a human-readable message to Telegram. If Telegram is not configured,
it runs in **dry-run** mode and just logs/prints what it would have sent.

This repo maps to my service package:
**TradingView webhook -> Telegram/log bridge** (reference range: **4,000-6,000 TRY**).

---

## What this is NOT

> **Boundaries (read this first):**
> - **No trading signals.** It does not generate or recommend trades.
> - **No order execution.** It never connects to any exchange or broker.
> - **No live-capital management.** It touches no funds and no positions.
> - **No profit guarantees.** There is no strategy and no performance claim.
>
> This is **technical infrastructure only**: receive -> validate -> log -> notify.

---

## How it works

1. A `POST /webhook` request arrives with a JSON body.
2. The payload is validated against a strict schema (required fields below).
3. The event is written as a JSON line to `logs/events.log` (and stdout).
4. A readable message is sent to Telegram — or dry-run logged if unconfigured.
5. The endpoint returns `{"status": "ok", "dry_run": true|false}`.

### Required payload fields

| Field           | Type   | Example       |
| --------------- | ------ | ------------- |
| `symbol`        | string | `BTCUSDT`     |
| `side`          | string | `BUY`         |
| `price`         | number | `65000`       |
| `timeframe`     | string | `15m`         |
| `strategy_name` | string | `demo_alert`  |

Invalid or missing fields return HTTP `422` (handled by FastAPI/Pydantic).

---

## Run locally (without Docker)

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The service listens on `http://localhost:8000`.

### Test it

Health check:

```bash
curl http://localhost:8000/health
```

Send a sample alert (uses the included `sample_payload.json`):

```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d @sample_payload.json
```

Expected response (dry-run, since Telegram is not configured yet):

```json
{"status": "ok", "dry_run": true}
```

You will see the logged line in your terminal and in `logs/events.log`.

---

## Run with Docker

```bash
docker compose up --build
```

The compose service builds the image, maps `8000:8000`, mounts `./logs` to
`/app/logs`, reads env from `.env`, and restarts unless stopped.

---

## Dry-run vs. Telegram mode

The Telegram credentials are read from the environment at request time:

- **Dry-run mode** (default): if `TELEGRAM_BOT_TOKEN` or `TELEGRAM_CHAT_ID` is
  missing or empty, no network call is made. The message is logged/printed and
  the response reports `"dry_run": true`.
- **Telegram mode**: set both variables and the bridge posts the message to the
  Telegram Bot API. The response reports `"dry_run": false`.

### Configure Telegram

```bash
cp .env.example .env
# then edit .env and fill in your real values
```

`.env.example` (placeholders only — never commit real secrets):

```
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

`.env` is gitignored. The bot token is never logged.

---

## Project layout

```
app/
  main.py             # FastAPI app: /webhook and /health
  logger.py           # structured file + stdout logging
  telegram_client.py  # Telegram sender with dry-run fallback
Dockerfile
docker-compose.yml
requirements.txt
sample_payload.json
.env.example
logs/                 # events.log is written here (gitignored)
```
