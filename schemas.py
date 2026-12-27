"""Pydantic schemas for request validation and API responses."""

from datetime import date, datetime
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    field_validator,
)

# Surrounding spaces are stripped first, so "   " counts as empty.
ShortText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]
LongText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
]


class UserCreate(BaseModel):
    """Request body for creating an account."""

    username: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, to_lower=True, min_length=3, max_length=50
        ),
    ] = Field(examples=["umar"])
    password: str = Field(min_length=8, max_length=128, examples=["StrongPass123"])


class UserResponse(BaseModel):
    """Account returned by the API (never includes the password)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str


class Token(BaseModel):
    """Access token returned after login."""

    access_token: str
    token_type: str = "bearer"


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


class RegistrationCreate(BaseModel):
    """Request body for registering an employee."""

    employee_name: ShortText = Field(examples=["Ali Khan"])
    employee_email: EmailStr = Field(examples=["ali@acme.com"])

    @field_validator("employee_email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        """Treat emails that differ only by case as the same employee."""
        return value.lower()


class RegistrationResponse(BaseModel):
    """Registration returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    employee_name: str
    employee_email: str
    created_at: datetime
