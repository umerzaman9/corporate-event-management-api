"""Shared pytest fixtures. Tests run against a separate test database."""

import asyncio
import os
from collections.abc import Iterator

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy.engine import make_url

# Point the app at the test database BEFORE it is imported.
load_dotenv()
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL") or (
    make_url(os.environ["DATABASE_URL"])
    .set(database="events_test_db")
    .render_as_string(hide_password=False)
)

from db import Base, engine  # noqa: E402
from main import app  # noqa: E402


async def _drop_tables() -> None:
    """Remove all tables so every test starts empty."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
def client() -> Iterator[TestClient]:
    """API client with a fresh database."""
    asyncio.run(_drop_tables())
    # Entering the client runs the app startup, which creates the tables.
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth(client: TestClient) -> dict[str, str]:
    """Authorization header for a logged-in user."""
    user = {"username": "tester", "password": "StrongPass123"}
    client.post("/auth/register", json=user)
    token = client.post("/auth/token", data=user).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def event_data() -> dict:
    """A valid event request body."""
    return {
        "title": "Python Workshop",
        "description": "Hands-on session",
        "event_date": "2027-01-20",
        "location": "Islamabad Office",
        "max_capacity": 2,
    }


@pytest.fixture
def event_id(client: TestClient, auth: dict, event_data: dict) -> int:
    """ID of an event that already exists."""
    return client.post("/events", json=event_data, headers=auth).json()["id"]
