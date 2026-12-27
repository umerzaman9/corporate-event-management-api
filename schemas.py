"""Pydantic schemas for request validation and API responses."""

from datetime import date
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

# Surrounding spaces are stripped first, so "   " counts as empty.
ShortText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]
LongText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
]


class EventBase(BaseModel):
    """Fields shared by all event schemas."""

    title: ShortText = Field(examples=["Python Workshop"])
    description: LongText = Field(examples=["Hands-on FastAPI session"])
    event_date: date = Field(examples=["2027-01-20"])
    location: ShortText = Field(examples=["Islamabad Office"])
    max_capacity: int = Field(gt=0, le=100_000, examples=[30])


class EventCreate(EventBase):
    """Request body for creating an event."""


class EventUpdate(EventBase):
    """Request body for replacing an event (PUT needs every field)."""


class EventResponse(EventBase):
    """Event returned by the API."""

    # Allows building the response directly from a SQLAlchemy object.
    model_config = ConfigDict(from_attributes=True)

    id: int