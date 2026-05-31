"""API Integration Hub — FastAPI application.

Endpoints
---------
- POST /webhook/receive    Generic webhook receiver
- POST /webhook/forward    Forward payload to a target URL
- POST /telegram/send      Send message via Telegram Bot
- POST /slack/notify       Send notification to Slack
- POST /transform          Transform / map data between formats
- GET  /health             Health check
"""

from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from connectors import email, slack, telegram, webhook, whatsapp

app = FastAPI(
    title="API Integration Hub",
    description=(
        "Multi-platform API integration gateway. "
        "Receive, transform, and relay data across Telegram, Slack, "
        "WhatsApp, e-mail, and arbitrary webhooks."
    ),
    version="1.0.0",
)


# ---------------------------------------------------------------------------
# Request / response schemas
# ---------------------------------------------------------------------------

class WebhookPayload(BaseModel):
    """Generic JSON body received from or forwarded to a webhook."""
    payload: dict[str, Any] = {}
    headers: dict[str, str] | None = None


class WebhookForwardRequest(BaseModel):
    target_url: str
    payload: dict[str, Any]
    headers: dict[str, str] | None = None
    method: str = "POST"


class TelegramSendRequest(BaseModel):
    chat_id: str | int
    text: str
    parse_mode: str = "HTML"


class SlackNotifyRequest(BaseModel):
    text: str
    username: str | None = None
    icon_emoji: str | None = None
    channel: str | None = None


class TransformRequest(BaseModel):
    """Data transformation / field mapping.

    - ``template`` uses Python ``str.format()``-style placeholders.
      Example: ``{"name": "{first} {last}"}``
    - ``data`` is the source record to map from.
    """
    template: dict[str, str]
    data: dict[str, Any]


class HealthResponse(BaseModel):
    status: str = "ok"
    service: str = "api-integration-hub"


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint."""
    return HealthResponse()


@app.post("/webhook/receive")
async def receive_webhook(body: WebhookPayload) -> dict[str, Any]:
    """Receive a generic webhook payload.

    Logs / echoes back the received data. Use this as a target URL when
    configuring webhooks in third-party services (Trello, GitHub, etc.).
    """
    return {
        "status": "received",
        "payload": body.payload,
        "headers": body.headers,
    }


@app.post("/webhook/forward")
async def forward_webhook(req: WebhookForwardRequest) -> dict[str, Any]:
    """Forward a JSON payload to an external webhook URL (relay)."""
    try:
        result = await webhook.forward(
            url=req.target_url,
            payload=req.payload,
            headers=req.headers,
            method=req.method,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return result


@app.post("/telegram/send")
async def telegram_send(req: TelegramSendRequest) -> dict[str, Any]:
    """Send a text message via a Telegram bot."""
    try:
        result = await telegram.send_message(
            chat_id=req.chat_id,
            text=req.text,
            parse_mode=req.parse_mode,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return result


@app.post("/slack/notify")
async def slack_notify(req: SlackNotifyRequest) -> dict[str, Any]:
    """Send a notification to a Slack workspace via Incoming Webhook."""
    try:
        result = await slack.send_webhook(
            text=req.text,
            username=req.username,
            icon_emoji=req.icon_emoji,
            channel=req.channel,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return result


@app.post("/transform")
async def transform_data(req: TransformRequest) -> dict[str, Any]:
    """Transform / map data from one format to another.

    Use ``str.format()``-style placeholders in the template values.
    """
    try:
        mapped: dict[str, Any] = {}
        for key, pattern in req.template.items():
            mapped[key] = pattern.format(**req.data)
    except KeyError as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Missing key in source data: {exc}",
        )
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    return {"result": mapped}
