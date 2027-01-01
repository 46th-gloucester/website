from urllib.parse import urlencode

from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import ValidationError

from . import http
from .band import send_booking
from .models import Booking

app = FastAPI(openapi_url=None)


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
    verification = await http.post_for_json(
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
    await send_booking(env, booking, app.state.wait_until)
    return Response(status_code=204)
