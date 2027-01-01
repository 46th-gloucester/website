import json
from pathlib import Path

from fastapi import HTTPException

from . import gmail
from .models import Booking

BAND_EMAIL = json.loads((Path(__file__).parent.parent / "_data/emails.json").read_text())["band"]


async def send_booking(env, booking: Booking, wait_until):
    access = await gmail.access_token(env)
    details = "\n".join(
        f"{key}: {value}" for key, value in booking.model_dump(by_alias=True).items() if value
    )
    await gmail.send(
        access,
        sender=env.GMAIL_SENDER,
        recipient=BAND_EMAIL,
        reply_to=booking.email,
        subject="Band booking enquiry",
        body=details,
    )
    wait_until(confirm_booking(access, env.GMAIL_SENDER, booking.email))


async def confirm_booking(access: str, sender: str, visitor: str):
    try:
        await gmail.send(
            access,
            sender=sender,
            recipient=visitor,
            reply_to=BAND_EMAIL,
            subject="Your band booking enquiry",
            body="Thanks for getting in touch with 46th Gloucester Scout Group. "
            "We've received your enquiry and the band will be in touch soon.",
        )
    except HTTPException:
        print("Could not confirm delivery of the band booking acknowledgement.")
