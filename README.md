# Task Management App

![Tests](https://github.com/waghmare-amit/fastapi-task_management_app/actions/workflows/tests.yml/badge.svg)

**Live demo:** [fastapi-task-management-app.onrender.com/docs](https://fastapi-task-management-app.onrender.com/docs)
*(Free tier, the first request may take a minute to wake up.)*

![Live docs](docs/images/live-docs.png)

A REST API for managing personal tasks, built with FastAPI and PostgreSQL.
Users register, log in to get a JWT, and manage only their own tasks.

## Features
- User registration with Argon2 password hashing
- JWT authentication (Bearer token with expiry)
- Task CRUD with per-user ownership checks
- Pagination, status filter, and newest-first sorting on the task list
- Auto-generated API docs at `/docs`

## Tech Stack
Python, FastAPI, SQLAlchemy, PostgreSQL, Pydantic, PyJWT, pwdlib (Argon2)

## Project Structure
```
src/
    user/   router, controller, mdoels, schema
    tasks/  router, controller, models, schema
    utils/  db, settings, helper (auth dependency)
main.py
```

## Setup
1. Clone the repo and enter the folder.
2. Create and activate a virtual environment:
    `python -m venv env` then `env\Scripts\activate` (Windows) or `source env/bin/activate` (Mac/Linux)
3. Install dependencies: `pip install -r requirements.txt`
4. Create a PostgreSQL database.
5. Copy `.env.example` to `.env` and fill in your values.
6. Run `fastapi dev main.py`
7. Open `http://127.0.0.1:8000/docs`

## Run with Docker
1. Copy `.env.example` to `.env` and set `SECRET_KEY`.
2. Run `docker compose up --build`
3. Open `http://localhost:8000/docs` (not `0.0.0.0`).
4. Stop with `docker compose down`. Add `-v` to delete the database data.

## Environment Variables
| Variable | Description |
|---|---|
| DB_CONNECTION | PostgreSQL URL (`postgresql+psycopg2://user:password@host:port/db`) |
| SECRET_KEY | Random string used to sign JWTs. Generate with `python -c "import secrets; print(secrets.token_hex(32))"` |
| ALGORITHM | JWT signing  algorithm (`HS256`) |
| EXP_TIME | Token lifetime in minutes (for example `30`) |
| TEST_DB_CONNECTION | Only needed to run tests |

## Authentication Flow
1. `POST /user/register` creates an account.
2. `POST /user/login` returns an access token.
3. Send the token on protected routes: `Authorization: Bearer <token>`.
4. Missing, invalid, or expired tokens return `401`.

## Using the API in /docs
1. Call `POST /user/register`, then `POST /user/login`.
2. Copy the token from response (no quotes, no `Bearer` prefix).
3. Click **Authorize**, paste the token, click **Authorize**, then **Close**.
4. Call any protected route.

## Endpoints
| Method | Path | Auth | Description |
|---|---|---|---|
| POST | /user/register | No | Create a user |
| POST | /user/login | No | Get an access token |
| GET | /user/is_auth | Yes | Returns the current user |
| POST | /tasks/create | Yes | Create a task |
| GET | /tasks/get_all | Yes | List your tasks (`skip`, `limit`, `is_completed`) |
| GET | /tasks/get_one/{task_id} | Yes | Get one task |
| PATCH | /tasks/update/{task_id} | Yes | Update a task (partial) |
| DELETE | /tasks/delete/{task_id} | Yes | Delete a task |

## Running Tests
1. Create a test database: `CREATE DATABASE taskdb_test;`
2. Set `TEST_DB_CONNECTION` in `.env` (it must be a different database from `DATABASE_CONNECTION`).
3. Install pytest: `pip install pytest`
4. Run `pytest -v` from the project root.

Tests use a separate database, which is created and dropped around every test.

## Example Requests

### Register
![Register user](docs/images/register.png)

### Login
![Login user](docs/images/login.png)

### Create task
![Create a task with Bearer token](docs/images/create_task.png)

### Request without token
![Delete without token returns 401](docs/images/delete-no-token-401.png)

## Design Notes
- Tasks are looked up by task id and user id together, so users cannot read or change each other's tasks (missing and foreign tasks both return `404`).
- Passwords are stored only as Argon2 hashes and never returned.
- Response shcemas control exactly which fields leave the API.

## Future Improvements
Alembic migrations, Github Actions CI, deployment.