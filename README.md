# TaskFlow

A task management app with a REST API and a web client. Users register, log in and manage their own tasks (create, list, update, delete) with filtering, sorting and pagination.

**Live demo (frontend):** https://task-flow-steel-omega.vercel.app

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy 2.0, Pydantic v2 |
| Database | PostgreSQL (SQLite in tests) |
| Auth | JWT (python-jose), bcrypt password hashing (passlib) |
| Frontend | React 18, TypeScript, Vite, React Router |
| Testing | pytest, FastAPI TestClient |

## Features

- Register and log in with email and password (passwords are stored as bcrypt hashes).
- JWT bearer authentication on all task endpoints.
- Each user can only see and change their own tasks. Other users' tasks return `404`, so their existence is not leaked.
- Task status: `TODO`, `IN_PROGRESS`, `DONE`.
- List tasks with status filter, sorting (`created_at` / `updated_at`, asc / desc) and pagination (`page_size` up to 100).
- Input validation with clear error codes (`400`, `401`, `404`, `409`, `422`).

## Project structure

```
backend/
  app/
    api/v1/endpoints/   HTTP layer: routing, status codes
    services/           business rules (normalizing input, ownership checks)
    repositories/       database queries
    models/             SQLAlchemy models (User, Task)
    schemas/            Pydantic request / response models
    core/security.py    password hashing and JWT helpers
    db/                 engine and session
  tests/                pytest suites (auth, tasks)
frontend/
  src/
    pages/ components/ hooks/ services/ router/ layouts/ types/
```

Requests flow `endpoint -> service -> repository -> database`, so HTTP concerns, business rules and queries stay separate and are easy to test.

## API

| Method | Path | Description | Auth |
|---|---|---|---|
| POST | `/auth/register` | Create an account | No |
| POST | `/auth/login` | Get a JWT (form fields `username` = email, `password`) | No |
| GET | `/users/me` | Current user profile | Yes |
| POST | `/tasks` | Create a task | Yes |
| GET | `/tasks` | List own tasks. Query: `status`, `page`, `page_size`, `sort_by`, `sort_order` | Yes |
| GET | `/tasks/{id}` | Get one task | Yes |
| PATCH | `/tasks/{id}` | Update title, description or status | Yes |
| DELETE | `/tasks/{id}` | Delete a task | Yes |

Interactive docs are available at `/docs` when the backend is running.

## Run locally

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

cp ../.env.example ../.env         # then edit the values
uvicorn app.main:app --reload      # http://127.0.0.1:8000
```

Environment variables (see `.env.example`):

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `JWT_SECRET_KEY` | Secret used to sign tokens (use a long random value) |
| `JWT_ALGORITHM` | Defaults to `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Defaults to `30` |
| `CORS_ORIGINS` | Comma-separated frontend origins allowed to call the API. Defaults to the local Vite dev server |
| `VITE_API_BASE_URL` | Frontend setting: backend URL |

Tables are created on startup.

### Frontend

```bash
cd frontend
npm install
npm run dev                        # http://localhost:5173
```

### Tests

```bash
cd backend
pytest
```

The tests use a temporary SQLite database, so no PostgreSQL instance is needed. They cover registration, login, JWT validation, task CRUD, filtering, pagination, sorting, and that users cannot access each other's tasks.

## Design decisions and known limitations

- **Layered backend** keeps business rules independent from FastAPI, which makes them easier to unit test and change.
- **404 instead of 403 for other users' tasks** avoids revealing which task IDs exist.
- **The JWT is stored in `localStorage`.** This is simple, but readable by scripts if the site has an XSS bug. An `httpOnly` cookie would be safer.
- **Offset pagination** is easy to use but slows down on very large tables. Keyset pagination would scale better.
- **No refresh tokens or rate limiting yet.**
- **Schema management:** tables are created with `create_all`. Moving to complete Alembic migrations is planned.