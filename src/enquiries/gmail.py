import base64
import json
from email.message import EmailMessage
from email.policy import SMTP
from urllib.parse import urlencode

from fastapi import HTTPException

from . import http


async def access_token(env) -> str:
    if not all(
        getattr(env, key, "")
        for key in ("GMAIL_SENDER", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GOOGLE_REFRESH_TOKEN")
    ):
        raise HTTPException(503)

    token = await http.post_for_json(
        "https://oauth2.googleapis.com/token",
        {"Content-Type": "application/x-www-form-urlencoded"},
        urlencode(
            {
                "grant_type": "refresh_token",
                "client_id": env.GOOGLE_CLIENT_ID,
                "client_secret": env.GOOGLE_CLIENT_SECRET,
                "refresh_token": env.GOOGLE_REFRESH_TOKEN,
            }
        ),
    )
    if not token.get("access_token"):
        raise HTTPException(503)
    return token["access_token"]


async def send(access: str, *, sender: str, recipient: str, reply_to: str, subject: str, body: str):
    message = EmailMessage(policy=SMTP)
    message["From"] = sender
    message["To"] = recipient
    message["Reply-To"] = reply_to
    message["Subject"] = subject
    message.set_content(body)
    sent = await http.post_for_json(
        "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
        {"Authorization": f"Bearer {access}", "Content-Type": "application/json"},
        json.dumps({"raw": base64.urlsafe_b64encode(message.as_bytes()).decode()}),
    )
    if not sent.get("id"):
        raise HTTPException(503)
