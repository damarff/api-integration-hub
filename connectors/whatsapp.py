"""WhatsApp Cloud API wrapper (Meta)."""

from typing import Any

import httpx

from config import settings

API_BASE = "https://graph.facebook.com/v18.0"


def _headers() -> dict[str, str]:
    token = settings.whatsapp_token
    if not token:
        raise ValueError("WHATSAPP_TOKEN is not set")
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


async def send_message(
    to: str,
    text: str,
) -> dict[str, Any]:
    """Send a plain-text WhatsApp message to a phone number.

    Parameters
    ----------
    to : str
        Recipient phone number (including country code, e.g. '628123456789').
    text : str
        Message body.
    """
    phone_id = settings.whatsapp_phone_id
    if not phone_id:
        raise ValueError("WHATSAPP_PHONE_ID is not set")

    url = f"{API_BASE}/{phone_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"preview_url": False, "body": text},
    }

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(url, json=payload, headers=_headers())
        resp.raise_for_status()
        return resp.json()
