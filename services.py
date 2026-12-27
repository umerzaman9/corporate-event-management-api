"""Business logic and database operations."""

from collections.abc import Sequence
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from auth import password_hasher
from models import Event, Registration, User
from schemas import EventCreate, EventUpdate, RegistrationCreate, UserCreate


class NotFoundError(Exception):
    """Raised when a requested record does not exist."""


class ConflictError(Exception):
    """Raised when a request breaks a business rule."""


async def create_user(db: AsyncSession, data: UserCreate) -> User:
    """Create an account with a hashed password."""
    user = User(
        username=data.username, password_hash=password_hasher.hash(data.password)
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError as error:
        # The unique constraint rejects a taken username.
        await db.rollback()
        raise ConflictError("Username is already taken") from error
    return user


async def authenticate(db: AsyncSession, username: str, password: str) -> User | None:
    """Return the user if the credentials are correct, otherwise None."""
    user = await db.scalar(
        select(User).where(User.username == username.strip().lower())
    )
    if user is None or not password_hasher.verify(password, user.password_hash):
        return None
    return user


async def _lock_event(db: AsyncSession, event_id: int) -> Event:
    """Fetch an event and lock its row until the transaction ends."""
    event = await db.get(Event, event_id, with_for_update=True)
    if event is None:
        raise NotFoundError("Event not found")
    return event


async def _count_registrations(db: AsyncSession, event_id: int) -> int:
    """Return how many registrations an event has."""
    query = select(func.count(Registration.id)).where(
        Registration.event_id == event_id
    )
    return await db.scalar(query)


async def create_event(db: AsyncSession, data: EventCreate) -> Event:
    """Save a new event and return it."""
    event = Event(**data.model_dump())
    db.add(event)
    await db.commit()
    return event


async def list_events(
    db: AsyncSession,
    skip: int,
    limit: int,
    title: str | None = None,
    event_date: date | None = None,
) -> Sequence[Event]:
    """Return a page of events, earliest first, with optional filters."""
    query = select(Event).order_by(Event.event_date, Event.id)
    if title:
        # Case-insensitive partial match; % and _ are treated as plain text.
        query = query.where(Event.title.icontains(title, autoescape=True))
    if event_date:
        query = query.where(Event.event_date == event_date)
    result = await db.scalars(query.offset(skip).limit(limit))
    return result.all()


async def get_event(db: AsyncSession, event_id: int) -> Event:
    """Return one event, or raise NotFoundError."""
    event = await db.get(Event, event_id)
    if event is None:
        raise NotFoundError("Event not found")
    return event


async def update_event(db: AsyncSession, event_id: int, data: EventUpdate) -> Event:
    """Replace all editable fields of an event."""
    event = await _lock_event(db, event_id)
    if data.max_capacity < await _count_registrations(db, event_id):
        raise ConflictError("Capacity cannot be lower than current registrations")
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    await db.commit()
    return event


async def delete_event(db: AsyncSession, event_id: int) -> None:
    """Delete an event."""
    event = await get_event(db, event_id)
    await db.delete(event)
    await db.commit()


async def register(
    db: AsyncSession, event_id: int, data: RegistrationCreate
) -> Registration:
    """Register an employee, enforcing the duplicate and capacity rules."""
    # The lock stops two requests from taking the last seat at once.
    event = await _lock_event(db, event_id)

    existing = await db.scalar(
        select(Registration.id).where(
            Registration.event_id == event_id,
            Registration.employee_email == data.employee_email,
        )
    )
    if existing is not None:
        raise ConflictError("Employee is already registered for this event")

    if await _count_registrations(db, event_id) >= event.max_capacity:
        raise ConflictError("Event is at full capacity")

    registration = Registration(event_id=event_id, **data.model_dump())
    db.add(registration)
    await db.commit()
    return registration


async def list_registrations(
    db: AsyncSession, event_id: int, skip: int, limit: int
) -> Sequence[Registration]:
    """Return a page of registrations for an existing event."""
    await get_event(db, event_id)
    result = await db.scalars(
        select(Registration)
        .where(Registration.event_id == event_id)
        .order_by(Registration.id)
        .offset(skip)
        .limit(limit)
    )
    return result.all()


async def cancel_registration(db: AsyncSession, registration_id: int) -> None:
    """Delete a registration."""
    registration = await db.get(Registration, registration_id)
    if registration is None:
        raise NotFoundError("Registration not found")
    await db.delete(registration)
    await db.commit()
