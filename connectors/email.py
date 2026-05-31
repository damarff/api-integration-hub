"""SMTP e-mail sender."""

import smtplib
from email.message import EmailMessage
from typing import Any

from config import settings


async def send_email(
    to: str | list[str],
    subject: str,
    body: str,
    *,
    subtype: str = "plain",
) -> dict[str, Any]:
    """Send an e-mail via SMTP.

    Parameters
    ----------
    to : str | list[str]
        Recipient address(es).
    subject : str
        E-mail subject line.
    body : str
        Message body.
    subtype : str, optional
        Body content type — ``"plain"`` (default) or ``"html"``.
    """
    host = settings.smtp_host
    user = settings.smtp_user
    passwd = settings.smtp_pass
    port = settings.smtp_port

    if not all([host, user, passwd]):
        raise ValueError("SMTP_HOST / SMTP_USER / SMTP_PASS must be set")

    recipients = [to] if isinstance(to, str) else to

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = ", ".join(recipients)
    msg.set_content(body, subtype=subtype)

    # smtplib is blocking; run in a thread to keep the async endpoint responsive.
    import asyncio

    def _send() -> None:
        with smtplib.SMTP(host, port, timeout=15) as server:
            server.starttls()
            server.login(user, passwd)
            server.send_message(msg)

    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, _send)

    return {"status": "ok", "to": recipients, "subject": subject}
