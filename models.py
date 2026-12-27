"""SQLAlchemy database models."""

from datetime import date

from sqlalchemy import CheckConstraint, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from db import Base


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