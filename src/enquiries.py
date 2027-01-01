import base64
import json
from datetime import date as Date
from email.message import EmailMessage
from email.policy import SMTP
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import urlencode

from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, ValidationError

app = FastAPI(openapi_url=None)
BAND_EMAIL = json.loads((Path(__file__).parent / "_data/links.json").read_text())["bandEmail"]
ShortText = Annotated[str, Field(min_length=1, max_length=254, pattern=r"^[^\r\n]+$")]


class Booking(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, alias_generator=str.capitalize)

    turnstile: str = Field(alias="cf-turnstile-response", min_length=1, max_length=2048, exclude=True)
    name: ShortText
    email: ShortText = Field(pattern=r"^[^\s@<>,;:\x00-\x1f]+@[^\s@<>,;:\x00-\x1f]+\.[^\s@<>,;:\x00-\x1f]+$")
    event: ShortText
    venue: ShortText
    date: Date | Literal[""] = ""
    time: str = Field(default="", max_length=254, pattern=r"^[^\r\n]*$")
    details: str = Field(default="", max_length=2000)


async def post_for_json(url: str, headers: dict[str, str], body: str) -> dict:
    from js import AbortSignal, fetch  # ty: ignore[import-not-found]
    from pyodide.ffi import JsException, to_js

    try:
        response = await fetch(
            url,
            headers=to_js(headers),
            method="POST",
            body=body,
            redirect="manual",
            signal=AbortSignal.timeout(10000),
        )
        if response.status == 200:
            result = json.loads(await response.text())
            if isinstance(result, dict):
                return result
    except (JsException, ValueError):
        pass
    raise HTTPException(503)


async def send_booking(env, booking: Booking):
    if not all(
        getattr(env, key, "")
        for key in ("GMAIL_SENDER", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GOOGLE_REFRESH_TOKEN")
    ):
        raise HTTPException(503)

    message = EmailMessage(policy=SMTP)
    message["From"] = env.GMAIL_SENDER
    message["To"] = BAND_EMAIL
    message["Reply-To"] = booking.email
    message["Subject"] = "Band booking enquiry"
    message.set_content(
        "\n".join(f"{key}: {value}" for key, value in booking.model_dump(by_alias=True).items() if value)
    )

    token = await post_for_json(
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
    sent = await post_for_json(
        "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
        {"Authorization": f"Bearer {token['access_token']}", "Content-Type": "application/json"},
        json.dumps({"raw": base64.urlsafe_b64encode(message.as_bytes()).decode()}),
    )
    if not sent.get("id"):
        raise HTTPException(503)


@app.post("/api/band")
async def band(request: Request):
    headers = request.headers
    if headers.get("origin") != str(request.base_url).rstrip("/"):
        raise HTTPException(403)
    if headers.get("content-type") != "application/json":
        raise HTTPException(415)
    length = headers.get("content-length", "")
    if not length.isdecimal() or not 0 < int(length) <= 16384:
        raise HTTPException(413)

    env = request.scope["env"]
    limit = await env.ENQUIRIES.limit({"key": headers["cf-connecting-ip"]})
    if not limit["success"]:
        raise HTTPException(429)
    try:
        booking = Booking.model_validate_json(await request.body(), strict=True)
    except ValidationError:
        raise HTTPException(400) from None
    secret = getattr(env, "TURNSTILE_SECRET", "")
    if not secret:
        raise HTTPException(503)
    verification = await post_for_json(
        "https://challenges.cloudflare.com/turnstile/v0/siteverify",
        {"Content-Type": "application/x-www-form-urlencoded"},
        urlencode({"secret": secret, "response": booking.turnstile}),
    )
    if (
        verification.get("success") is not True
        or verification.get("hostname") != request.url.hostname
        or verification.get("action") != "band"
    ):
        raise HTTPException(403)
    await send_booking(env, booking)
    return Response(status_code=204)
