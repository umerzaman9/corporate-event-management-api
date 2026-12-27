"""API endpoints and application entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Path, Query, Request, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

import services
from auth import create_access_token, get_current_user
from db import Base, engine, get_db
from schemas import (
    EventCreate,
    EventResponse,
    EventUpdate,
    RegistrationCreate,
    RegistrationResponse,
    Token,
    UserCreate,
    UserResponse,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Create missing tables on startup and close connections on shutdown."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(title="Corporate Event Management API", lifespan=lifespan)

DbSession = Annotated[AsyncSession, Depends(get_db)]
# The upper limit matches PostgreSQL's integer type.
RecordId = Annotated[int, Path(gt=0, le=2_147_483_647)]
# Pagination limits shared by all list endpoints.
Skip = Annotated[int, Query(ge=0, le=2_147_483_647, description="Records to skip")]
Limit = Annotated[int, Query(ge=1, le=100, description="Maximum records to return")]
NOT_FOUND = {404: {"description": "Record not found"}}
UNAUTHORIZED = {401: {"description": "Missing or invalid token"}}
# Add to a route to require a valid token.
PROTECTED = [Depends(get_current_user)]


@app.exception_handler(services.NotFoundError)
async def not_found_handler(
    request: Request, exc: services.NotFoundError
) -> JSONResponse:
    """Turn a NotFoundError into a 404 response."""
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(services.ConflictError)
async def conflict_handler(
    request: Request, exc: services.ConflictError
) -> JSONResponse:
    """Turn a ConflictError into a 409 response."""
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "Username taken"}},
    tags=["Auth"],
    summary="Create an account",
)
async def register_user(data: UserCreate, db: DbSession):
    """Create a new account."""
    return await services.create_user(db, data)


@app.post(
    "/auth/token",
    response_model=Token,
    responses={401: {"description": "Wrong username or password"}},
    tags=["Auth"],
    summary="Log in",
)
async def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession
):
    """Exchange a username and password for an access token."""
    user = await services.authenticate(db, form.username, form.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(user.id))


@app.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    responses=UNAUTHORIZED,
    dependencies=PROTECTED,
    tags=["Events"],
    summary="Create an event",
)
async def create_event(data: EventCreate, db: DbSession):
    """Create a new event."""
    return await services.create_event(db, data)


@app.get(
    "/events",
    response_model=list[EventResponse],
    tags=["Events"],
    summary="List events",
)
async def list_events(
    db: DbSession,
    skip: Skip = 0,
    limit: Limit = 10,
    title: Annotated[
        str | None, Query(max_length=200, description="Part of the title")
    ] = None,
    event_date: Annotated[
        date | None, Query(alias="date", description="Exact date, YYYY-MM-DD")
    ] = None,
):
    """Return events, with pagination and optional title and date filters."""
    return await services.list_events(db, skip, limit, title, event_date)


@app.get(
    "/events/{event_id}",
    response_model=EventResponse,
    responses=NOT_FOUND,
    tags=["Events"],
    summary="Get an event",
)
async def get_event(event_id: RecordId, db: DbSession):
    """Return a single event by ID."""
    return await services.get_event(db, event_id)


@app.put(
    "/events/{event_id}",
    response_model=EventResponse,
    responses={
        **NOT_FOUND,
        **UNAUTHORIZED,
        409: {"description": "Capacity below registrations"},
    },
    dependencies=PROTECTED,
    tags=["Events"],
    summary="Update an event",
)
async def update_event(event_id: RecordId, data: EventUpdate, db: DbSession):
    """Replace an existing event."""
    return await services.update_event(db, event_id, data)


@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={**NOT_FOUND, **UNAUTHORIZED},
    dependencies=PROTECTED,
    tags=["Events"],
    summary="Delete an event",
)
async def delete_event(event_id: RecordId, db: DbSession):
    """Delete an event by ID."""
    await services.delete_event(db, event_id)


@app.post(
    "/events/{event_id}/registrations",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    responses={**NOT_FOUND, 409: {"description": "Duplicate or event full"}},
    tags=["Registrations"],
    summary="Register for an event",
)
async def register(event_id: RecordId, data: RegistrationCreate, db: DbSession):
    """Register an employee for an event."""
    return await services.register(db, event_id, data)


@app.get(
    "/events/{event_id}/registrations",
    response_model=list[RegistrationResponse],
    responses=NOT_FOUND,
    tags=["Registrations"],
    summary="List registrations",
)
async def list_registrations(
    event_id: RecordId, db: DbSession, skip: Skip = 0, limit: Limit = 10
):
    """Return a page of registrations for an event."""
    return await services.list_registrations(db, event_id, skip, limit)


@app.delete(
    "/registrations/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=NOT_FOUND,
    tags=["Registrations"],
    summary="Cancel a registration",
)
async def cancel_registration(registration_id: RecordId, db: DbSession):
    """Cancel a registration by ID."""
    await services.cancel_registration(db, registration_id)
