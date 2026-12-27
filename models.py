"""SQLAlchemy database models."""

from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from db import Base


class User(Base):
    """An account that can manage events."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    # Only the hash is stored, never the plain password.
    password_hash: Mapped[str] = mapped_column(String(255))


class Event(Base):
    """A company event that employees can register for."""

    __tablename__ = "events"
    # The database enforces this too, as a safety net behind API validation.
    __table_args__ = (
        CheckConstraint("max_capacity > 0", name="ck_events_capacity_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), index=True)
    description: Mapped[str] = mapped_column(Text)
    event_date: Mapped[date] = mapped_column(index=True)
    location: Mapped[str] = mapped_column(String(200))
    max_capacity: Mapped[int]


class Registration(Base):
    """An employee's registration for an event."""

    __tablename__ = "registrations"
    # One email can register only once per event.
    __table_args__ = (
        UniqueConstraint("event_id", "employee_email", name="uq_event_employee"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    # Deleting an event also deletes its registrations.
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id", ondelete="CASCADE"))
    employee_name: Mapped[str] = mapped_column(String(200))
    employee_email: Mapped[str] = mapped_column(String(320))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
