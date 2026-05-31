"""Generic webhook forwarder."""

from typing import Any

import httpx


async def forward(
    url: str,
    payload: dict[str, Any],
    *,
    headers: dict[str, str] | None = None,
    method: str = "POST",
) -> dict[str, Any]:
    """Forward a JSON payload to an arbitrary webhook URL.

    Parameters
    ----------
    url : str
        Target webhook URL.
    payload : dict
        JSON-serialisable data to send.
    headers : dict, optional
        Extra HTTP headers.
    method : str, optional
        HTTP method — ``"POST"`` (default) or ``"PUT"``.
    """
    request_headers = {"Content-Type": "application/json"}
    if headers:
        request_headers.update(headers)

    async with httpx.AsyncClient(timeout=30) as client:
        if method.upper() == "PUT":
            resp = await client.put(url, json=payload, headers=request_headers)
        else:
            resp = await client.post(url, json=payload, headers=request_headers)

        resp.raise_for_status()
        # Attempt to parse JSON response; fall back to raw text.
        try:
            body = resp.json()
        except Exception:
            body = resp.text

        return {
            "status_code": resp.status_code,
            "response": body,
        }
