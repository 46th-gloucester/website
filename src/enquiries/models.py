from datetime import date as Date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

ATOM = r"[a-zA-Z0-9!#$%&'*+/=?^_`{|}~-]+"
LABEL = r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
ShortText = Annotated[str, Field(min_length=1, max_length=254, pattern=r"^[^\r\n]+$")]


class Booking(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, alias_generator=str.capitalize)

    turnstile: str = Field(alias="cf-turnstile-response", min_length=1, max_length=2048, exclude=True)
    name: ShortText
    email: str = Field(
        max_length=254,
        pattern=rf"^{ATOM}(?:\.{ATOM})*@{LABEL}(?:\.{LABEL})+$",
    )
    event: ShortText
    venue: ShortText
    date: Date | Literal[""] = ""
    time: str = Field(default="", max_length=254, pattern=r"^[^\r\n]*$")
    details: str = Field(default="", max_length=2000)
