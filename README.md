# Task Management App

![Tests](https://github.com/waghmare-amit/fastapi-task_management_app/actions/workflows/tests.yml/badge.svg)

**Live demo:** [fastapi-task-management-app.onrender.com/docs](https://fastapi-task-management-app.onrender.com/docs)
*(Free tier: the first request may take a minute to wake up.)*

![Live docs](docs/images/live-docs.png)

A REST API for managing personal tasks, built with FastAPI and PostgreSQL.
Users register, log in to get JWTs, and manage only their own tasks.

## Features
- User registration with Argon2 password hashing
- JWT authentication with short-lived access tokens and long-lived refresh tokens
- Task CRUD with per-user ownership checks
- Pagination, status filter, title search, and newest-first sorting on the task list
- Database migrations with Alembic
- Automated tests with pytest, run on every push by GitHub Actions
- Docker and docker-compose setup
- Deployed on Render
- Auto-generated API docs at `/docs`
- Welcome email sent in the background after registration (optional, SMTP)

## Tech Stack
Python, FastAPI, SQLAlchemy, PostgreSQL, Alembic, Pydantic, PyJWT, pwdlib (Argon2), pytest, Docker, GitHub Actions

## Project Structure
```
src/
    user/   router, controller, models, schemas
    tasks/  router, controller, models, schemas
    utils/  db, settings, helper (auth dependency, token builder)
alembic/    migration environment and versions
tests/      conftest, user and task tests
main.py
```

## Architecture
Each request passes through the same layers:

```mermaid
flowchart LR
    Client --> Router
    Router -->|Depends: is_authenticated| Auth[Auth helper: verify JWT, load user]
    Router --> Controller
    Controller --> Models[SQLAlchemy models]
    Models --> DB[(PostgreSQL)]
    Router -->|response_model| Client
```

| Layer | Folder | Responsibility |
|---|---|---|
| Router | `src/*/router.py` | Defines endpoints, validates input with schemas, injects dependencies |
| Auth helper | `src/utils/helper.py` | Verifies the access token and returns the current user |
| Controller | `src/*/controller.py` | Business logic: ownership checks, hashing, queries |
| Models | `src/*/models.py` | SQLAlchemy table definitions |
| Schemas | `src/*/dtos.py` | Request and response shapes, so internal fields never leak |
| Utils | `src/utils/` | Settings, database session (`get_db`), token builder |

Request flow for `GET /tasks/get_one/5`:
1. The router receives the request and `Depends(is_authenticated)` verifies the Bearer token.
2. The controller looks up the task by id **and** the current user's id.
3. No match returns `404`. A match is returned through `TaskResponseSchema`.

## Setup (local)
1. Clone the repo and enter the folder.
2. Create and activate a virtual environment:
   `python -m venv env` then `env\Scripts\activate` (Windows) or `source env/bin/activate` (Mac/Linux)
3. Install dependencies: `pip install -r requirements.txt`
4. Create a PostgreSQL database.
5. Copy `.env.example` to `.env` and fill in your values.
6. Apply the migrations: `alembic upgrade head`
7. Run `fastapi dev main.py`
8. Open `http://127.0.0.1:8000/docs`

## Run with Docker
1. Copy `.env.example` to `.env` and set `SECRET_KEY`.
2. Run `docker compose up --build` (migrations run automatically on start).
3. Open `http://localhost:8000/docs` (not `0.0.0.0`).
4. Stop with `docker compose down`. Add `-v` to also delete the database data.

## Environment Variables
| Variable | Description |
|---|---|
| DB_CONNECTION | PostgreSQL URL (`postgresql+psycopg2://user:password@host:port/db`) |
| SECRET_KEY | Random string used to sign JWTs. Generate with `python -c "import secrets; print(secrets.token_hex(32))"` |
| ALGORITHM | JWT signing algorithm (`HS256`) |
| EXP_TIME | Access token lifetime in minutes (for example `30`) |
| REFRESH_EXP_TIME | Refresh token lifetime in days (default `7`) |
| TEST_DB_CONNECTION | Only needed to run tests |
| MAIL_USERNAME | Optional. SMTP username (Gmail address). If unset, no email is sent |
| MAIL_PASSWORD | Optional. SMTP password (for Gmail, an App Password, never your normal password) |
| MAIL_FROM | Optional. Sender address |
| MAIL_SERVER | Optional. SMTP host (for example `smtp.gmail.com`) |
| MAIL_PORT | Optional. SMTP port, default `465` (implicit SSL) |

## Welcome Email
After registration, a welcome email is sent in a background task, so the response is never delayed.
If the mail variables are not set, or sending fails, registration still succeeds.

Note: the email works locally with SMTP. Render's free tier blocks outbound SMTP, so it is skipped in the live demo.

## Database Migrations
The schema is managed by Alembic. `create_all` is not used.

To change the schema:
1. Edit a model.
2. Run `alembic revision --autogenerate -m "describe the change"`.
3. Read the generated file in `alembic/versions/`.
4. Run `alembic upgrade head`.
5. Commit the model change and the migration file together.

Docker and the Render deployment run `alembic upgrade head` on startup.

## Authentication Flow
1. `POST /user/register` creates an account.
2. `POST /user/login` returns an `access_token` and a `refresh_token`.
3. Send the access token on protected routes: `Authorization: Bearer <access_token>`.
4. When the access token expires, send the refresh token to `POST /user/refresh` to get a new access token.
5. Missing, invalid, or expired tokens return `401`. A refresh token cannot be used on protected routes, and an access token cannot be used to refresh.

## Using the API in /docs
1. Call `POST /user/register`, then `POST /user/login`.
2. Copy the `access_token` from the response (no quotes, no `Bearer ` prefix).
3. Click **Authorize**, paste the token, click **Authorize**, then **Close**.
4. Call any protected route.
5. When the token expires, call `POST /user/refresh` with the `refresh_token`, then authorize again with the new `access_token`.

## Endpoints
| Method | Path | Auth | Description |
|---|---|---|---|
| POST | /user/register | No | Create a user (201) |
| POST | /user/login | No | Get an access token and a refresh token |
| POST | /user/refresh | No (refresh token in body) | Get a new access token |
| GET | /user/is_auth | Yes | Returns the current user |
| POST | /tasks/create | Yes | Create a task (201) |
| GET | /tasks/get_all | Yes | List your tasks, newest first (`skip`, `limit`, `is_completed`, `search`), returns a plain list |
| GET | /tasks/get_one/{task_id} | Yes | Get one task |
| PATCH | /tasks/update/{task_id} | Yes | Update a task (partial) |
| DELETE | /tasks/delete/{task_id} | Yes | Delete a task |

## Running Tests
1. Create a test database: `CREATE DATABASE taskdb_test;`
2. Set `TEST_DB_CONNECTION` in `.env` (it must be a different database from `DB_CONNECTION`).
3. Install pytest: `pip install pytest`
4. Run `pytest -v` from the project root.

Tests use a separate database, which is created and dropped around every test. GitHub Actions runs the same suite on every push and pull request.

## Example Requests

### Register
![Register user](docs/images/register.png)

### Login
![Login user](docs/images/login.png)

### Create task
![Create a task with Bearer token](docs/images/create-task.png)

### Request without token
![Delete without token returns 401](docs/images/delete-no-token-401.png)

## Design Notes
- Tasks are looked up by task id and user id together, so users cannot read or change each other's tasks (missing and foreign tasks both return `404`).
- Passwords are stored only as Argon2 hashes and never returned.
- Response schemas control exactly which fields leave the API.
- Tests override the database dependency, so they never touch real data.
- Access and refresh tokens carry a `type` claim that is checked on every route.
- Tokens are stateless JWTs, so they cannot be revoked before they expire.

## Future Improvements
Refresh token revocation (store hashed refresh tokens in a table and rotate them), email through an HTTP API for hosts that block SMTP.