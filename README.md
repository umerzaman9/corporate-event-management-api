# Corporate Event Management API

REST API for Acme Corp's internal events: manage events and register attendees.
Built with FastAPI, PostgreSQL, async SQLAlchemy and Pydantic.

## Features

- Event CRUD
- Registrations: no duplicates, capacity limit, existing events only
- JWT authentication for creating, updating and deleting events
- Pagination, search by title and date
- Async database operations
- pytest test suite

## Requirements

- Python 3.11 or newer
- PostgreSQL (developed with version 17)

## Installation (Windows PowerShell)

```powershell
git clone https://github.com/umerzaman9/corporate-event-management-api.git
cd corporate-event-management-api
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On Linux or macOS, activate with `source venv/bin/activate`.

## Database configuration

1. Create the databases:

```sql
CREATE DATABASE events_db;
CREATE DATABASE events_test_db;
```

2. Copy `.env.example` to `.env` and set:

| Variable | Description |
|---|---|
| `DATABASE_URL` | `postgresql+asyncpg://postgres:PASSWORD@localhost:5432/events_db` |
| `JWT_SECRET` | Random string, at least 32 characters |
| `JWT_EXPIRE_MINUTES` | Optional, default 30 |

Generate a secret with `python -c "import secrets; print(secrets.token_hex(32))"`.

Tables are created automatically when the app starts.

## Run

```powershell
fastapi dev main.py
```

Swagger UI: http://127.0.0.1:8000/docs

To use protected endpoints, create an account with `POST /auth/register`,
then click **Authorize** and enter the username and password.

## Run the tests

```powershell
pytest -v
```

Tests use `events_test_db` and **drop its tables** before each test.

## Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | No | Create an account |
| POST | `/auth/token` | No | Get an access token |
| POST | `/events` | Yes | Create an event |
| GET | `/events` | No | List events (`skip`, `limit`, `title`, `date`) |
| GET | `/events/{id}` | No | Get an event |
| PUT | `/events/{id}` | Yes | Update an event |
| DELETE | `/events/{id}` | Yes | Delete an event and its registrations |
| POST | `/events/{id}/registrations` | No | Register for an event |
| GET | `/events/{id}/registrations` | No | List registrations (`skip`, `limit`) |
| DELETE | `/registrations/{id}` | No | Cancel a registration |

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Routes and error handlers |
| `services.py` | Business logic and database operations |
| `schemas.py` | Request validation and response models |
| `models.py` | Database tables |
| `db.py` | Settings, engine and sessions |
| `auth.py` | Password hashing and JWT |
| `tests/` | API tests |

## Design decisions

- The event row is locked while registering, so two requests cannot take the last seat.
- A unique constraint also blocks duplicate registrations at database level.
- Passwords are stored only as Argon2 hashes.

## Known limitations

- Anyone can create an account, and any logged-in user can change any event.
- Registration endpoints are public, including the list of attendee emails.
- No database migrations; tables are only created if missing.
