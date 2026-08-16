# Todo / Task Management API

A beginner-friendly, production-style **REST API** for managing tasks, built with **FastAPI**. It supports JWT authentication and three roles — `user`, `admin`, and `super_admin` — with strict role-based access control.

This is a great first API project: the codebase is small, modular, and heavily commented so you can learn how each piece works as you read it.

---

## Features

### Normal User
- Register & log in (JWT authentication)
- Create, view, update, and delete their **own** tasks
- Change a task's status: `pending` → `in_progress` → `completed`
- View a personal dashboard summary (task counts by status)

### Admin / Super Admin
- View and filter **every** user's tasks (by user, status, or priority)
- View full task details, including the owning user's basic info
- Add comments to any task
- View all comments on a task
- View system-wide task statistics

### Security
- Passwords hashed with bcrypt — never stored in plain text
- JWT-based authentication (`Authorization: Bearer <token>`)
- Role is **always** forced to `user` at registration — nobody can self-promote to admin
- Task ownership enforced everywhere — a user accessing someone else's task gets `404`, not `403`, so IDs can't be probed (IDOR protection)
- All configuration (DB URL, JWT secret) lives in `.env`, never in source code

---

## Requirements

- Python 3.10+
- pip

---

## Project Structure

```text
todo_api/
├── app/
│   ├── main.py                # FastAPI app, CORS, routers, global error handlers
│   ├── core/
│   │   ├── config.py          # Loads settings from .env
│   │   ├── database.py        # SQLAlchemy engine/session
│   │   ├── security.py        # Password hashing + JWT create/verify
│   │   └── dependencies.py    # get_current_user + role-based guards
│   ├── models/                # SQLAlchemy tables: User, Task, Comment
│   ├── schemas/                # Pydantic request/response models
│   ├── routers/                # auth.py, tasks.py, admin.py — the HTTP layer
│   └── services/                # Business logic, called by routers
├── scripts/
│   └── create_admin.py        # Secure CLI tool to create admin/super_admin accounts
├── alembic/                    # Database migrations
├── tests/                      # Pytest test suite (27 tests)
├── .env                        # Local secrets (never commit this)
├── .env.example                # Template for .env
├── requirements.txt
└── alembic.ini
```

---

## 1. Installation

Clone or download the project, then open a terminal inside the `todo_api/` folder.

### Create a virtual environment

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

### Install dependencies

```bash
pip install -r requirements.txt
```

---

## 2. Configure Environment Variables

Copy `.env.example` to `.env` (a working `.env` is already included for local development):

```bash
cp .env.example .env       # macOS/Linux
copy .env.example .env     # Windows
```

Then edit `.env` and set a real `SECRET_KEY` (any long random string) before using this in anything beyond local development:

```env
DATABASE_URL=sqlite:///./todo.db
SECRET_KEY=change-this-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

> To switch to PostgreSQL later, just change `DATABASE_URL`, e.g.
> `postgresql://user:password@localhost:5432/todo_db`, then re-run the migration commands below — no application code changes needed.

---

## 3. Run Database Migrations

This creates all tables (`users`, `tasks`, `comments`) using Alembic.

```bash
alembic upgrade head
```

If you ever change a model later and want to generate a new migration:

```bash
alembic revision --autogenerate -m "describe your change"
alembic upgrade head
```

---

## 4. Run the Server

```bash
uvicorn app.main:app --reload
```

The API will be running at **http://127.0.0.1:8000**.

### Swagger Documentation

Open **http://127.0.0.1:8000/docs** in your browser to see and test every endpoint interactively. Click **Authorize** and paste a JWT token (obtained from `/api/auth/login`) to test protected routes directly from the browser.

---

## 5. Create an Admin Account

For security, **admin/super_admin accounts cannot be created through the public API** (only `/api/auth/register`, which always creates a `user`). Use the included script instead:

```bash
python -m scripts.create_admin
```

It will interactively ask for a name, email, password, and role (`admin` or `super_admin`).

---

## 6. Authentication Usage

1. Register:
   ```http
   POST /api/auth/register
   { "name": "Kamrul Hasan", "email": "kamrul@example.com", "password": "12345678" }
   ```
2. Log in to get a token:
   ```http
   POST /api/auth/login
   { "email": "kamrul@example.com", "password": "12345678" }
   ```
   Response:
   ```json
   { "access_token": "xxxxx", "token_type": "bearer" }
   ```
3. Use the token on every protected request:
   ```http
   Authorization: Bearer xxxxx
   ```

---

## 7. API Endpoints

### Auth
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a new user (always role `user`) |
| POST | `/api/auth/login` | Log in, get a JWT |

### Tasks (authenticated user, own tasks only)
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/tasks` | Create a task |
| GET | `/api/tasks` | List own tasks (filters: `status`, `priority`; paginated) |
| GET | `/api/tasks/summary` | Own task counts by status |
| GET | `/api/tasks/{task_id}` | Get one own task |
| PUT | `/api/tasks/{task_id}` | Update one own task |
| PATCH | `/api/tasks/{task_id}/status` | Change task status |
| DELETE | `/api/tasks/{task_id}` | Delete one own task |

### Admin (role: `admin` or `super_admin`)
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/admin/tasks` | List all tasks (filters: `user_id`, `status`, `priority`; paginated) |
| GET | `/api/admin/tasks/{task_id}` | Task details, including owner info |
| POST | `/api/admin/tasks/{task_id}/comments` | Add a comment to a task |
| GET | `/api/admin/tasks/{task_id}/comments` | List comments on a task |
| GET | `/api/admin/tasks/summary` | Task statistics across all users |

---

## 8. Roles & Permissions

| Action | User | Admin | Super Admin |
|---|:---:|:---:|:---:|
| Create/view/update/delete own tasks | ✅ | ✅ | ✅ |
| View/modify another user's task directly | ❌ | — | — |
| View all users' tasks | ❌ | ✅ | ✅ |
| Comment on any task | ❌ | ✅ | ✅ |
| View system-wide statistics | ❌ | ✅ | ✅ |

`super_admin` currently has the same permissions as `admin` — the role exists so you can extend it later (e.g. user management, deleting other admins) without changing the schema.

---

## 9. Running Tests

The test suite uses its own isolated SQLite database (`tests/todo_test.db`), so it never touches your real data.

```bash
pytest tests/ -v
```

27 tests cover registration, login, task CRUD, status transitions, ownership protection (IDOR), admin monitoring, comments, validation errors, and unauthorized access.

---

## Troubleshooting

- **`ModuleNotFoundError: No module named 'app'`** — make sure you run commands (`uvicorn`, `alembic`, `pytest`, `python -m scripts.create_admin`) from the `todo_api/` root folder, with the virtual environment activated.
- **`email-validator is not installed`** — run `pip install -r requirements.txt` again; this dependency is required by Pydantic's `EmailStr`.
- **Port already in use** — run `uvicorn app.main:app --reload --port 8001` to use a different port.
