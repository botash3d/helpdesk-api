# Help Desk API

A FastAPI backend for ticket management, built incrementally while learning backend engineering fundamentals (CRUD, pagination, migrations, auth, caching, background jobs).

## Stack

- **FastAPI** — web framework
- **PostgreSQL** (via Docker) — database
- **SQLAlchemy** — ORM (plain Column/relationship style, not SQLModel)
- **Alembic** — migrations
- **pytest** — testing

## Setup

1. Clone the repo and create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Copy the env example and fill in your values:
   ```bash
   cp .env.example .env
   ```

3. Start Postgres via Docker:
   ```bash
   docker compose up -d db
   ```

4. Run migrations:
   ```bash
   alembic upgrade head
   ```

## Environment Variables

| Variable       | Description                          | Example                                      |
|----------------|---------------------------------------|-----------------------------------------------|
| `DATABASE_URL` | Postgres connection string            | `postgresql://user:pass@localhost:5432/helpdesk` |

## Running the API

```bash
uvicorn app.main:app --reload
```

API available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

## Running Tests

Tests run against a separate test database so they never touch dev data.

```bash
pytest
```

Run a single test:
```bash
pytest -k test_filter_tickets_by_status
```

## Endpoints

| Method | Path            | Description                          |
|--------|-----------------|----------------------------------------|
| GET    | `/health`       | DB connectivity check                  |
| POST   | `/tickets/`     | Create a ticket                        |
| GET    | `/tickets/`     | List tickets (filter, paginate, sort)  |
| GET    | `/tickets/{id}` | Get one ticket                         |
| PUT    | `/tickets/{id}` | Full update                            |
| PATCH  | `/tickets/{id}` | Partial update (status, priority only) |
| DELETE | `/tickets/{id}` | Delete a ticket                        |

## Status

Day 1–5 of a 15-day build plan (backend CRUD → auth → async/background jobs → Docker/CI). See daily logs in `/logs` for what was learned/broken/fixed each day.