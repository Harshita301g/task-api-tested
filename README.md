# Task API (tested)

![coverage](docs/coverage-badge.svg)

A small FastAPI task-management REST API built to demonstrate rigorous testing practice: every endpoint has happy-path and edge-case tests, and CI fails the build if coverage drops below 90%.

## Features
- Create, list (with filters), get, update, delete tasks
- SQLite storage via SQLAlchemy — no external database needed
- Pydantic schemas for request/response validation
- One enforced business rule, fully tested: a task's `due_date` cannot be in the past, and an **archived** task cannot be marked complete (returns `409 Conflict`)
- 20 pytest tests, 97% line coverage, enforced in CI with `--cov-fail-under=90`
- Linted with `ruff`

## Project structure
```
app/
  main.py        # FastAPI routes
  models.py      # SQLAlchemy models (Task, Priority, Status enums)
  schemas.py     # Pydantic request/response schemas + validation
  crud.py        # Database operations
  database.py    # Engine/session setup
tests/
  test_tasks.py  # 20 tests covering every endpoint and edge case
  conftest.py    # Test client fixture with an isolated in-memory DB
docs/
  coverage-badge.svg
```

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows; use source .venv/bin/activate on Mac/Linux
pip install -r requirements-dev.txt
```

## Run
```bash
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs for interactive API docs.

## Test
```bash
pytest --cov=app --cov-report=term-missing
```

## API
| Method | Route | Purpose |
|---|---|---|
| POST | `/tasks` | Create a task |
| GET | `/tasks` | List tasks (optional `status`, `priority` query filters) |
| GET | `/tasks/{id}` | Get one task |
| PATCH | `/tasks/{id}` | Partially update a task |
| DELETE | `/tasks/{id}` | Delete a task |
| POST | `/tasks/{id}/complete` | Mark a task complete (409 if archived) |

## Testing approach
Each endpoint has a test for its happy path plus every edge case the code actually handles: not-found (404), validation failures (422 — blank title, past due date), and the one real business rule (completing an archived task returns 409). The test database is an isolated in-memory SQLite instance per test via a `get_db` dependency override, so tests never touch the real `tasks.db` file and can run in any order.
