# API Integration Hub

Multi-platform API integration gateway built with FastAPI. Receive, transform, and relay data across Telegram, Slack, WhatsApp, e-mail, and arbitrary webhooks — all through a single HTTP service.

## Tech Stack

- **Python 3.12+** — type-hinted throughout
- **FastAPI** — async web framework with auto-generated OpenAPI / Swagger docs
- **httpx** — async HTTP client for outbound API calls
- **Pydantic v2** — request/response validation and settings management
- **pydantic-settings** — load config from environment variables / `.env`

## Quick Start

```bash
# 1. Clone & enter
cd api-integration-hub

# 2. (Optional) Create virtual environment
python -m venv .venv && source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure secrets
cp .env.example .env
# Edit .env with your API keys (see comments inside)

# 5. Run
uvicorn main:app --reload
```

Open **http://localhost:8000/docs** for the Swagger UI — you can test every endpoint there.

## Docker

```bash
docker compose up -d
```

## Endpoints

| Method | Path               | Description                              |
|--------|--------------------|------------------------------------------|
| GET    | `/health`          | Health check                             |
| POST   | `/webhook/receive` | Receive a generic webhook payload        |
| POST   | `/webhook/forward` | Forward a payload to an external webhook |
| POST   | `/telegram/send`   | Send a message via Telegram Bot API      |
| POST   | `/slack/notify`    | Send a notification to Slack             |
| POST   | `/transform`       | Map / transform data between formats     |

### Example: Receive Trello webhook → transform → send to Slack

**Step 1 — Point Trello webhook to your instance:**

```
POST /webhook/receive
```

Trello sends its card-update payload here. The endpoint echoes back what it got so you can inspect the shape.

**Step 2 — Transform the data:**

```json
POST /transform
{
  "template": {
    "card": "{card_name}",
    "list": "{list_after_name}",
    "url": "{short_url}"
  },
  "data": {
    "card_name": "Fix login bug",
    "list_after_name": "In Progress",
    "short_url": "https://trello.com/c/abc123"
  }
}
```

**Response:**

```json
{
  "result": {
    "card": "Fix login bug",
    "list": "In Progress",
    "url": "https://trello.com/c/abc123"
  }
}
```

**Step 3 — Forward the transformed data to Slack:**

```json
POST /slack/notify
{
  "text": "Card moved: *Fix login bug* → _In Progress_\n<https://trello.com/c/abc123>",
  "channel": "#engineering"
}
```

## Connectors

| Module       | Service               | Requires                          |
|--------------|-----------------------|-----------------------------------|
| `telegram`   | Telegram Bot API      | `TELEGRAM_BOT_TOKEN`              |
| `slack`      | Slack Incoming Webhook | `SLACK_WEBHOOK_URL`              |
| `whatsapp`   | WhatsApp Cloud API    | `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_ID` |
| `email`      | SMTP                  | `SMTP_HOST`, `SMTP_USER`, `SMTP_PASS` |
| `webhook`    | Generic HTTP relay    | — (any valid URL)                 |

## Environment Variables

See [`.env.example`](.env.example) for the full list. Copy it to `.env` and fill in your credentials.

## Project Structure

```
api-integration-hub/
├── main.py              # FastAPI app — all endpoints
├── config.py            # Pydantic Settings (reads .env)
├── connectors/
│   ├── __init__.py
│   ├── telegram.py      # Telegram Bot API wrapper
│   ├── slack.py         # Slack webhook sender
│   ├── whatsapp.py      # WhatsApp Cloud API wrapper
│   ├── email.py         # SMTP e-mail sender
│   └── webhook.py       # Generic webhook forwarder
├── requirements.txt
├── .env.example
├── .gitignore
├── Dockerfile
└── docker-compose.yml
```

## License

MIT — use freely for personal or commercial projects.
