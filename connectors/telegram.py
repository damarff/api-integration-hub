"""Telegram Bot API wrapper."""

from typing import Any

import httpx

from config import settings


def _url(method: str) -> str:
    token = settings.telegram_bot_token
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN is not set")
    return f"https://api.telegram.org/bot{token}/{method}"


async def send_message(
    chat_id: str | int,
    text: str,
    parse_mode: str = "HTML",
) -> dict[str, Any]:
    """Send a text message to a Telegram chat."""
    payload = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode}
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(_url("sendMessage"), json=payload)
        resp.raise_for_status()
        return resp.json()


async def get_updates(offset: int | None = None) -> list[dict[str, Any]]:
    """Fetch recent updates (messages) for the bot."""
    payload: dict[str, Any] = {"timeout": 10}
    if offset is not None:
        payload["offset"] = offset
    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(_url("getUpdates"), json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data.get("result", [])
