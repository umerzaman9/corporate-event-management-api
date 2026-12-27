"""Database configuration: async engine, session factory and base model."""

from collections.abc import AsyncIterator

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    # No default on purpose: the app must not start with a guessable secret.
    jwt_secret: str = Field(min_length=32)
    jwt_expire_minutes: int = 30


settings = Settings()

# The engine manages the pool of database connections.
engine = create_async_engine(settings.database_url)

# Keep objects readable after commit, avoiding implicit reloads in async code.
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""


async def get_db() -> AsyncIterator[AsyncSession]:
    """Provide one database session per request and close it afterwards."""
    async with SessionLocal() as session:
        yield session
