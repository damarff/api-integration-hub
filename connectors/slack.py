"""Slack webhook sender."""

from typing import Any

import httpx

from config import settings


async def send_webhook(
    text: str,
    *,
    username: str | None = None,
    icon_emoji: str | None = None,
    channel: str | None = None,
) -> dict[str, Any]:
    """Send a notification to a Slack workspace via Incoming Webhook.

    Parameters
    ----------
    text : str
        Message text (supports Slack markdown).
    username : str, optional
        Override the bot display name.
    icon_emoji : str, optional
        Override the bot icon (e.g. ':robot_face:').
    channel : str, optional
        Override the target channel (e.g. '#general').
    """
    url = settings.slack_webhook_url
    if not url:
        raise ValueError("SLACK_WEBHOOK_URL is not set")

    payload: dict[str, Any] = {"text": text}
    if username:
        payload["username"] = username
    if icon_emoji:
        payload["icon_emoji"] = icon_emoji
    if channel:
        payload["channel"] = channel

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        # Slack returns plain text 'ok' on success when not expecting a response
        return {"status": "ok", "detail": resp.text}
